"""Verify binary selective screening with all complete and incomplete response vectors."""
from collections import Counter
from fractions import Fraction
from itertools import product
from unittest import TestCase, main

from ..analysis import agreement
from ..analysis.archive import INVALID
from .test_match import answer, block


class Screening(TestCase):
    def test_accepted_orientations(self):
        for family, order in agreement.ARMS.items():
            indices = list(product((0, 1), order))
            for start, displayed in product((0, 1), repeat=2):
                totals = Counter()
                for response in product((0, 1, INVALID), repeat=4):
                    data = block(start, displayed, {k: answer(k, r) for k, r in zip(indices, response)})
                    rows = list(agreement.classify("toy", data, family))
                    self.assertEqual(len(rows), 5)
                    for row in rows:
                        n, h = row["replies"], row["optimal"]
                        ideal = ("unusable" if row["invalid"] else "right" if h == n else
                                 "reversed" if h == 0 else "conflict")
                        self.assertEqual(row["status"], ideal)
                        if row["rule"] == "joint":
                            totals[row["status"]] += 1
                    for kind in agreement.TRIALS:
                        subset = [r for r in rows if r["rule"] == kind]
                        counts = agreement.measure(subset)
                        self.assertEqual(counts["decisions"], 4)
                        kept = counts["accepted"]
                        cost = counts["strict_cost_interval"]
                        for i in range(11):
                            c = Fraction(i, 10)
                            expected_loss = sum((10*r["replies"] - r["agreement_tenths"]
                                if r["status"] in ("right", "reversed") else i*r["replies"])
                                for r in subset)
                            strictly_better = (Fraction(expected_loss, 40) <
                                               min(c, Fraction(counts["loss_if_all"])))
                            self.assertEqual(strictly_better,
                                bool(cost and Fraction(cost[0]) < c < Fraction(cost[1])))
                        if kept == 0 or kept == 4:
                            self.assertIsNone(cost)
                        if not kept:
                            self.assertIsNone(counts["precision"])
                self.assertEqual(dict(totals), dict(right=1, reversed=1, conflict=14, unusable=65))

    def test_implements_the_stated_filter(self):
        for a, b in product((0, 1), repeat=2):
            self.assertEqual(agreement.decide("labels", (a, b)) == "accept", a == b)
            self.assertEqual(agreement.decide("opposite", (a, b)) == "accept", a != b)
            for c, d in product((0, 1), repeat=2):
                self.assertEqual(agreement.decide("joint", (a, b, c, d)) == "accept",
                                 a == c and b == d and a != b and c != d)
        self.assertEqual(agreement.decide("labels", (INVALID, INVALID)), "unusable")


if __name__ == "__main__":
    main()
