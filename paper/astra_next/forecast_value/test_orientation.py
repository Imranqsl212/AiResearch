"""Contrasts on complete and broken synthetic probability reports."""
from fractions import Fraction as F
from itertools import product
import unittest

from .orientation import RATES,count,loss,floor,paired


class Orientation(unittest.TestCase):
    def test_expected_scores(self):
        for p,f in product(range(11),repeat=2):
            cost = F(p*(10-f)**2+(10-p)*f*f,10)
            self.assertEqual(loss(p,f),cost)
            self.assertEqual(loss(p,f),loss(10-p,10-f))

    def test_copy_or_recover(self):
        grid = [(a,n,n,n if a=="A" else 10-n) for a,n in product("AB",RATES)]
        s = count(grid,"count")
        self.assertEqual(s["all"]["exact"],6)
        self.assertEqual(s["all"]["copied"],10)
        self.assertEqual(s["all"]["Brier100"],318)
        self.assertEqual(s["all"]["reinterpreted100"],182)
        self.assertEqual(floor(grid,False),dict(bins=5,risk="1/4"))
        self.assertEqual(floor(grid,True),dict(bins=10,risk="91/500"))
        raw = [(a,n,5,p) for a,n,f,p in grid]
        self.assertEqual(floor(raw,True)["risk"],"1/4")
        self.assertEqual(paired(zip(raw,grid)),
            dict(better=dict(n=4,hundredths=-34),worse=dict(n=4,hundredths=102),
                 tie=dict(n=2,hundredths=0)))

    def test_bad_pairs(self):
        a = ("A",1,5,1)
        for b in [("A",1,None,1),("B",1,5,9),("A",9,5,9),("A",1,5,9)]:
            with self.assertRaises(ValueError):
                paired([(a,b)])
        with self.assertRaisesRegex(ValueError, "mode orientation"):
            count([("B",1,5,1)],"count")
        data = count([("A",4,None,4)],"raw")["all"]
        self.assertEqual(data["n"],1)
        self.assertEqual(data["valid"],0)
        self.assertIsNone(data["copied"])
