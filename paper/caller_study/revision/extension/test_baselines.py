"""Small, data-free tests for the package and control sensitivity analysis."""
from collections import Counter
from itertools import product
import unittest

from . import baselines as b


class PackageTests(unittest.TestCase):
    def test_bootstrap_credits_repeated_package_effects(self):
        x = [2, 2, -6, 0]
        brute = Counter(sum(s) for s in product(x, repeat=len(x)))
        self.assertEqual(b.exact_bootstrap(x), brute)
        self.assertEqual(b.exact_bootstrap([0] * 7), {0: 823543})

    def test_percentiles_include_the_boundary(self):
        dist = Counter({-2: 1, 1: 38, 4: 1})
        self.assertEqual(b.percentile(dist, 25), -2)
        self.assertEqual(b.percentile(dist, 975), 1)
        self.assertEqual(b.percentile(dist, 976), 4)

    def test_checked_grid(self):
        self.assertEqual(b.count(0.3660714286, 1120), 410)
        for invalid in (-0.1, 1.1, 0.311):
            with self.assertRaises(ValueError):
                b.count(invalid, 160)

    def test_observed_coverage_and_denominator(self):
        packages = {p: dict.fromkeys(b.ALL, 0) for p in b.PACKAGES}
        panel = dict(n=28, usable=28, missing=0, successes=25, packages=packages,
                     penalized=dict.fromkeys(b.ALL, 0), valid_only=dict.fromkeys(b.ALL, 0),
                     success_only=dict.fromkeys(b.ALL, 0))
        panel["success_only"]["model"] = 0.018
        self.assertEqual(b.panel_counts(panel)[2]["model"], 18)
        with self.assertRaises(ValueError):
            b.panel_counts({**panel, "usable": 27})
        packages["falcon"]["model"] = 1
        with self.assertRaises(ValueError):
            b.panel_counts(panel)

    def test_transitions_are_paired(self):
        matrix = [[0]*5 for _ in range(5)]
        matrix[1][3], matrix[2][4], matrix[4][3], matrix[3][3] = 30, 4, 1, 205
        strict = b.transitions(matrix, 4)
        self.assertEqual((strict["gained"], strict["lost"], strict["net"]), (4, 1, 3))
        relaxed = b.transitions(matrix, 3)
        self.assertEqual((relaxed["numbers"], relaxed["posterior"]), (206, 240))
        matrix[1][3] = 29
        with self.assertRaises(ValueError):
            b.transitions(matrix, 4)


if __name__ == "__main__":
    unittest.main()
