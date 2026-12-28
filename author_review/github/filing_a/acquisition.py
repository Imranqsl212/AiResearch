"""Read-only evidence capture core. No socket implementation, login or entry point.

Load with the adjacent accelerated/ directory on sys.path in standalone use.
Every exchange requires the external team's permission and a durable journal.
"""
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
import re
from urllib.parse import urlsplit, parse_qsl, urlencode
import zlib

if __package__:
    from ..accelerated import coverage_flow as flow, timeline
else:
    import coverage_flow as flow
    import timeline

API = "https://api.github.com"
VERSION = "2026-03-10"
COUNT, SIZE = 20_000, 10 * 1024**3
QUERY = {"state": "all", "sort": "created", "direction": "desc", "per_page": "100"}


class Stop(RuntimeError):
    """Global stop. Do not resume the queue."""


class Gap(ValueError):
    """Local incomplete source. Never turn this into a verified exclusion."""


def need(condition, reason):
    if not condition:
        raise Gap(reason)


def encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode()


def unique(items):
    doc = dict(items)
    need(len(doc) == len(items), "duplicate JSON key")
    return doc


def timestamp(value):
    need(type(value) is str and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?Z", value),
         "expected GitHub UTC timestamp")
    return datetime.fromisoformat(value)


@dataclass(frozen=True)
class Request:
    repo: int
    stage: str
    position: str
    method: str
    url: str
    headers: tuple
    body: bytes = b""


@dataclass(frozen=True)
class Response:
    status: int
    body: bytes                 # Exact HTTP entity after content decoding
    complete: bool
    link: str = ""
    exhausted: bool = False     # Service budget, denial or equivalent stop


@dataclass(frozen=True)
class Receipt:
    metadata: bytes             # Canonical JSON, includes previous digest
    projection: bytes           # Compressed approved fields only

    @property
    def digest(self):
        return sha256(self.metadata).hexdigest()


def pulls(repo, name, run, page):
    path = f"/repos/{name}/pulls"
    query = urlencode(QUERY | {"page": str(page)})
    return Request(repo, f"listing-{run}", str(page), "GET", API + path + "?" + query,
                   (("Accept", "application/vnd.github+json"), ("X-GitHub-Api-Version", VERSION)))


def pagination(request, link):
    """Validate Link targets, never dispatch a URL received from a response."""
    relations = {}
    name_path = urlsplit(request.url).path
    for part in link.split(",") if link else ():
        match = re.fullmatch(r'\s*<([^>]+)>;\s*rel="(first|prev|next|last)"\s*', part)
        need(match, "invalid link")
        href, rel = match.groups()
        url = urlsplit(href)
        need(url.scheme == "https" and url.netloc == "api.github.com" and not url.fragment
             and url.path in (name_path, f"/repositories/{request.repo}/pulls"), "link identity")
        params = unique(parse_qsl(url.query, strict_parsing=True))
        page = params.pop("page")
        need(params == QUERY and rel not in relations and re.fullmatch("[1-9][0-9]*", page),
             "pagination settings")
        relations[rel] = page
    following = relations.get("next")
    current = int(request.position)
    need(following is None or int(following) == current + 1, "page gap")
    need("last" not in relations or (int(relations["last"]) > current) == bool(following),
         "inconsistent final page")
    return following


# Only these query fragments can enter the request. No user-supplied GraphQL.
IDENTITY = "databaseId visibility"
COMMIT = "oid authoredDate committedDate parents(first:100){totalCount nodes{oid}}"
VERSIONED = "id body createdAt publishedAt lastEditedAt author{login}"
EDIT = "id createdAt editedAt deletedAt diff editor{login}"
PR = "id number createdAt mergedAt baseRefName headRefOid mergeCommit{" + COMMIT + "}"
REF = "... on PullRequest { id number repository{databaseId visibility} }"
REFERENCED = "__typename " + REF + " ... on Issue { id number repository{databaseId visibility} }"
EVENT = """
__typename
... on ClosedEvent { id createdAt closer { __typename %s ... on Commit { oid repository{databaseId visibility} } } }
... on ReopenedEvent { id createdAt }
... on ConnectedEvent { id createdAt isCrossRepository source { %s } subject { %s } }
... on DisconnectedEvent { id createdAt isCrossRepository source { %s } subject { %s } }
... on CommentDeletedEvent { id createdAt }
""" % (REF, REFERENCED, REFERENCED, REFERENCED, REFERENCED)
FEEDS = {
    "closing": ("pullRequest", PR, "closingIssuesReferences",
                "id number createdAt repository{databaseId visibility}"),
    "timeline": ("issue", "id number createdAt",
                 "timelineItems", EVENT),
    "issue-edits": ("issue", "number " + VERSIONED, "userContentEdits", EDIT),
    "pr-edits": ("pullRequest", "number " + VERSIONED, "userContentEdits", EDIT),
    "comments": ("issue", "id number", "comments", VERSIONED),
    "comment-edits": ("node", "id issue{number repository{databaseId visibility}}",
                      "userContentEdits", EDIT),
    "commits": ("pullRequest", PR, "commits", "id commit{" + COMMIT + "}"),
}


