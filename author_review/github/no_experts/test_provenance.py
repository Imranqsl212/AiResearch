"""Synthetic source records only. No code from an input record is executed."""
from copy import deepcopy
from dataclasses import replace
from datetime import timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance as p

BASE, HEAD, MERGE, ORIGINAL = (c*40 for c in "abcd")
SRC, TEST = "src/fiction/sample.py", "tests/test_example.py"
T, H, REPO = p.START, timedelta(hours=1), p.FRAME[0]


def blob(text):
    return ("100644", text.encode())


def source():
    old = {SRC: blob("def f(x): return x\n"), "tests/test_old.py": blob("# retained")}
    new = old | {SRC: blob("def f(x): return x+1\n"), TEST: blob("# new")}
    return dict(repo=REPO, issue=8, pr=9, opened=T, versions=[(T, "Example", "Original issue")],
                pr_opened=T+3*H, merged=T+5*H, references=[(REPO, 8, T+4*H)],
                events=[(T+5*H, "pr", REPO, 9)], branch="main", default_branch="main",
                integrations=[(9,MERGE)], strategy="merge", target=BASE, head=HEAD, merge_sha=MERGE, parents=(BASE, HEAD),
                merge_bases=[BASE], history={HEAD: (T+H, T+2*H, [], [SRC, TEST])},
                trees={BASE: old, HEAD: new, MERGE: deepcopy(new)},
                evidence={name: "a"*64 for name in p.PROOFS})


class SourceProjection(unittest.TestCase):
    def test_creation_boundary_and_independent_test_inventories(self):
        r = source()
        c = p.validate(r)
        self.assertEqual((c.title, c.body, c.path), ("Example", "Original issue", SRC))
        self.assertEqual(c.missing_push, (HEAD,))
        self.assertEqual(c.before, r["trees"][BASE][SRC][1])
        self.assertEqual(set(c.merged_tests), set(c.base_tests) | {TEST})
        r["trees"][BASE][TEST] = blob("# earlier")
        r.update(strategy="squash", parents=[BASE], events=[(T+6*H, "commit", REPO, MERGE)])
        self.assertEqual(p.validate(r).base_tests[TEST], b"# earlier")

    def test_entire_test_census_excludes_root(self):
        r = source()
        for tree in r["trees"].values():
            tree["unit_test.py"] = blob("# unchanged")
        c = p.validate(r)
        self.assertNotIn("unit_test.py", c.base_tests)
        self.assertNotIn("unit_test.py", c.merged_tests)

    def test_full_inventory_before_commit_attribution(self):
        r = source() | dict(events=[(T+5*H, "commit", REPO, MERGE)])
        for missing in ([], [(9,HEAD)], [(9,MERGE),(9,MERGE)]):
            with self.assertRaises(p.Gap):
                p.validate(r | dict(integrations=missing))
        with self.assertRaises(p.Excluded):
            p.validate(r | dict(integrations=[(9,MERGE),(10,MERGE)]))
        self.assertEqual(p.validate(r | dict(integrations=[(10,HEAD),(9,MERGE)])).pr,9)

    def test_minimize_later_versions(self):
        r = source()
        r["versions"].append((p.END, "Later", "Different"))
        with self.assertRaises(p.Gap):
            p.validate(r)

    def test_cutoff_ignores_later_edits_and_reopenings(self):
        r = source()
        r["versions"].append((p.END, None, None))
        r["events"].append((p.END, "reopen", None, None))
        self.assertEqual(p.validate(r).body, "Original issue")
        for change in (dict(opened=T-H), dict(pr_opened=T), dict(merged=p.END),
                       dict(events=[(p.END, "pr", REPO, 9)]),
                       dict(events=[(T+4*H, "pr", REPO, 9)]),
                       dict(events=[(T+5*H, "pr", REPO, 9), (T+6*H, "reopen", None, None)]),
                       dict(events=[(T+5*H, "commit", REPO, HEAD)]),
                       dict(versions=[(T, "A", "B"), (T+H, None, None)]),
                       dict(versions=[(T, "A", "  ")]), dict(references=[]),
                       dict(references=[(REPO, 8, T+4*H), (REPO, 10, T+4*H)]),
                       dict(references=[(p.FRAME[1], 8, T+4*H)])):
            with self.subTest(change=change), self.assertRaises(p.Excluded):
                p.validate(r | change)

    def test_all_implementation_clocks_and_missing_sources(self):
        r = source()
        for row in ((T, T+H, [], [SRC]), (T+H, T, [], [SRC]),
                    (T+H, T+H, [T+H, T.astimezone(timezone(4*H))], [SRC])):
            with self.subTest(row=row), self.assertRaises(p.Excluded):
                p.validate(r | dict(history=r["history"] | {ORIGINAL: row}))
        for change in (dict(versions=[]), dict(evidence={}), dict(events=None),
                       dict(history={}), dict(history={HEAD: (T, None, [], [SRC])}),
                       dict(history={HEAD: (T, T+H, [], [TEST])}), dict(trees={}),
                       dict(opened=T.replace(tzinfo=None)), dict(repo=0), dict(merge_sha="abc")):
            with self.subTest(change=change), self.assertRaises(p.Gap):
                p.validate(r | change)

    def test_incomplete_evidence_is_not_a_rejection(self):
        for change in (dict(branch=4,default_branch=4),dict(merge_bases=[])):
            with self.assertRaises(p.Gap):
                p.validate(source() | change)

    def test_integration_and_single_file_controls(self):
        for change in (dict(parents=[BASE]), dict(strategy="rebase"), dict(branch="other"),
                       dict(merge_bases=[BASE, HEAD])):
            with self.subTest(change=change), self.assertRaises(p.Excluded):
                p.validate(source() | change)
        r = source()
        r["trees"][MERGE][SRC] = blob("different")
        with self.assertRaises(p.Excluded):
            p.validate(r)
        for path, data in ((TEST, None), ("other.py", blob("x")), ("requirements.txt", blob("x")),
                           ("tests/conftest.py", blob("x")), (SRC, ("100755", b"x"))):
            r = source()
            for key in (HEAD, MERGE):
                if data is None:
                    del r["trees"][key][path]
                else:
                    r["trees"][key][path] = data
            with self.subTest(path=path), self.assertRaises(p.Excluded):
                p.validate(r)

    def test_duplicate_family_without_outcomes(self):
        a = p.validate(source())
        b = replace(a, repo=p.FRAME[1], revisions=("e"*40,), merge_sha="f"*40,
                    before=a.before.replace(b"\n", b"\r\n"))
        c = replace(a, repo=p.FRAME[2], revisions=("1"*40,), merge_sha="2"*40,
                    before=b"other", merged=T+4*H)
        result = p.deduplicate([b, c, a], [((b.repo, b.pr), (c.repo, c.pr), "backport")])
        self.assertEqual(set(result.values()), {(c.repo, c.pr)})
        self.assertEqual(len(result), 3)
        with self.assertRaises(p.Gap):
            p.deduplicate([a, replace(a, pr=10)], [])
        self.assertEqual(p.deduplicate([], []), {})


if __name__ == "__main__":
    unittest.main()
