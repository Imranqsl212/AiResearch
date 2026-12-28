"""Local temporary storage and fabricated session responses only."""
from datetime import datetime, timezone
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "accelerated")]
import acquisition as a
import custody as c

NAMES = tuple((n, f"fiction/project{n}") for n in range(1, 31))
APPROVED = datetime(2027, 1, 5, tzinfo=timezone.utc)
NOW = datetime(2027, 2, 5, tzinfo=timezone.utc)


class Fake:
    def __init__(self):
        self.calls = []
        self.history = []
        self.status_code = 200
        self.headers = {"Content-Type": "application/json", "Content-Length": "2",
                        "X-GitHub-Api-Version-Selected": a.VERSION}
        self.content = b"[]"

    def request(self, method, url, **options):
        self.calls.append((method, url, options))
        self.url = url
        return self

    def iter_content(self, chunk_size):
        yield self.content

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass


class TestCustody(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "private"
        self.log = c.Journal(self.root, NAMES)
        self.addCleanup(self.log.close)
        self.session = Fake()
        self.config = dict(approved=APPROVED, roster_sha256=c.roster_digest(NAMES),
                           clock=lambda: NOW, authorize=lambda *args: True,
                           timeout=1, max_bytes=10000)
        self.client = a.Capture(APPROVED, NAMES, journal=self.log, clock=self.config["clock"],
                                transport=c.HTTPS(self.session, self.log, **self.config),
                                authorize=self.config["authorize"])

    def verify(self):
        self.log.close()
        return c.replay(self.root, NAMES, expected_head=self.client.head)

    def test_end_to_end_durability(self):
        with patch.object(c.os, "fsync", wraps=os.fsync) as sync:
            self.assertEqual(set(self.client.listings().values()), {()})
            self.assertEqual(sync.call_count, 180)
        for method, url, options in self.session.calls:
            self.assertEqual(method, "GET")
            self.assertTrue(options["verify"])
            self.assertFalse(options["allow_redirects"])
            self.assertEqual(options["timeout"], 1)
        self.assertEqual(len(self.session.calls), 60)
        final = self.verify()
        self.assertEqual(final, self.log.checkpoint)
        self.assertEqual(final.retained, self.client.used)
        self.assertEqual(final.requests, 60)
        with self.assertRaises(FileExistsError):
            c.Journal(self.root, NAMES)
        with self.assertRaises(a.Stop):
            c.replay(self.root, NAMES, expected_head=c.ZERO)
        with self.assertRaises(a.Stop):
            c.replay(self.root, NAMES[::-1], expected_head=final.head)

    def test_torn_and_changed_binary_frames(self):
        self.client.listings()
        self.log.close()
        path = self.root / c.FILE
        data = path.read_bytes()
        for changed in (data[:-3], data[:-1] + bytes([data[-1] ^ 1]),
                        data+b"x", data.replace(b'"count":1,', b'"count":2,', 1)):
            path.write_bytes(changed)
            with self.assertRaises(a.Stop):
                self.verify()

    def test_fsync_denial_before_exchange(self):
        with patch.object(c.os, "fsync", side_effect=OSError("simulated")):
            with self.assertRaises(a.Stop):
                self.client.listings()
        self.assertFalse(self.session.calls)
        with self.assertRaises(a.Stop):
            self.verify()

    def test_double_gate_and_wrong_identity(self):
        with self.assertRaises(a.Stop):
            c.HTTPS(self.session, self.log, **(self.config | dict(roster_sha256=c.ZERO)))
        self.client.transport = c.HTTPS(self.session, self.log, **(
            self.config | dict(authorize=lambda *args: False)))
        with self.assertRaises(a.Stop):
            self.client.listings()
        self.assertFalse(self.session.calls)
        self.assertEqual(self.verify().state, "stopped")

    def test_no_unissued_or_altered_query(self):
        req = a.detail(1, NAMES[0][1], "closing", 2, None)
        with self.assertRaises(a.Stop):
            self.client.transport(req)
        self.client.count = 1
        with self.assertRaises(a.Stop):
            self.client._log("issued", repo=1, stage=req.stage, position=req.position,
                             method=req.method, url=req.url, headers=req.headers,
                             request_body=req.body.decode().replace("query(", "mutation("))
        self.assertFalse(self.session.calls)

    def test_other_project_path_never_issued(self):
        req = a.pulls(1, NAMES[1][1], 1, 1)
        with self.assertRaises(a.Stop):
            self.client._read(req)
        self.assertFalse(self.session.calls)

    def test_version_disagreement_stops(self):
        self.session.headers["X-GitHub-Api-Version-Selected"] = "different"
        with self.assertRaises(a.Stop):
            self.client.listings()
        self.assertEqual(len(self.session.calls), 1)
        self.assertEqual(self.verify().state, "stopped")

    def test_post_bound_to_one_issuance(self):
        req = a.detail(1, NAMES[0][1], "closing", 2, None)
        self.client.count = 1
        self.client._log("issued", repo=req.repo, stage=req.stage, position=req.position,
                         method=req.method, url=req.url, headers=req.headers, request_body=req.body.decode())
        self.client.transport(req)
        method, url, options = self.session.calls[0]
        self.assertEqual((method, url, options["data"]), ("POST", req.url, req.body))
        with self.assertRaises(a.Stop):
            self.client.transport(req)
        self.assertEqual(len(self.session.calls), 1)
        with self.assertRaises(a.Stop):
            self.verify()

    def test_no_redirect_or_recovery(self):
        self.session.history = [object()]
        with self.assertRaises(a.Stop):
            self.client.listings()
        self.assertEqual(len(self.session.calls), 1)
        self.assertEqual(self.verify().state, "stopped")

    def test_exhausted_service(self):
        self.session.headers["X-RateLimit-Remaining"] = "0"
        with self.assertRaises(a.Stop):
            self.client.listings()
        self.assertEqual(len(self.session.calls), 1)
        self.assertEqual(self.verify().state, "stopped")

    def test_response_reserve(self):
        self.client.transport = c.HTTPS(self.session, self.log, **(self.config | dict(max_bytes=1)))
        with self.assertRaises(a.Stop):
            self.client.listings()
        self.assertEqual(len(self.session.calls), 1)
        self.assertEqual(self.verify().state, "stopped")


if __name__ == "__main__":
    unittest.main()