def detail(repo, name, stage, number, after, comment=None):
    kind, fields, feed, node = FEEDS[stage]
    args = "first:100,after:$after"
    if stage == "timeline":
        args += ",itemTypes:[CLOSED_EVENT,REOPENED_EVENT,CONNECTED_EVENT,DISCONNECTED_EVENT,COMMENT_DELETED_EVENT]"
    selection = (fields + " feed:" + feed + "(" + args + "){totalCount "
                 "pageInfo{hasNextPage endCursor} nodes{" + node + "}}")
    variables = dict(after=after)
    if kind == "node":
        variables["id"] = comment
        query = "query($id:ID!,$after:String){target:node(id:$id){... on IssueComment{" + selection + "}}}"
    else:
        owner, slug = name.split("/")
        variables.update(owner=owner, name=slug, number=number)
        query = ("query($owner:String!,$name:String!,$number:Int!,$after:String){"
                 "repository(owner:$owner,name:$name){" + IDENTITY + " target:" + kind +
                 "(number:$number){" + selection + "}}}")
    return Request(repo, stage, str(number), "POST", API + "/graphql",
                   (("Content-Type", "application/json"),), encoded(dict(query=query, variables=variables)))


def public(obj, repo):
    need(obj["visibility"] == "PUBLIC" and type(obj["databaseId"]) is int
         and obj["databaseId"] == repo, "wrong repository or visibility")


def parse_rest(request, obj, link):
    need(type(obj) is list and len(obj) <= 100, "listing shape")
    rows = []
    for pr in obj:
        source = pr["base"]["repo"]
        need(type(source["id"]) is int and source["id"] == request.repo and
             source["private"] is False and source["visibility"] == "public", "PR repository")
        number = pr["number"]
        need(type(number) is int and number > 0 and pr["state"] in ("open", "closed"), "PR identity")
        timestamp(pr["created_at"])
        rows.append((number, pr["created_at"]))
    return dict(rows=rows, following=pagination(request, link), link=link)


def parse_graph(request, obj):
    need(type(obj) is dict, "GraphQL response shape")
    if obj.get("errors"):
        raise Stop("GraphQL error or service denial")
    data = obj["data"]
    if request.stage == "comment-edits":
        target = data["target"]
        need(target["id"] == json.loads(request.body)["variables"]["id"], "comment identity")
        subject = target["issue"]
        public(subject["repository"], request.repo)
    else:
        repo = data["repository"]
        public(repo, request.repo)
        target = subject = repo["target"]
    need(type(subject["number"]) is int and subject["number"] == int(request.position),
         "wrong subject")
    if request.stage == "closing":
        for issue in target["feed"]["nodes"]:
            need(issue["repository"]["visibility"] == "PUBLIC", "restricted reference")
    elif request.stage == "timeline":
        for event in target["feed"]["nodes"]:
            kind = event["__typename"]
            if kind in ("ConnectedEvent", "DisconnectedEvent"):
                need(type(event["isCrossRepository"]) is bool, "missing reference scope")
                endpoints = (event["source"], event["subject"])
            elif kind == "ClosedEvent" and event["closer"] is not None:
                endpoints = (event["closer"],)
            else:
                endpoints = ()
            for ref in endpoints:
                identity = ref["repository"]
                need(identity["visibility"] == "PUBLIC" and type(identity["databaseId"]) is int
                     and identity["databaseId"] > 0, "restricted or unidentified reference")
                if ref["__typename"] == "Commit":
                    need(kind == "ClosedEvent" and ref["oid"], "invalid closing commit")
                else:
                    need(ref["__typename"] in ("Issue", "PullRequest") and ref["id"]
                         and type(ref["number"]) is int and ref["number"] > 0, "missing endpoint")
    return target


