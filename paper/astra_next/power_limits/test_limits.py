"""Verify teaching cases against the proposed grade calculator and direct sums."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import comb
from unittest import TestCase

from ..registration import decision
from .report import report,point,grade
from .bernoulli import component,boundary,achieved
from .overlap import LAWS,exact_at,rect


class Limits(TestCase):
    def test_attainable_grades(self):
        for rec in grade().values():
            keys = list(decision.keys({"demo":"example"}))
            labels = {k:rec["raw"][5*i:5*i+5]+rec["masked"][i]+"KR"
                      for i,k in enumerate(keys)}
            m = decision.grid("demo","example",labels,
                              {name:Counter() for name in decision.ARMS})
            for kind in ("guarded","strict"):
                observed = [decision.bounds(m["raw"][i],i)[kind][0]-
                            decision.bounds(m["masked"][i],i)[kind][0] for i in [0,1]]
                self.assertEqual(observed,rec["effects"])

    def test_rectangle_lower_bound(self):
        for n in range(3,9):
            # Count just one non-overlapping slice at a time, including all edges.
            area = n//2
            for a,c in [((0,area),(0,n-area)),((1,2),(0,n-2)),((0,n),(0,0)),
                        ((0,0),(0,n)),((n-1,n-1),(1,1))]:
                grid = list(rect(n,a,c,10**12))
                expected = set(product(range(a[0],a[1]+1),range(c[0],c[1]+1)))
                self.assertEqual(len(grid),len(expected))
                self.assertEqual({row[:2] for row in grid},expected)
                for x,z,probs in grid:
                    for law,count in zip(LAWS,probs,strict=True):
                        self.assertLessEqual(F(count,10**12),exact_at(law,n,x,z))
            for law in LAWS:
                self.assertEqual(sum(exact_at(law,n,x,z)
                                     for x in range(n+1) for z in range(n-x+1)),1)


    def test_randomized_size_and_power(self):
        def prob(n,p,j):
            return comb(n,j)*p**j*(1-p)**(n-j)
        for n in [6,8,23,30,47]:
            for q,p in [(F(1,2),F(21,40)),(F(19,40),F(1,2))]:
                k,r,power = component(n,q,p)
                for t,want in [(p,power),(q,F(1,40))]:
                    self.assertEqual(r*prob(n,t,k)+sum(prob(n,t,i) for i in range(k+1,n+1)),
                                     want)
        with self.assertRaises(ValueError):
            boundary(1,F(1,100))

    def test_joint_bracket(self):
        d = report()
        self.assertEqual(d["simple_bracket"],[4124,4200])
        self.assertEqual(d["even_minimum_range"],[4126,4126])
        self.assertEqual(d["sharp"]["preceding_ceiling"],"0.799998799624894407")
        self.assertEqual(d["sharp"]["power_lower"],"0.800006612811")
        self.assertEqual(d["sharp"]["level_upper"],"0.024999573482")
        self.assertLess(F(d["overlap"]["power_upper"]),F(4,5))
        self.assertGreater(F(d["achievable"]["joint_lower"]),F(4,5))
        self.assertLess(point(71),F(4,5))
        self.assertGreater(point(72),F(4,5))

    def test_uniform_level_witness(self):
        # Whole-study probability of the constant favorable vector.
        for n in (2,9,71,72,76,99):
            for q in (F(20,21),F(19,20)):
                self.assertLessEqual(point(n)*q**n,F(1,40))
        with self.assertRaisesRegex(ValueError,"bounds"):
            list(rect(3,(1,2),(0,2),100))

    def test_independent_certificates(self):
        import json
        from ..record import ROOT
        d = report()
        x = json.loads((ROOT/"worst_check"/"certificate.json").read_bytes())
        y = json.loads((ROOT/"floor_check"/"records.json").read_bytes())
        for law in ["contamination","iid_preservation"]:
            for row in y["certificates"][law]:
                n = row["n"]
                p = point(n) if law=="contamination" else component(n)[2]
                self.assertLessEqual(abs(p-F(row["power"])),F(1,10**12))
        lo = x["obstruction"]
        self.assertEqual(d["overlap"]["n"],lo["owners"])
        width = F(d["overlap"]["power_upper"])-F(lo["dual_expression_interval"][1])
        self.assertTrue(0<=width<F(1,10**7))
        h = x["construction"]
        joint = None
        for key,cal in zip(["preservation","repair"],achieved(h["owners"])[:2]):
            k,g,p = cal
            ref = h[key]
            self.assertEqual(k,ref["boundary"])
            for want,field in ((g,"boundary_rejection_probability_interval"),(p,"binomial_power_interval")):
                a,b = map(F,ref[field])
                self.assertLessEqual(a,want)
                self.assertLessEqual(want,b)
            joint = p if joint is None else joint+p-1
        a,b = map(F,h["joint_power_lower_bound_interval"])
        self.assertTrue(a<=joint<=b)

    def test_simple_bound(self):
        from .controls import paired_ceiling,joint480
        self.assertLess(joint480(),F(48581,1000000))
        self.assertGreater(joint480(),F(48580,1000000))
        for n in (2,4,10,480):
            for j in (0,n//2,n):
                q = F(9,19)**j*F(10,19)**(n-j)
                r = F(10,19)**j*F(9,19)**(n-j)
                self.assertTrue((q+r)*paired_ceiling(n)*20>=F(1,2)**n)

    def test_integer_rectangle(self):
        from .sharp import masses, verify, LAWS as sharp_laws
        self.assertEqual(verify()[0],["1/20","0"])
        for row in sharp_laws:
            for n in (1,4,9,14):
                unit = 3*sum(row)
                x,y,z = (3*k for k in row)
                for left,right in ((0,0),(0,n//2),(n//2,n//2),(n,n)):
                    expected = [comb(n,a)*comb(n-a,c)*x**a*z**c*y**(n-a-c)
                                for c in range(n-right+1) for a in range(left,right+1)]
                    self.assertEqual(list(masses(n,row,unit,(left,right),(0,n-right))),expected)

    def test_vertex_mixture(self):
        from .geometry import decompose, VERTICES
        for p in VERTICES:
            self.assertEqual([v for v,k in decompose(p)],[p])
        for p in ((5,0),(70,70),(0,0),(-75,100)):
            for i in (0,1):
                self.assertEqual(sum(k*(v[i]-p[i]) for v,k in decompose(p)),0)
        for p in ((100,100),(-100,-1),(0.3,0)):
            with self.assertRaises(ValueError):
                decompose(p)
