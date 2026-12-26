"""Exact finite tests for conditional response bounds. No runtime behavior assumed."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import Task
from loader import (Change, SETS, TOTAL, envelope, global_curve, intervals, loss_units,
                    ranking, unrestricted)


def make_calls(equal=False, k=8):
    def pair(dual):
        values = [["value",0],["raises","SpecificError"] if dual else ["value",0]]
        return dict(selected=values,explicit=values)
    return [pair(not equal),pair(True)]+[pair(i<k) for i in range(8)]


class LoaderTests(unittest.TestCase):
    def test_loss_from_request_and_runner_weights(self):
        for k in range(9):
            for observed,rate in product(range(2),(1,9)):
                stated = Task("P01","stated",0,0,observed,rate)
                hidden = Task("P01","hidden",0,0,observed)
                for choice in (0,1):
                    self.assertEqual(loss_units(make_calls(k=k),stated,choice),
                                     k*(10-rate if choice==observed else rate))
                    self.assertEqual(loss_units(make_calls(k=k),hidden,choice),5*k)
                self.assertEqual(loss_units(make_calls(k=k),stated,None),80)

    def test_ambiguous(self):
        t=Task("P05","stated",1,1,2,9)
        self.assertEqual(loss_units(make_calls(True,5),t,1),25)
        with self.assertRaisesRegex(ValueError,"calibration class"):
            loss_units(make_calls(False,5),t,0)

    def test_closed_bounds_and_invalid_terminals(self):
        c=SimpleNamespace(mask=[1]*5+[0]*3, ambiguous=True)
        self.assertEqual(unrestricted(c,"valid"),(0,0))
        self.assertEqual(unrestricted(c,"including_invalid"),(F(-11,16),F(11,16)))
        c.ambiguous=False
        self.assertEqual(unrestricted(c,"valid"),(F(-1,4),F(1,4)))
        self.assertEqual(unrestricted(c,"including_invalid"),(F(-11,16),F(15,16)))

    def test_brute_force_changes(self):
        data=[Change("P01","k","hidden",1,0,35,35,80,2),
              Change("P01","b","stated",2,0,63,7,80,-1),
              Change("P02","a","stated",3,1,4,36,80,-1),
              Change("P05","s","stated",4,1,25,25,80,-2),
              Change("P05","t","hidden",5,0,25,25,80,4)]
        for kind in SETS:
            gains=[]
            for choices in product(range(2 if kind=="valid" else 3),repeat=len(data)):
                total=sum(r.weight*((r.original,r.switched,r.invalid)[a]-r.original)
                          for a,r in zip(choices,data,strict=True))
                gains.append((sum(a!=0 for a in choices),total))
            for sign,func in ((1,max),(-1,min)):
                expect=[func(v for k,v in gains if k<=budget) for budget in range(len(data)+1)]
                self.assertEqual(envelope(data,kind,sign)[0],expect)

    def test_tied_rows_and_uid_order(self):
        a=[Change("P11",f"key{i}","stated",i,0,54,6,80,-1) for i in (2,3,1)]
        self.assertEqual([k[2] for k in ranking(a,"valid",1)],["key1","key2","key3"])
        self.assertEqual(envelope(a,"valid",-1)[0],[0,0,0,0])
        self.assertEqual(envelope(a,"including_invalid",-1)[0],[0,-26,-52,-78])

    def test_strict_crossing_and_infeasibility(self):
        a=[Change("P11",str(i),"stated",i,0,45,5,80,-1) for i in (2,1)]
        lo,hi,c,cert=global_curve({"P11":-40},{"P11":a},"valid")
        self.assertEqual((lo,hi),(-40,40))
        self.assertEqual([r["cap"] for r in c],[1,2,""])
        self.assertEqual([x["cumulative_units"] for x in cert],[0,0,40])
        self.assertEqual(TOTAL,115200)

    def test_one_based_ranks_and_multiplicity(self):
        # Exactly 250 low draws and 250 high draws. Rank 9750 is still middle.
        s=[bytes([1]*30)]*9500+[bytes([0]*30)]*250+[bytes([2]*30)]*250
        self.assertEqual(intervals([-1,2,9]+[0]*27,s),(-30,60))
        self.assertEqual(intervals([0,2,11]+[0]*27,s),(0,60))


if __name__=="__main__":
    unittest.main()
