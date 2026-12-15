"""Exact finite checks on constructed response partitions. No reviewer needs a model."""
from itertools import product
import unittest

from .study import available, ceiling, pairs, variant


def partitions(n):
    """Enumerate every partition of n rows via first-appearance bin order."""
    if not n:
        yield ()
    else:
        for earlier in partitions(n-1):
            for number in range(max(earlier, default=-1) + 2):
                yield earlier + (number,)


def brute(rows):
    """Enumerate every deterministic action table, even actions on a tie."""
    keys = sorted({r[:2] for r in rows})
    for state in product((0, 1), repeat=len(keys)):
        rule = dict(zip(keys, state, strict=True))
        yield (sum(10-b for c, r, b in rows if not rule[c, r]),
               sum(b for c, r, b in rows if rule[c, r]))


class TestCeiling(unittest.TestCase):
    def test_partitions(self):
        n = 0
        for pattern in partitions(5):
            rows = [(0, str(a), b) for a, b in zip(pattern, (1, 4, 5, 6, 9), strict=True)]
            self.assertEqual(ceiling(rows), max(sum(scores) for scores in brute(rows)))
            n += 1
        self.assertEqual(n, 52)

    def test_preservation_frontier(self):
        for n in range(1, 6):
            for collisions in range(n+1):
                rows = [(i, "same" if i < collisions else str(b), b)
                        for i in range(n) for b in (0, 10)]
                attainable = list(brute(rows))
                self.assertEqual(ceiling(rows), 10*(2*n - collisions))
                for count in range(n+1):
                    best = max(r for p, r in attainable if p >= 10*count)
                    self.assertEqual(10*pairs(n, collisions, count), best)

    def test_context_only_and_exact_text(self):
        self.assertEqual(ceiling([(0, "X", 0), (0, "X", 10)]), 10)
        self.assertEqual(ceiling([(0, "X", 0), (1, "X", 10)]), 20)
        self.assertEqual(ceiling([(0, "X", 0), (0, "X ", 10)]), 20)
        self.assertEqual(ceiling([(0, "different", 1), (0, "different", 9)]), 10)
        with self.assertRaises(ValueError):
            ceiling([(0, "bad", 11)])
        with self.assertRaises(ValueError):
            pairs(40, 41, 20)

    def test_no_second_change(self):
        neutral = "same\nClient confirmation: ?\nreply"
        a, b = (neutral.replace("?", x) for x in "AB")
        self.assertTrue(variant([b, a], neutral))
        self.assertFalse(variant([a, a], neutral))
        self.assertFalse(variant([a, b + " "], neutral))
        self.assertFalse(variant([a, b], neutral + neutral))

    def test_rejected_switch(self):
        candidate = dict(display={"1": {"choices": {"one": None, "named": "flag"}}},
                         alternatives={"flag": {"joint": 1}})
        controls = {("U", 0): candidate}
        self.assertFalse(available(controls, ("U", 0, 1), "unique"))
        self.assertTrue(available(controls, ("U", 0, 1), "named"))
        candidate["alternatives"]["flag"]["joint"] = None
        with self.assertRaises(ValueError):
            available(controls, ("U", 0, 1), "named")


if __name__ == "__main__":
    unittest.main()
