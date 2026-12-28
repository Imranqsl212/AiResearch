"""Synthetic codebook and repeat order checks. No candidate code or traces."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verdicts import reduce_test


R = ("return", "t0", "c0")
E = ("exception", "t0", "c1")
S = ("return", "t1", "c1")


def rows(a, b):
    return [("previous", *a), ("merged", *b), ("merged", *b), ("previous", *a)]


class Repeats(unittest.TestCase):
    def test_tag_and_equivalence_classes_are_separate(self):
        for a, b in product((R, E, S), repeat=2):
            for allowed in ([R[:2]], [E[:2]], [R[:2], S[:2]]):
                out = reduce_test(allowed, rows(a, b))
                x, y = (int(v[:2] not in allowed) for v in (a, b))
                self.assertEqual(out["outcomes"], (x, y))
                self.assertEqual(out["verdict_changed"], x != y)
                self.assertEqual(out["caller_changed"], a[2] != b[2])
                self.assertEqual(out["reasons"], (None, None))

    def test_repeat_diverges_even_with_two_permitted_results(self):
        runs = rows(R, E)
        runs[-1] = ("previous", "return", "t1", "c0")
        out = reduce_test([R[:2], S[:2]], runs)
        self.assertEqual(out["outcomes"], (None, 1))
        self.assertEqual(out["reasons"], ("divergent", None))
        self.assertIsNone(out["verdict_changed"])
        self.assertTrue(out["caller_changed"])

    def test_missing_and_divergent_consumer_evidence(self):
        runs = rows(R, E)
        runs[0] = ("previous", *R[:2], None)
        out = reduce_test([E[:2]], runs)
        self.assertEqual(out["outcomes"], (1, 0))
        self.assertTrue(out["verdict_changed"])
        self.assertIsNone(out["caller_changed"])
        runs[1] = ("merged", *E[:2], "c0")
        out = reduce_test([E[:2]], runs)
        self.assertEqual(out["outcomes"], (1, None))
        self.assertEqual(out["traces"], (None, None))
        self.assertEqual(out["trace_reasons"], ("missing", "divergent"))
        self.assertIsNone(out["caller_changed"])

    def test_unavailable_and_failed_runs_never_become_violations(self):
        for cause in ("resource", "harness", "setup", "unavailable", "interpretation"):
            for pos in range(4):
                runs = rows(E, R)
                runs[pos] = (runs[pos][0], "unknown", cause, None)
                out = reduce_test([R[:2]], runs)
                previous = pos in (0, 3)
                self.assertEqual(out["outcomes"], (None, 0) if previous else (1, None))
                self.assertEqual(out["reasons"], (cause, None) if previous else (None, cause))
                self.assertIsNone(out["caller_changed"])

    def test_observed_class_with_disputed_interpretation(self):
        out = reduce_test([R[:2]], rows(("unknown", "interpretation", "c0"), R))
        self.assertEqual(out["outcomes"], (None, 0))
        self.assertFalse(out["caller_changed"])

    def test_oracle_and_repeat_coverage_required(self):
        valid = rows(R, E)
        for bad in ([], [R[:2], R[:2]], [("return", "")], [("exception", 1)], [("unknown", "setup")]):
            with self.assertRaises(ValueError):
                reduce_test(bad, valid)
        for record in (("merged", *R), ("previous",), ("previous", "return", 0, None),
                       ("previous", "exception", "t0", " "), ("previous", "other", "t0", None),
                       ("previous", "unknown", "other", None), ("previous", "unknown", "setup", "c0")):
            with self.assertRaises(ValueError):
                reduce_test([R[:2]], [record, *valid[1:]])
        for runs in (valid[:3], valid+valid[:1], valid[:2]*2):
            with self.assertRaises(ValueError):
                reduce_test([R[:2]], runs)


if __name__ == "__main__":
    unittest.main()
