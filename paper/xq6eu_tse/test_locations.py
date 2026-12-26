"""Verify the distinction between identical source content and other paths."""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from locations import (Location, PLAN, catalog, checked_archive, git_blob, layout, verify_receipts)
from records import Source, file_hash, sha, wire


class TestSources(unittest.TestCase):
    def setUp(self):
        self.body = b"test\n"
        self.info = Location("test/test-repo", "a"*40, "tests/a b.py", 3, sha(self.body), len(self.body))
        self.dup = Location("test/other", "b"*40, "tests/a b.py", 5, sha(self.body), len(self.body))

    def event(self, obj, t):
        blob = git_blob(self.body)
        return dict(seal=obj.seal(), plan=file_hash(PLAN), attempts=[dict(
            start=f"2026-12-26T19:10:0{t}Z", end=f"2026-12-26T19:10:0{t+1}Z",
            transport="github", status="ok", reported=blob, blob=blob, digest=obj.content, size=obj.size)])

    def test_git_and_location(self):
        self.assertNotEqual(self.info.seal(), self.dup.seal())
        self.assertEqual(self.info.content, self.dup.content)
        self.assertEqual(git_blob(self.body), "9daeafb9864cf43055ae93beb0afd6c7d144bfa4")
        self.assertTrue(self.info.url().endswith("tests/a%20b.py"))
        for path in ("../file.py", "/test.py", "foo\\x.py", "foo//bar.py", "foo\ntest.py"):
            with self.assertRaises(ValueError):
                Location("a/b", "c"*40, path, 1, sha(b"x"), 1)
        with self.assertRaises(ValueError):
            Location("a/b", "main", "ok.py", 1, sha(b"x"), 1)

    def test_duplicate_reordered_incomplete_or_stale(self):
        a = self.event(self.info, 0)
        b = self.event(self.dup, 2)
        with tempfile.TemporaryDirectory() as target:
            path = Path(target)/"fixture"
            def run(items):
                path.write_bytes(b"".join(wire(i)+b"\n" for i in items))
                return verify_receipts([self.info, self.dup], path)
            self.assertEqual(list(run([a,b]).values()), ["github"]*2)
            for bad in ([a,a], [b,a], [a], [a,b,a]):
                with self.assertRaises(ValueError):
                    run(bad)
            for key, value in (("reported", "0"*40), ("size", 3), ("digest", "a"*64)):
                changed = self.event(self.dup, 2)
                changed["attempts"][0][key] = value
                with self.assertRaises(ValueError):
                    run([a,changed])
            partial = self.event(self.dup,2)
            partial["attempts"] = [dict(transport="github", start="2026-12-26T19:10:02Z",
                                       end="2026-12-26T19:10:04Z",status="no bytes")]
            self.assertEqual(run([a,partial])[self.dup.key()], "missing")

    def test_two_guesses_and_neither(self):
        e = dict(input_sha256="abc", legacy_sha256="def", earlier_C="0", earlier_L="1")
        self.assertEqual(layout("abc", e), (0,1))
        self.assertEqual(layout("xyz", dict(e, earlier_C="1")), (1,1))
        self.assertEqual(layout("abc", dict(e, legacy_sha256="abc", earlier_L="0")), (0,0))
        with self.assertRaises(ValueError):
            layout("def", e)

    def test_original_roster(self):
        with Source() as source, checked_archive(9) as archive:
            before, todo, lookup, sites, fixtures = catalog(source,archive)
        self.assertEqual(len(before),249)
        self.assertEqual(len(todo),76)
        self.assertEqual(sum(r.size for r in todo),2303604)
        self.assertEqual(set(lookup),set(sites))
        self.assertEqual(sum(r.key() in before for r in todo),0)
        self.assertEqual(len(fixtures),504)


if __name__ == "__main__":
    unittest.main()
