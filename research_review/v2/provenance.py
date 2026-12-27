"""Offline structural projection of complete archived facts. No external data access.

Evidence digests bind externally checked records. Their presence cannot itself
authenticate an archive, establish coverage or recover an undocumented event.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import re

START = datetime(2026, 1, 1, tzinfo=timezone.utc)
END = datetime(2026, 12, 1, tzinfo=timezone.utc)
FRAME = (4209988, 10980438, 381473785, 140365570, 32901126, 9770554, 9322649,
         4834499, 10323585, 1624565, 32465333, 7776734, 54639247, 12749544,
         1153172, 23727790, 2793435, 3375726, 10287253, 28817644, 76537871,
         3259921, 12830126, 642279, 49691605, 46265696, 294745720, 7972982,
         347277349, 8403291)
PROOFS = ("identity", "versions", "links", "timeline", "integration", "history", "trees")


class Gap(ValueError):
    """Required evidence is missing or inconsistent. Suspend this repository."""


class Excluded(ValueError):
    """A documented fact contradicts the structural criteria."""


def need(value, reason):
    if not value:
        raise Gap(reason)


def keep(value, reason):
    if not value:
        raise Excluded(reason)


def utc(t):
    need(type(t) is datetime and t.utcoffset() is not None, "missing aware timestamp")
    return t.astimezone(timezone.utc)


def oid(value, digits=40):
    return type(value) is str and re.fullmatch(f"[0-9a-f]{{{digits}}}", value)


@dataclass(frozen=True)
class Candidate:
    repo: int
    issue: int
    pr: int
    merged: datetime
    merge_sha: str
    revisions: tuple
    title: str
    body: str
    path: str
    before: bytes
    after: bytes
    base_tests: dict
    merged_tests: dict
    missing_push: tuple
    history_flags: tuple
    pr_opened: datetime


def _issue(r):
    repo, issue, pr = r["repo"], r["issue"], r["pr"]
    need(all(type(i) is int and i > 0 for i in (repo, issue, pr)) and
         repo in FRAME and issue != pr, "identity")
    opened, created, merged = map(utc, (r["opened"], r["pr_opened"], r["merged"]))
    keep(START <= opened < created < merged < END, "issue, PR or merge time")
    versions = [(utc(t), title, body) for t, title, body in r["versions"]]
    need(versions and all(a[0] <= b[0] for a, b in zip(versions, versions[1:])),
         "missing or unordered issue history")
    published, title, body = versions[0]
    need(opened <= published and type(title) is type(body) is str, "original version")
    need(all(t is None and b is None for _, t, b in versions[1:]), "later text is out of scope")
    keep(published < created, "late issue")
    mode = r["text_proof"]
    need(mode in ("unedited", "archived_original"), "original text provenance")
    if mode == "unedited":
        need(len(versions) == 1 and r["last_edited"] is None, "edited live text")
    else:
        # External receipt must authenticate the first public revision. Never use a diff.
        need(oid(r["evidence"]["original"], 64), "unverified issue archive")
        need(len(versions)>1 and r["last_edited"] is not None, "edit markers inconsistent")
        need(utc(r["last_edited"]) == versions[-1][0], "edit timeline unreconciled")
    keep(title.strip() and "\0" not in title+body, "empty or binary issue")
    title.encode("utf8")
    body.encode("utf8")
    references = tuple(r["references"])
    keep(len(references) == 1, "nonunique closing reference")
    source, number = references[0]
    need(type(source) is type(number) is int, "closing identity")
    keep((source, number) == (repo, issue),
         "inconsistent candidate issue link")
    events = [(utc(t), kind, origin, closer) for t, kind, origin, closer in r["events"]
              if utc(t) < END]
    need(all(kind in ("pr", "commit", "other", "reopen") for _, kind, _, _ in events),
         "unresolved closing history")
    keep(len(events) == 1, "nonunique issue lifecycle")
    closed, kind, origin, closer = events[0]
    if kind in ("pr", "commit"):
        need(type(origin) is int and (type(closer) is int if kind == "pr" else oid(closer)),
             "missing closer")
    keep(merged <= closed and origin == repo and
         (kind == "pr" and closer == pr or kind == "commit" and closer == r["merge_sha"]),
         "no unique closing merge")
    if kind == "commit":
        by_pr = {}
        for number, integration in r["integrations"]:
            need(type(number) is int and number > 0 and number not in by_pr
                 and oid(integration), "integration inventory")
            by_pr[number] = integration
        need(by_pr.get(pr) == closer, "integration not reconciled")
        keep(sum(h == closer for h in by_pr.values()) == 1, "ambiguous commit closer")
    return published, title, body, merged, (mode, bool(body.strip()), kind)


def _test(path):
    *dirs, name = path.split("/")
    return bool({"test", "tests"} & set(dirs) and name.endswith(".py") and
                (name.startswith("test_") or name.endswith("_test.py")))


def _plain(entry):
    mode, data = entry
    need(type(data) is bytes and type(mode) is str, "blob data")
    keep(mode == "100644" and b"\0" not in data, "nonordinary or binary file")
    try:
        data.decode("utf8")
    except UnicodeError:
        raise Excluded("non-UTF-8 file") from None
    return data


def _delta(a, b):
    need(type(a) is type(b) is dict, "missing complete tree")
    for tree in (a, b):
        need(all(type(k) is str and k and entry is not None for k, entry in tree.items()),
             "invalid tree entry")
    return {k: (a.get(k), b.get(k)) for k in a.keys() | b.keys() if a.get(k) != b.get(k)}


def classify(change):
    """Apply the same path and mode gate to manifests and materialized data."""
    implementations, tests = [], []
    for path, (old, new) in sorted(change.items()):
        need(type(path) is str and not any(c in path for c in ("\0", "\\")) and
             all(p not in ("", ".", "..") for p in path.split("/")), "ambiguous path")
        path.encode("utf8")
        for pair in (old,new):
            if pair is not None:
                keep(pair[0]=="100644","nonordinary file")
        if _test(path):
            if new is not None:
                tests.append(path)
        elif path.endswith((".md", ".rst", ".txt")) and (
                path.split("/")[0] in ("doc", "docs", "changelog", "changes", "news") or
                ("/" not in path and path.partition(".")[0] in ("README", "CHANGELOG", "CHANGES"))):
            continue
        else:
            keep(path.endswith(".py") and old and new and
                 not set(path.split("/")[:-1]) & {"test", "tests", "doc", "docs"} and
                 path.split("/")[-1] not in ("setup.py", "conftest.py"), "other file")
            implementations.append(path)
    keep(len(implementations) == 1 and tests, "need one implementation and changed tests")
    return implementations[0]


def _change(r):
    target, head, merge = r["target"], r["head"], r["merge_sha"]
    bases, parents = tuple(r["merge_bases"]), tuple(r["parents"])
    need(all(oid(k) for k in (target, head, merge, *bases, *parents)) and
         len({target, head, merge}) == 3 and parents, "revision identity")
    need(type(r["branch"]) is str and r["branch"].strip(), "missing PR destination")
    need(r["default_status"] in ("verified_default", "other", "unknown"), "branch evidence")
    need(bases, "missing merge base")
    keep(len(bases) == 1 and parents in ((target, head), (target,)), "integration parents")
    trees = r["trees"]
    base, result = trees[target], trees[merge]
    change = _delta(base, result)
    keep(change == _delta(trees[bases[0]], trees[head]), "different integration delta")
    path = classify(change)
    for pair in change.values():
        for entry in pair:
            if entry is not None:
                _plain(entry)
    def modules(tree):
        return {p: _plain(tree[p]) for p in sorted(tree) if _test(p)}
    return path, _plain(base[path]), _plain(result[path]), modules(base), modules(result)


def _clocks(r, path, published, merged):
    history = r["history"]
    need(type(history) is dict and r["head"] in history and r["target"] not in history and
         r["merge_sha"] not in history and all(oid(key) for key in history), "revision census")
    clocks, missing = [], []
    for key, (author, committer, pushes, paths) in history.items():
        need(type(pushes) in (tuple, list) and type(paths) in (tuple, list)
             and all(type(p) is str and p for p in paths), "revision evidence")
        dates = utc(author), utc(committer)
        need(max(dates) <= merged, "post-merge revision")
        if path in paths:
            if not pushes:
                missing.append(key)
            clocks.extend(dates)
            clocks.extend(map(utc, pushes))
    need(clocks, "missing implementation revision")
    keep(published < min(clocks), "publication did not precede every implementation clock")
    return tuple(sorted(history)), tuple(sorted(missing))


def validate(record):
    """One complete source projection. See SOURCES.md for the exact input contract."""
    r = record
    try:
        need(all(oid(r["evidence"][k], 64) for k in PROOFS), "incomplete source receipts")
        published, title, body, merged, flags = _issue(r)
        path, old, new, base, changed = _change(r)
        commits, missing = _clocks(r, path, published, merged)
        return Candidate(r["repo"], r["issue"], r["pr"], merged, r["merge_sha"], commits,
                         title, body, path, old, new, base, changed, missing,
                         flags + (r["default_status"], len(r["parents"])), utc(r["pr_opened"]))
    except (Gap, Excluded):
        raise
    except (TypeError, KeyError, IndexError, ValueError, OverflowError, AttributeError):
        raise Gap("incomplete or malformed source projection") from None


def deduplicate(candidates, links):
    """Map (repo, PR) to the earliest member in its connected group."""
    rows, adjacent, seen, issues = {}, {}, {}, set()
    for case in candidates:
        key = case.repo, case.pr
        issue = case.repo, case.issue
        need(key not in rows and issue not in issues, "conflicting issue or PR identity")
        rows[key], adjacent[key] = case, set()
        issues.add(issue)
        pair = tuple(sha256(b.replace(b"\r\n", b"\n").replace(b"\r", b"\n")).digest()
                     for b in (case.before, case.after))
        for identity in (pair, case.merge_sha, *case.revisions):
            other = seen.setdefault(identity, key)
            adjacent[key].add(other)
            adjacent[other].add(key)
    for a, b, kind in links:
        need(a in rows and b in rows and a != b and kind in
             ("duplicate", "backport", "cherry_pick"), "unresolved explicit link")
        adjacent[a].add(b)
        adjacent[b].add(a)
    result = {}
    for key in sorted(rows):
        if key in result:
            continue
        group, stack = set(), [key]
        while stack:
            node = stack.pop()
            if node not in group:
                group.add(node)
                stack.extend(adjacent[node])
        winner = min(group, key=lambda k: (rows[k].merged, *k))
        result.update(dict.fromkeys(sorted(group), winner))
    return result
