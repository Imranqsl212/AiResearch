"""Numerical edge cases for the retrospective decision sensitivity."""
from fractions import Fraction as F
from itertools import product
from unittest import TestCase, main

from ..analysis.stakes import KEEP, SWITCH, ASK, channel, compare, loss, solve, varied_groups


class Decisions(TestCase):
    def test_opposing_priors(self):
        # The first signal supports KEEP, but prior odds and losses can overturn it.
        keep, other = channel("1/5", "3/5")
        self.assertEqual(solve(keep, loss()), (F(3, 25), F(3, 11), (SWITCH,)))
        self.assertEqual(solve(keep, loss(miss=3))[2], (SWITCH,))
        self.assertEqual(solve(keep, loss(harm=3))[2], (KEEP,))
        self.assertEqual(solve(other, loss())[2], (SWITCH,))
        mirrored = channel("4/5", "3/5")[1]
        self.assertEqual(solve(mirrored, loss())[1:], (F(8, 11), (KEEP,)))
        self.assertEqual(solve(mirrored, loss(miss=3))[2], (SWITCH,))

    def test_ties(self):
        menu = loss()
        for p, pos in (("1/10", 0), ("9/10", 1)):
            self.assertEqual(solve(channel(p)[pos], menu)[2], (KEEP, SWITCH))
        self.assertEqual(solve(channel("1/2")[0], loss(fee="1/10"))[2], (KEEP, ASK))
        self.assertEqual(solve(channel("1/2", "1/2")[1], loss(fee="1/2"))[2],
                         (KEEP, SWITCH, ASK))
        self.assertEqual(solve(channel(1, 1)[1], menu), (0, None, ()))
        self.assertEqual(solve(channel(0, 1)[0], menu), (0, None, ()))
        self.assertEqual(solve(channel(0, 0)[1], menu), (0, None, ()))
        self.assertEqual(solve(channel(1, 0)[0], menu), (0, None, ()))

    def test_symmetry(self):
        for num, reliability in product(range(11), repeat=2):
            p, h = F(num, 10), F(reliability, 10)
            self.assertEqual(channel(p, h), channel(p, 1-h)[::-1])
            self.assertEqual(channel(p, h)[0], channel(1-p, h)[1][::-1])
            for x, y, fee in ((1, 1, None), (2, 1, "1/4"), (0, 3, 0), (4, 0, 2)):
                left = compare(p, h, loss(x, y, fee), 3, 4)
                right = compare(1-p, h, loss(y, x, fee), 3, 4)
                for field in ("no_signal", "full", "reply", "difference", "efficiency"):
                    self.assertEqual(left[field], right[field])
                self.assertIn(left["efficiency"], (None, F(1, 4)))
                if x == y == 1 and fee is None:
                    self.assertEqual(left["full"], min(p, 1-p, h, 1-h))

    def test_uninformative_or_free_question(self):
        for prior in ("1/10", "1/2", "9/10"):
            self.assertIsNone(compare(prior, "1/2", loss(), 1, 10)["efficiency"])
            self.assertEqual(compare(prior, "9/10", loss(fee=0), 10, 10)["reply"], 0)

    def test_heterogeneity(self):
        for v in product(range(3), repeat=4):
            for limit in (1, 2, 3):
                cases = [F(sum(x*w for x, w in zip(v, z)), 2*sum(z))
                         for z in product(range(1, limit+1), repeat=4)]
                self.assertEqual(varied_groups(v, limit), (min(cases), max(cases)))

    def test_invalid(self):
        for p in (True, 0.2, -1, 2):
            with self.assertRaises(ValueError):
                channel(p)
        with self.assertRaises(ValueError):
            loss(fee=-1)


if __name__ == "__main__":
    main()
