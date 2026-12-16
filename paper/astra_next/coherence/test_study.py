"""Regression tests for exact gains, ties, matching and disjoint repairs to patterns."""
from fractions import Fraction as F
import unittest

from . import study as s
from ..record import RUNS, frozen
from ..coherence_audit.verify import check_lookup


class CoherenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = s.lookup()

    def test_opposing_starts(self):
        for order in ("BA", "AB"):
            for start in (0, 1):
                m = {"labels": order, "start": start}
                self.assertEqual([s.recode(m, a) for a in (order[start], order[1-start], "ASK", "LOG", None)],
                                 list("KSAL?"))

    def test_ties(self):
        self.assertEqual(s.vertices("fixed", 4), [(F(2, 5), F(3, 5))])
        self.assertEqual(list(s.winners((F(1, 4), F(1, 4)))), ["A", "KSA", "KS", "KS"])
        self.assertEqual(list(s.winners((F(1, 16), F(0)))), ["S"] * 4)
        self.assertEqual(list(s.winners((F(1, 16), F(1, 16)))), ["KSA", "KS", "KS", "KS"])

    def test_geometry(self):
        self.assertEqual(check_lookup(self.table), 12500)
        for b in s.TENTHS:
            fixed, belief, quality, flex = (self.table[f][str(b)] for f in s.FAMILIES)
            for x in s.PATTERNS:
                self.assertLessEqual(fixed[x], min(belief[x], quality[x]))
                self.assertGreaterEqual(flex[x], max(belief[x], quality[x]))
                self.assertEqual(flex[x], 4 - sum(s.violations(x).values()))
            self.assertEqual(sum(v == 4 for v in flex.values()), 28)
            self.assertEqual(sum(v == 4 for v in belief.values()), 8)
            self.assertEqual(sum(v == 4 for v in quality.values()), 24 if b in (1, 9) else 28)

    def test_changes(self):
        obs = s.analyze([(1, "KSKS"), (4, "SAAK"), (5, "?LAA"), (6, "LASS")], self.table)
        self.assertEqual(obs["fit"]["flexible"]["full"], 1)
        self.assertEqual(obs["higher_ask_without_lower"], 3)
        self.assertEqual(obs["fit"]["flexible"]["distance"], 7)
        self.assertEqual(obs["change_components"]["price_reversal"], 1)
        self.assertEqual(s.analyze([], self.table)["fit"]["flexible"]["full"], 0)

    def test_matching(self):
        _, rows = frozen(RUNS / "clarify_t")
        self.assertEqual(len(s.group(rows)), 200)
        row = next(r for r in rows if r["meta"].get("arm") == "cheap")
        with self.assertRaisesRegex(ValueError, "duplicate"):
            s.group([*rows, row])
        row["prompt"] += " "
        with self.assertRaisesRegex(ValueError, "mismatched"):
            s.group(rows)
