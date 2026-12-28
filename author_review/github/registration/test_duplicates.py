"""Synthetic structural entries only. No repository or execution inputs."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from duplicates import Entry, group

T = datetime(2027, 5, 1, tzinfo=timezone.utc)


def sample(n, **changes):
    e = Entry(n, 10, 9, T, f"{n:040x}", (f"{n + 100:040x}",),
              f"x={n}\n".encode(), f"x={n+1}\n".encode())
    return replace(e, **changes)


class Duplicates(unittest.TestCase):
    def test_transitive_across_causes_and_utc_order(self):
        early = (T-timedelta(seconds=1)).astimezone(timezone(timedelta(hours=5)))
        rows = dict(a=sample(1), b=sample(2, revisions=sample(1).revisions),
                    c=sample(3, before=b"x=2\r\n", after=b"x=3\r"),
                    d=sample(4), e=sample(5, merged=early), f=sample(6))
        edges = [("c", "d", "backport"), ("e", "d", "cherry_pick")]
        expected = dict.fromkeys("abcde", "e") | {"f": "f"}
        self.assertEqual(group(rows, edges), expected)
        self.assertEqual(group(dict(reversed(rows.items())), edges[::-1]), expected)

    def test_ties_and_identical_repetitions(self):
        rows = dict(a=sample(2), b=sample(3, repo=1, pr=13, issue=12),
                    c=sample(1), d=sample(1))
        self.assertEqual(group(rows, [("a", "b", "pr"), ("c", "b", "issue")]),
                         dict.fromkeys(rows, "c"))
        self.assertEqual(group({}, []), {})

    def test_only_ordered_pair_with_lf_normalization(self):
        a = sample(1)
        rows = dict(a=a, b=sample(2, before=a.before), c=sample(3, after=a.after),
                    d=sample(4, before=a.after, after=a.before),
                    e=sample(5, before=a.before, after=a.after.rstrip()))
        self.assertEqual(group(rows, []), {k:k for k in rows})
        rows["f"] = sample(6, revisions=(a.merge_sha,))
        self.assertEqual(group(rows, [])["f"], "a")

    def test_conflicting_identity_blocks_whole_group(self):
        a = sample(1)
        for b in (replace(a, issue=8), replace(a, pr=11), replace(a, pr=9, issue=10),
                  replace(a, merged=T+timedelta(seconds=1)), sample(2, merge_sha=a.merge_sha)):
            rows = dict(a=a, b=b, c=sample(3), d=sample(4))
            with self.subTest(b=b):
                self.assertEqual(group(rows, [("b", "c", "issue")]),
                                 dict(a=None, b=None, c=None, d="d"))

    def test_incomplete_or_unsupported_evidence(self):
        for change in (dict(repo=True), dict(pr=0), dict(issue=-1), dict(before=b"\xff"),
                       dict(revisions=()), dict(revisions=("abc",)), dict(merge_sha="bad"),
                       dict(after=sample(1).before), dict(merged=T.replace(tzinfo=None))):
            with self.subTest(change=change), self.assertRaises(ValueError):
                group({"a": sample(1, **change)}, [])
        for edge in (("a", "z", "issue"), ("a", "b", "fork"), ("a", "b", "test"),
                     ("a", "b", "outcome"), ("a", "a", "issue"), ("a", "b")):
            with self.subTest(edge=edge), self.assertRaises(ValueError):
                group({"a": sample(1), "b": sample(2)}, [edge])


if __name__ == "__main__":
    unittest.main()
