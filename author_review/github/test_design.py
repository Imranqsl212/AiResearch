"""Synthetic cases only. No reader for observational data."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import rank_key, selection, task_bounds


class ProposedDesign(unittest.TestCase):
    def test_rank_reproducible_without_labels(self):
        rows = [(1, 12, "1"*40), (2, 5, "2"*40), (1, 7, "3"*40)]
        ranks = selection(rows)
        self.assertEqual(ranks, selection(reversed(rows)))
        self.assertEqual([(r, n) for r, n, *_ in ranks], [(1, 1), (1, 2), (2, 1)])
        self.assertLess(ranks[0][-1], ranks[1][-1])
        self.assertEqual(selection([]), [])

    def test_halt_on_ambiguous_rows(self):
        first = (1, 12, "1"*40)
        for other in [(1, 12, "2"*40), (2, 3, "1"*40), (2, 0, "2"*40),
                      (2, True, "2"*40), (1, 13, "A"*40), (1, 23, "a"*8)]:
            with self.assertRaises(ValueError):
                selection([first, other])
        with self.assertRaises(ValueError):
            selection([(n, 1, f"{n:040x}") for n in range(1, 32)])

    def test_exact_preimage(self):
        self.assertEqual(rank_key(1, 2, "a"*40), "7f526c37402bd8d563e4f681d1d35d1b72d5cac4b6d0a5d267ba1da10a9ba14b")

    def test_shared_file_missing(self):
        self.assertEqual(task_bounds(None, None, ["previous"]*4), (0, 0))
        self.assertEqual(task_bounds(None, None, [None]*4), (-1, 1))
        self.assertEqual(task_bounds(1, 0, ["merged"]*3+["invalid"]),
                         (Fraction(3, 4), Fraction(3, 4)))
        for args in [(2, 0, [None]*4), (True, 1, [None]*4), (0, 0, ["A"]*4),
                     (0, 1, [None]*3)]:
            with self.assertRaises(ValueError):
                task_bounds(*args)

    def test_all_status_patterns_against_enumeration(self):
        for p, m in product((0, 1, None), repeat=2):
            for answers in product(("previous", "merged", "invalid", None), repeat=4):
                possible = []
                for old, new in product((0, 1), repeat=2):
                    if p not in (None, old) or m not in (None, new):
                        continue
                    values = {"previous": [old], "merged": [new], "invalid": [1],
                              None: [old, new, 1]}
                    possible.extend(Fraction(4*old - sum(row), 4) for row in
                                    product(*(values[a] for a in answers)))
                self.assertEqual(task_bounds(p, m, answers), (min(possible), max(possible)))


if __name__ == "__main__":
    unittest.main()
