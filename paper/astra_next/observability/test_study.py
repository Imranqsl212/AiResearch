"""Independent possibility checks and stopping-law tests."""
import itertools as it
from fractions import Fraction as F
import unittest

from ..record import dump
from .census import cases
from .rule import compatible, Relation, miss, schedule, horizons
from .study import study, COSTS, RATES


class Display(unittest.TestCase):
    def test_all_consistent_worlds(self):
        # Explicit enumeration. JSON null is a return. bool and 0 differ.
        values = [None,False,True,0,1,"1",[],[True],{},{"x":"y"}]
        for u,d,v,relation in it.product(values,values,values,Relation):
            worlds = [y for y in values if dump(d) in (dump(u),dump(y))
                      and (relation is Relation.UNKNOWN or
                           (dump(u)==dump(y))==(relation is Relation.SHARED))]
            if not worlds:
                with self.assertRaises(ValueError):
                    compatible(u,d,v,relation)
            else:
                self.assertEqual(any(dump(v)==dump(y) for y in worlds),
                                 compatible(u,d,v,relation))
        with self.assertRaises(ValueError):
            compatible(0,0,1,True)

    def test_guard(self):
        self.assertTrue(compatible(0,0,0))
        self.assertFalse(compatible(0,1,0))
        self.assertFalse(compatible(0,0,0,Relation.DISTINGUISHES))
        self.assertFalse(compatible(0,0,1,Relation.SHARED))

    def test_miss(self):
        for n in range(9):
            for d in range(n+1):
                for k in range(n+1):
                    samples = list(it.combinations(range(n),k))
                    total = sum(all(t>=d for t in row) for row in samples)
                    self.assertEqual(miss(n,d,k), F(total,len(samples)))
        for a in [(1,0,2),(0,-1,0),(1,2,0),(4,False,1),(4,2,1.0)]:
            with self.assertRaises(ValueError):
                miss(*a)

    def test_optimal_stopping(self):
        for n in range(9):
            for d in range(n+1):
                for q in (*RATES,0,1):
                    for params in [dict(probe=0),dict(probe=F(1,10)),dict(probe=1),COSTS]:
                        result = schedule(n,d,q,**params)
                        ways = list(horizons(n,d,q,**params))
                        self.assertEqual(min(ways),min(ways[0],ways[-1]))
                        self.assertEqual(result[1],min(ways))
                        self.assertEqual(result,schedule(n,d,1-q,**params))

    def test_exceptions(self):
        for price in (-1,True,0.5):
            with self.assertRaises(ValueError):
                schedule(4,1,F(1,10),price)
        with self.assertRaises(ValueError):
            schedule(4,1,2,0)
        a = horizons(10,1,F(9,10),F(14,100))
        b = horizons(10,10,F(9,10),F(14,100))
        losses = [(x+y)/2 for x,y in zip(a,b,strict=True)]
        self.assertEqual(min(enumerate(losses), key=lambda p:p[1]),(1,F(42,100)))
        self.assertEqual(losses[-1],F(555,1000))

    def test_reweighting(self):
        a = study(standalone=True)["groups"]["all"]
        self.assertEqual(a["counts"],{"display":(0,64),"ordinary":(295,784),"keywords":(75,84)})
        self.assertEqual(a["unit"]["input"]["ambiguity"],F(295,784))
        self.assertEqual(a["unit"]["task"]["ambiguity"],F(19351,53760))
        self.assertEqual(a["if_shared"]["1/10"],dict(identity=6,replay=53))
        self.assertEqual(a["if_shared"]["3/5"],dict(ask=59))
        self.assertEqual(len(cases()),64)

    def test_interventions(self):
        self.assertEqual(schedule(27,12,F(9,10),**COSTS),("identity",F(23,100)))
        self.assertEqual(schedule(6,6,F(9,10),**COSTS),("replay",F(18,100)))
        self.assertEqual(schedule(6,6,F(6,10),**COSTS),("ask",F(26,100)))
        self.assertEqual(schedule(0,0,F(9,10),0),("guess",F(1,2)))
