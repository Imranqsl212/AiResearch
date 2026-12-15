from fractions import Fraction as F
from itertools import combinations, product
import unittest

from .price import unit, envelope


class Prices(unittest.TestCase):
    def test_joint_roots(self):
        for path in product((-7,-2,0,2,8),repeat=5):
            roots = range(len(path))
            rates = {1:dict(enumerate(path)),9:dict(enumerate(path[::-1]))}
            for j,a in enumerate(envelope(rates)):
                expected = min(min(sum(g[p] for p in retained) for g in rates.values())
                               for retained in combinations(roots,len(path)-j))
                self.assertEqual(F(a["fee_below"]),F(expected,4*(len(path)-j)))

    def test_possible_totals(self):
        for c,w,i in product(range(9),repeat=3):
            n=8
            if c+w+i>n:
                with self.assertRaises(ValueError):
                    unit(c,w,i,n)
                continue
            a=unit(c,w,i,n)
            self.assertEqual(a["saving"],2*c-6*w-7*i)
            self.assertEqual(a["value"],4*(c-w))
            if a["saving"]>0:
                self.assertGreater(a["value"],0)
            if a["break_even_ask"] is not None:
                self.assertEqual(unit(c,w,i,n,F(a["break_even_ask"]))["saving"],0)

    def test_criteria(self):
        self.assertGreater(unit(1,0,0,116)["saving"],0)
        self.assertEqual(unit(3,1,0,4)["saving"],0)
        self.assertEqual(unit(4,1,0,5)["saving"],2)
        self.assertEqual(unit(4,0,1,5)["saving"],1)
        self.assertIsNone(unit(0,0,0,116)["break_even_ask"])
