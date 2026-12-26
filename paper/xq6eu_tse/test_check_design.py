"""Suite accounting with complete, weak and indistinguishable oracles."""
from fractions import Fraction as F
from math import comb
from pathlib import Path
import sys
import unittest

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_design import rates, allocate, summarize


class CheckAllocation(unittest.TestCase):
    def test_all_counts(self):
        for m in range(10):
            for k in range(1, 9):
                for bits in ((1,)*m+(0,)*(9-m), (0,)*(9-m)+(1,)*m):
                    y = allocate(bits, k, F(3, 5))
                    miss = F(comb(9-m, k), comb(9, k))
                    self.assertEqual(y["passed"], F(2, 5)+F(3, 5)*miss)
                    self.assertEqual(y["joint"], F(3, 5)*miss if m else 0)

    def test_miss_last_difference(self):
        x = allocate((1,)+(0,)*8, 8, F(1, 2))
        self.assertEqual(x["passed"], F(5, 9))
        self.assertEqual(x["joint"], F(1, 18))
        self.assertEqual(summarize([x])["conditional_pct"], 10)

    def test_passes_without_error(self):
        x = allocate((0,)*9, 3, F(1, 2))
        self.assertEqual((x["passed"], x["max_joint"]), (1, 0))
        z = allocate((1,)*9, 1, F(1))
        self.assertIsNone(summarize([z])["conditional_pct"])
        self.assertEqual(summarize([x, z])["conditional_pct"], 0)

    def test_no_evaluation_cases(self):
        for n in (0, 9, 10):
            with self.assertRaises(ValueError):
                rates((0,)*9, n)


if __name__ == "__main__":
    unittest.main()
