"""All exchanges use fabricated public metadata in memory. No transport library."""
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
import zlib

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "accelerated")]
import acquisition as a

ROSTER = tuple((i, f"fiction/project{i}") for i in range(1, 31))
APPROVAL = datetime(2027, 1, 5, tzinfo=timezone.utc)
NOW = datetime(2027, 2, 4, tzinfo=timezone.utc)
OPEN = "2026-01-01T00:00:00Z"
MADE = "2026-06-02T00:00:00Z"
END = "2026-12-01T00:00:00Z"
OLD = "2025-12-31T23:59:59Z"


def ok(data, link=""):
    return a.Response(200, a.encoded(data), True, link)


def item(n, created=MADE, repo=1):
    return dict(number=n, created_at=created, body="Never log this",
                state="closed", base=dict(repo=dict(id=repo, private=False, visibility="public")))


def page(n):
    return (f'<https://api.github.com/repositories/1/pulls?state=all&sort=created'
            f'&direction=desc&per_page=100&page={n}>; rel="next"')


def graph(req):
    ident = dict(databaseId=req.repo, visibility="PUBLIC")
    case = dict(id="issue", number=1, createdAt=OPEN)
    commit = dict(oid="a"*40, authoredDate=MADE, committedDate=MADE,
                  parents=dict(totalCount=0, nodes=[]))
    pr = dict(id="pr", number=int(req.position), createdAt=MADE, mergedAt="2026-09-01T12:00:00Z",
              baseRefName="main", mergeCommit=commit)
    stage = req.stage
    meta = pr if stage in ("closing", "pr-edits", "commits") else case
    row = dict(id=stage)
    if stage == "timeline":
        row.update(__typename="ReopenedEvent", createdAt=MADE)
    if stage == "closing":
        row = dict(case, repository=ident)
    if stage == "comments":
        row.update(createdAt=MADE)
    if stage == "comment-edits":
        meta = dict(id="comments", issue=dict(number=1, repository=ident))
    if stage == "commits":
        row["commit"] = commit
    more = stage == "timeline" and not json.loads(req.body)["variables"]["after"]
    if more:
        row["id"] = "pre"
    meta["feed"] = dict(nodes=[row], totalCount=2 if stage == "timeline" else 1,
                        pageInfo=dict(hasNextPage=more, endCursor="cursor"))
    return {"data": {"target": meta} if stage == "comment-edits" else
            {"repository": dict(ident, target=meta)}}


