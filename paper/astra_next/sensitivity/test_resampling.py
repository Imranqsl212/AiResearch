"""Test composition arithmetic on small examples and the complete fake pilot."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from unittest import TestCase

from .resampling import table,score,analyze
from .test_tv import fixture


class Resampling(TestCase):
    def test_ordered(self):
        groups = [("x","z"),("y",),("w",)]
        points = dict(x=(14,8),z=(-11,2),y=(6,-5),w=(8,-7))
        results = table(points,groups)
        for model in ["owner","project"]:
            def evaluate(draw):
                values = []
                for g in draw:
                    owned = [points[v] for v in g]
                    if model=="owner":
                        values.append([F(sum(items),len(owned)) for items in zip(*owned)])
                    else:
                        values.extend(owned)
                return tuple(F(sum(x),len(values)) for x in zip(*values))
            all_draws = Counter(evaluate(g) for g in product(groups,repeat=3))
            self.assertEqual(results[model],score(all_draws,evaluate(groups)))
        self.assertNotEqual(results["owner"]["estimate"],results["project"]["estimate"])

    def test_strict_margin(self):
        d = Counter({(5,-5):1,(5,-4):38,(7,-6):1})
        z = score(d,(5,-4))
        self.assertEqual(z["marginal"],[["5","5"],["-6","-4"]])
        self.assertEqual(z["pass"],38)
        self.assertEqual(z["radius"],"0")
        self.assertEqual(z["inside"],38)

    def test_simultaneous(self):
        d = Counter({(0,0):36,(1,0):1,(-1,0):1,(0,-1):1,(0,1):1})
        z = score(d,(0,0))
        self.assertEqual(z["radius"],"1")
        self.assertEqual(z["inside"],40)

    def test_complete_synthetic(self):
        data = fixture()
        example = analyze(data)
        for estimates in example.values():
            for totals in estimates.values():
                self.assertEqual(totals["total"],387420489)
        data["blocks"] -= 1
        with self.assertRaises(ValueError):
            analyze(data)

    def test_shared_grid(self):
        from ..mix_check.verify import report
        vectors = {"U%02d"%i:(13*i-72,51-7*i,5*i-23,11-3*i) for i in range(1,11)}
        independent = report(vectors)
        for name,j in (("t",0),("g",2)):
            self.assertEqual(table({u:v[j:j+2] for u,v in vectors.items()}),independent[name])