class Capture:
    """One serial run. Callback contracts and trust boundaries are in ACQUISITION.md."""

    def __init__(self, approved, roster, *, transport, clock, authorize, journal,
                 requests=COUNT, retained=SIZE):
        self.lo, self.hi = timeline.frame(approved)
        need(type(roster) is tuple and len(roster) == 30 and
             all(type(i) is int and i > 0 and type(name) is str and
                 re.fullmatch(r"[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+", name)
                 and name.split("/")[1] not in (".", "..") for i, name in roster)
             and len(dict(roster)) == len({name.lower() for _, name in roster}) == 30,
             "ordered roster")
        need(type(requests) is int and 0 < requests <= COUNT and
             type(retained) is int and 0 < retained <= SIZE, "invalid limits")
        self.approved, self.roster = approved, roster
        self.transport, self.clock, self.authorize, self.journal = transport, clock, authorize, journal
        self.limit, self.capacity = requests, retained
        self.count = self.used = 0
        self.last, self.head = None, "0" * 64
        self.phase = "new"
        self.pages = {repo: ([], []) for repo, _ in roster}
        self.keys = {repo: None for repo, _ in roster}
        self.decisions = {}
        self.failures = {}

    def _log(self, event, payload=b"", **fields):
        meta = encoded(dict(event=event, count=self.count, retained=self.used,
                            previous=self.head, projection=sha256(payload).hexdigest(), **fields))
        record = Receipt(meta, payload)
        try:
            committed = self.journal(record)
        except Exception:
            raise Stop("journal unavailable") from None
        if committed is not True:
            raise Stop("receipt not committed")
        self.head = record.digest

    def _now(self):
        try:
            stamp = timeline.utc(self.clock())
            timeline.check_stage("acquire", stamp)
            need(self.last is None or stamp >= self.last, "clock reversal")
        except Exception:
            raise Stop("unverified time or outside acquisition window") from None
        self.last = stamp
        return stamp

    def _read(self, request):
        if self.count >= self.limit or self.used >= self.capacity:
            raise Stop("acquisition ceiling")
        now = self._now()
        try:
            permitted = self.authorize(request, now)
        except Exception:
            raise Stop("permission check failed") from None
        if permitted is not True:
            raise Stop("permission or source attestation missing")
        self.count += 1
        self._log("issued", repo=request.repo, stage=request.stage, position=request.position,
                  at=now.isoformat(), url=request.url, method=request.method, headers=request.headers,
                  request_body=request.body.decode())
        try:
            response = self.transport(request)
        except Exception:
            self._log("transport-failure")
            raise Stop("interrupted transport") from None
        if type(response) is not Response or type(response.body) is not bytes or type(response.status) is not int:
            raise Stop("unverifiable response")
        digest = sha256(response.body).hexdigest()
        try:
            end = self._now()
        except Stop:
            self._log("untimed-response", status=response.status, raw_sha256=digest,
                      size=len(response.body))
            raise
        self._log("received", status=response.status, raw_sha256=digest, size=len(response.body),
                  at=end.isoformat(), complete=response.complete is True)
        if response.exhausted is not False or response.status in (401, 403, 429, 451):
            raise Stop("service denial or limit")
        need(response.status == 200 and response.complete is True, "incomplete or unavailable response")
        obj = json.loads(response.body.decode("utf8"), object_pairs_hook=unique)
        if request.method == "GET":
            view = parse_rest(request, obj, response.link)
        else:
            view = parse_graph(request, obj)
        payload = zlib.compress(encoded(view))
        if self.used + len(payload) > self.capacity:
            raise Stop("retained material ceiling")
        self.used += len(payload)
        self._log("projected", payload, at=end.isoformat())
        return view, end, digest

    def _gap(self, repo, reason):
        self.failures[repo] = reason
        self.decisions[repo] = None
        self._log("source-gap", repo=repo, reason=reason)

    def listings(self):
        """Capture two distinct round-robin passes, returning stable listings only."""
        need(self.phase == "new", "no repeat")
        self.phase = "stopped"
        try:
            for run in (1, 2):
                active = {i: n for i, n in self.roster if i not in self.failures}
                while active:
                    for repo, name in tuple(active.items()):
                        pages = self.pages[repo][run - 1]
                        try:
                            cursor = pages[-1].following if pages else None
                            req = pulls(repo, name, run, int(cursor or 1))
                            view, end, digest = self._read(req)
                            rows = tuple((n, timestamp(t)) for n, t in view["rows"])
                            pages.append(flow.Page(repo, cursor, view["following"], end, digest, rows))
                            if flow.listing(self.approved, repo, pages, verified=True) is not None:
                                del active[repo]
                        except (ValueError, KeyError, TypeError, IndexError) as exc:
                            self._gap(repo, str(exc) if isinstance(exc, Gap) else "invalid listing")
                            del active[repo]
            for repo, captures in self.pages.items():
                if repo in self.failures:
                    continue
                self.keys[repo] = flow.stable_listing(self.approved, repo, *captures, verified=True)
                if self.keys[repo] is None:
                    self._gap(repo, "listing drift")
                elif not self.keys[repo]:
                    self.decisions[repo] = {}
        except Exception:
            self._log("global-stop")
            raise
        self.phase = "listed"
        return self.keys.copy()

    def _feed(self, repo, name, kind, number, comment=None):
        after, fixed, total = None, None, None
        cursors, ids, rows = set(), set(), []
        while True:
            request = detail(repo, name, kind, number, after, comment)
            obj, _, _ = self._read(request)
            connection = obj.pop("feed")
            count, batch = connection["totalCount"], connection["nodes"]
            need(type(count) is int and count >= 0 and type(batch) is list and len(batch) <= 100,
                 "connection shape")
            if fixed is None:
                fixed, total = obj, count
            need(fixed == obj and total == count and type(obj["id"]) is str and obj["id"],
                 "connection drift")
            for node in batch:
                key = node["id"]
                need(type(key) is str and key and key not in ids, "node duplication")
                ids.add(key)
                rows.append(node)
            info = connection["pageInfo"]
            if info["hasNextPage"] is False:
                need(len(rows) == total, "incomplete connection")
                return fixed, tuple(rows)
            after = info["endCursor"]
            need(info["hasNextPage"] is True and batch and len(rows) < total and
                 type(after) is str and after and after not in cursors, "invalid cursor")
            cursors.add(after)

    def _case(self, repo, name, number, assess):
        def review(kind, *data):
            try:
                decision = assess(repo, number, kind, *json.loads(encoded(data)))
            except Exception:
                raise Stop("external evidence review failed") from None
            if decision not in ("continue", "exclude", "gap"):
                raise Stop("missing stage decision")
            self._log("screen", repo=repo, number=number, stage=kind, decision=decision)
            return None if decision == "continue" else decision

        pr, issues = self._feed(repo, name, "closing", number)
        created = timestamp(pr["createdAt"])
        expected = next(t for page in self.pages[repo][0] for n, t in page.rows if n == number)
        need(created == expected, "PR date drift")
        if pr["mergedAt"] is None or not created < timestamp(pr["mergedAt"]) < self.hi:
            self._log("exclude", repo=repo, number=number, reason="no qualifying merge time")
            return "exclude"
        need(pr["baseRefName"] and pr["mergeCommit"], "uncertain merge")
        decision = review("closing", pr, issues)
        if decision:
            return decision
        # A current link is only a lead. The historical relation requires separate proof.
        need(len(issues) == 1, "historical link unresolved")
        issue, = issues
        public(issue["repository"], repo)
        target = issue["number"]
        need(type(target) is int and target > 0, "issue number")
        if not self.lo <= timestamp(issue["createdAt"]) < created:
            self._log("exclude", repo=repo, number=number, reason="issue creation order or window")
            return "exclude"
        summary, events = self._feed(repo, name, "timeline", target)
        need(summary["id"] == issue["id"] and summary["createdAt"] == issue["createdAt"],
             "issue drift")
        decision = review("timeline", summary, events)
        if decision:
            return decision
        for kind, no, source in (("issue-edits", target, issue), ("pr-edits", number, pr),
                                 ("comments", target, issue), ("commits", number, pr)):
            meta, rows = self._feed(repo, name, kind, no)
            need(meta["id"] == source["id"], "identity drift")
            if kind == "commits":
                need(meta == pr, "merge provenance drift")
                for commit in [pr["mergeCommit"]] + [r["commit"] for r in rows]:
                    timestamp(commit["authoredDate"])
                    timestamp(commit["committedDate"])
                    parents = commit["parents"]
                    need(parents["totalCount"] == len(parents["nodes"]), "truncated parents")
            decision = review(kind, meta, rows)
            if decision:
                return decision
            if kind == "comments":
                for comment in rows:
                    if timestamp(comment["createdAt"]) < self.hi:
                        info, edits = self._feed(repo, name, "comment-edits", target, comment["id"])
                        decision = review("comment-edits", info, edits)
                        if decision:
                            return decision
        return "needs-evidence"

    def details(self, assess):
        """Visit one PR per active repository per round. No automatic admission."""
        need(self.phase == "listed", "complete both passes first")
        self.phase = "stopped"
        progress = {i: {} for i, _ in self.roster}
        self.progress = progress
        try:
            for turn in range(max(len(v or ()) for v in self.keys.values())):
                for repo, name in self.roster:
                    queue = self.keys[repo]
                    if repo in self.failures or not queue or turn >= len(queue):
                        continue
                    _, number = queue[turn]
                    try:
                        result = self._case(repo, name, number, assess)
                    except (ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
                        result = "gap"
                        self._gap(repo, str(exc) if isinstance(exc, Gap) else "incomplete detail")
                    self._log("disposition", repo=repo, number=number, result=result)
                    if result == "gap" and repo not in self.failures:
                        self._gap(repo, "unavailable historical evidence")
                    progress[repo][repo, number] = result
                    if turn + 1 == len(queue) and result == "exclude" and all(
                            d == "exclude" for d in progress[repo].values()):
                        self.decisions[repo] = progress[repo].copy()
        except Exception:
            self._log("global-stop")
            raise
        self.phase = "finished"
        return progress