class Acquisition(unittest.TestCase):
    def runbook(self, send=lambda r: ok([]), **changes):
        self.issued, self.audit = [], []
        def transport(req):
            self.assertEqual(json.loads(self.audit[-1].metadata)["event"], "issued")
            self.issued.append(req)
            return send(req)
        args = dict(transport=transport, clock=lambda: NOW, authorize=lambda *args: True,
                    journal=lambda row: self.audit.append(row) is None)
        return a.Capture(APPROVAL, ROSTER, **(args | changes))

    def test_listing_order_boundaries_and_immutable_receipts(self):
        def fake(req):
            if req.repo != 1:
                return ok([])
            if req.position == "1":
                return ok([item(6, END), item(3), item(5), item(2, OPEN)], page(2))
            return ok([item(1, OLD)], page(3))
        client = self.runbook(fake)
        self.assertEqual(client.listings()[1], ((1, 5), (1, 3), (1, 2)))
        self.assertEqual([r.repo for r in self.issued], (list(range(1, 31))+[1])*2)
        self.assertIn("state=all&sort=created&direction=desc&per_page=100&page=1", self.issued[0].url)
        self.assertEqual(client.count, 62)
        previous, used = "0"*64, 0
        for record in self.audit:
            doc = json.loads(record.metadata)
            self.assertEqual(doc["previous"], previous)
            previous = record.digest
            self.assertEqual(sha256(record.projection).hexdigest(), doc["projection"])
            if record.projection:
                self.assertNotIn(b"Never log this", zlib.decompress(record.projection))
                used += len(record.projection)
            self.assertEqual(used, doc["retained"])
        self.assertEqual(client.head, previous)
        with self.assertRaises(FrozenInstanceError):
            self.audit[0].metadata = b"bad"
        with self.assertRaises(a.Gap):
            client.listings()

    def test_drift_order_and_link_failures(self):
        for failure in (ok([item(9)]), ok([item(3, OPEN), item(5)]), ok([item(5), item(5)]),
                        ok([item(5, repo=3)]), ok([item(5)], page(4)),
                        ok([item(5)], page(2).replace("api.github.com", "example.invalid")),
                        ok([item(5)], page(2).replace("state=all", "state=open")),
                        a.Response(302, b"", True), a.Response(200, b"[]", False)):
            def fake(req):
                if req.repo != 1:
                    return ok([])
                return ok([item(5)]) if req.stage == "listing-1" else failure
            client = self.runbook(fake)
            self.assertIsNone(client.listings()[1])
            self.assertIsNone(client.decisions[1])
            self.assertEqual(client.keys[2], ())

    def test_global_stops_and_no_retries(self):
        for opts, count in ((dict(authorize=lambda *x: False), 0), (dict(journal=lambda r: False), 0),
                            (dict(clock=lambda: APPROVAL), 0), (dict(retained=1), 1),
                            (dict(requests=3), 3), (dict(send=lambda r: a.Response(403, b"x", True)), 1),
                            (dict(send=lambda r: a.Response(429, b"x", True)), 1),
                            (dict(send=lambda r: a.Response(200, b"[]", True, exhausted=True)), 1),
                            (dict(send=lambda r: 1/0), 1)):
            client = self.runbook(**opts)
            with self.assertRaises(a.Stop):
                client.listings()
            self.assertEqual(len(self.issued), count)
            self.assertEqual(client.phase, "stopped")
            with self.assertRaises(a.Gap):
                client.details(None)
        for opts in (dict(requests=20_001), dict(retained=a.SIZE+1)):
            with self.assertRaises(a.Gap):
                self.runbook(**opts)

    def test_nested_pagination_and_rounds(self):
        def send(req):
            if req.method == "GET":
                return ok([item(3, repo=req.repo), item(2, repo=req.repo)] if req.repo <= 2 else [])
            return ok(graph(req))
        client = self.runbook(send)
        client.listings()
        def assess(repo, number, stage, meta, nodes):
            if stage == "timeline":
                self.assertEqual(len(nodes), 2)
            return "exclude" if number == 2 else "continue"
        progress = client.details(assess)
        self.assertEqual(progress[1], {(1, 3): "needs-evidence", (1, 2): "exclude"})
        self.assertEqual([(r.repo, r.position) for r in self.issued if r.stage == "closing"],
                         [(1, "3"), (2, "3"), (1, "2"), (2, "2")])
        self.assertEqual([r.stage for r in self.issued[60:68]],
                         ["closing", "timeline", "timeline", "issue-edits", "pr-edits",
                          "comments", "comment-edits", "commits"])
        self.assertEqual(json.loads(self.issued[62].body)["variables"]["after"], "cursor")
        for request in self.issued[60:]:
            self.assertEqual(request.url, "https://api.github.com/graphql")
            text = json.loads(request.body)["query"]
            self.assertTrue(text.startswith("query("))
            self.assertEqual(text.count("{"), text.count("}"))
            self.assertNotIn("mutation", text)

    def test_references_preserve_both_endpoints_and_reject_private_sources(self):
        req = a.detail(1, "fiction/project1", "timeline", 1, None)
        query = json.loads(req.body)["query"]
        self.assertEqual(query.count("isCrossRepository"), 2)
        self.assertEqual(query.count("... on Issue { id number repository"), 4)
        self.assertEqual(query.count("... on PullRequest { id number repository"), 5)
        issue = dict(__typename="Issue", id="I", number=1,
                     repository=dict(databaseId=1, visibility="PUBLIC"))
        pr = dict(__typename="PullRequest", id="P", number=2,
                  repository=dict(databaseId=2, visibility="PUBLIC"))
        commit = dict(__typename="Commit", oid="a"*40, repository=pr["repository"])
        data = graph(req)
        nodes = data["data"]["repository"]["target"]["feed"]["nodes"]
        for kind in ("ConnectedEvent", "DisconnectedEvent", "ClosedEvent"):
            for left, right in ((issue, pr), (pr, issue)):
                fields = (dict(source=left, subject=right, isCrossRepository=True)
                          if kind != "ClosedEvent" else dict(closer=pr if left == issue else commit))
                event = dict(__typename=kind, **fields)
                nodes[0] = event
                self.assertEqual(a.parse_graph(req, data)["feed"]["nodes"][0], event)
                for name in ("closer",) if kind == "ClosedEvent" else ("source", "subject"):
                    restricted = fields[name] | {"repository": dict(databaseId=2, visibility="PRIVATE")}
                    nodes[0] = event | {name: restricted}
                    with self.assertRaises(a.Gap):
                        a.parse_graph(req, data)

    def test_verified_time_contradictions_do_not_suspend_ranking(self):
        for field, value, expected in (("mergedAt", MADE, "exclude"),
                                       ("mergedAt", END, "exclude"),
                                       ("mergedAt", None, "exclude"),
                                       ("issue", MADE, "exclude"), ("issue", OLD, "exclude"),
                                       ("baseRefName", None, "gap"),
                                       ("mergedAt", "invalid", "gap")):
            def send(req):
                if req.method == "GET":
                    return ok([item(3)] if req.repo == 1 else [])
                data = graph(req)
                case = data["data"]["repository"]["target"]
                if field == "issue":
                    case["feed"]["nodes"][0]["createdAt"] = value
                else:
                    case[field] = value
                return ok(data)
            with self.subTest(field=field, value=value):
                client = self.runbook(send)
                client.listings()
                self.assertEqual(client.details(lambda *args: "continue")[1][1, 3], expected)
                self.assertEqual(client.decisions[1] is None, expected == "gap")
                self.assertEqual(len(self.issued), 61)

    def test_unverifiable_detail_cannot_pass(self):
        for fault in ("count", "cursor", "identity", "denial", "incomplete"):
            def send(req):
                if req.method == "GET":
                    return ok([item(3)] if req.repo == 1 else [])
                data = graph(req)
                repo = data["data"]["repository"]
                connection = repo["target"]["feed"]
                if fault == "count":
                    connection["totalCount"] = 2
                elif fault == "cursor":
                    connection["pageInfo"]["hasNextPage"] = True
                    connection["totalCount"] = 3
                elif fault == "identity":
                    repo["visibility"] = "PRIVATE"
                elif fault == "denial":
                    data["errors"] = [{"type":"FORBIDDEN"}]
                else:
                    connection["nodes"] = [None]
                return ok(data)
            client = self.runbook(send)
            client.listings()
            if fault == "denial":
                with self.assertRaises(a.Stop):
                    client.details(None)
            else:
                self.assertEqual(client.details(None)[1][1, 3], "gap")
                self.assertIsNone(client.decisions[1])


if __name__ == "__main__":
    unittest.main()
