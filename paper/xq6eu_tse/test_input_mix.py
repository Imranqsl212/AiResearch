"""Exact fixtures for transport bounds and the 66 recorded attaining distributions."""
import csv
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import input_mix as im


class BoundsTests(unittest.TestCase):
    def test_compositions(self):
        x = list(im.space(8))
        self.assertEqual(len(set(x)),6435)
        self.assertTrue(all(min(w)>=0 and sum(w)==8 and sum(abs(k-1) for k in w)==2*d
                            for d,w in x))

    def test_zero_on_breakpoint_or_interpolated(self):
        for pts,want in [([0,0],0),([-3,-1,0,0],2),([3,3,-2],F(8,5)),
                         ([-1,2],F(1,3)),([-2,-2],None)]:
            self.assertEqual(im.zero(pts),want)

    def test_constant_effect(self):
        rows = ((F(-1,4),)*4,(F(1,2),)*4)
        for sign,scope in product(im.SIGNS,im.SCOPES):
            curve,steps = im.envelope(rows,scope,sign)
            self.assertEqual(set(curve),{F(1,8)})
            self.assertIsNone(im.zero(curve))
            weights,_,tv = im.witness(rows,steps,len(steps))
            self.assertEqual(max(tv),0)
            self.assertEqual({k for w in weights for k in w},{F(1,4)})

    def test_pooled_can_concentrate(self):
        rows = ((F(-1),F()),(F(),F(1,4)))
        each,steps = im.envelope(rows,"each",1)
        both,pooled = im.envelope(rows,"mean",1)
        self.assertEqual(each,(F(-3,16),F(1,8)))
        self.assertEqual(both,(F(-3,16),F(1,16),F(1,8)))
        for scope,curve,moves,budget in [("each",each,steps,F(3,10)),("mean",both,pooled,F(3,16))]:
            _,scores,tv = im.witness(rows,moves,im.zero(curve))
            self.assertEqual(sum(scores),0)
            self.assertEqual((max if scope=="each" else im.mean)(tv),budget)
            self.assertEqual(im.dual(rows,scope,1,budget),0)
            self.assertLess(im.dual(rows,scope,1,budget-F(1,1000)),0)

    def test_three_levels(self):
        rows = ((F(-1),F(1,2),F(-1,3)),(F(1,3),F(1,6),F()))
        for scope,sign in product(im.SCOPES,im.SIGNS):
            curve,steps = im.envelope(rows,scope,sign)
            self.assertEqual(curve[-1],im.mean((min if sign<0 else max)(r) for r in rows))
            for i,x in enumerate(curve):
                self.assertEqual(x,im.mean(im.witness(rows,steps,i)[1]))
            with self.assertRaises(ValueError):
                im.dual(rows,scope,sign,F(1,3))

    def test_one_omission(self):
        rows = ((F(-2,5),F(),F()),(F(1,4),F(1,4),F()))
        outcomes = [im.mean([im.mean(r[:k]+r[k+1:]) for r,k in zip(rows,idx)])
                    for idx in product(range(3),repeat=2)]
        self.assertEqual((im.omit(rows,-1),im.omit(rows,1)),(min(outcomes),max(outcomes)))

    def test_invalid_or_missing_observation(self):
        from types import SimpleNamespace
        client = SimpleNamespace(pid="P05",ambiguous=True)
        task = im.Task("P05","stated",0,0,2,1,-1)
        for entry in [None,SimpleNamespace(task=task,state="invalid",choice=None)]:
            with self.assertRaisesRegex(ValueError,"complete valid"):
                im.per_input(client,{("main","olmo"):{task:entry}},[None]*8,"stated")

    def test_one_explicit_mismatch(self):
        from types import SimpleNamespace
        src = SimpleNamespace(obj=lambda _:{"calls":[None,None]+
                              [dict(index=i,selected=[0,1],explicit=[0,True]) for i in range(2,10)]})
        with self.assertRaisesRegex(ValueError,"reference mismatch"):
            im.inputs(src,SimpleNamespace(pid="P05"))


def read(stem):
    with (im.HERE/"results"/("mix_"+stem+".csv")).open(newline="",encoding="utf8") as f:
        return list(csv.DictReader(f))


class CertificateTests(unittest.TestCase):
    def test_all_saved_weights(self):
        cases = {(r["project"],r["execution_index"]):r for r in read("calls")}
        endpoints = {(r["arm"],r["scope"],r["budget"]):r for r in read("bounds")}
        zeroes = {(r["arm"],r["scope"]):r["zero_tv"] for r in read("zero") if r["zero_tv"]}
        self.assertEqual((len(cases),len(endpoints),len(zeroes)),(240,32,2))
        groups = defaultdict(dict)
        for row in read("witnesses"):
            arm,scope,label,kind,bound,p = [row[k] for k in ("arm","scope","endpoint","kind","bound","project")]
            k = arm,scope,label,kind,bound
            self.assertNotIn(p,groups[k])
            w = [F(row["w"+str(i)]) for i in range(2,10)]
            self.assertEqual(sum(w),1)
            self.assertGreaterEqual(min(w),0)
            tv = sum(v-F(1,8) for v in w if v>F(1,8))
            effect = sum(v*(F(cases[p,str(i)]["hidden"])-F(cases[p,str(i)][arm]))
                         for i,v in enumerate(w,2))
            self.assertEqual((tv,effect),(F(row["tv"]),F(row["effect"])))
            groups[k][p] = (tv,effect)
        self.assertEqual(len(groups),66)
        for (arm,scope,label,kind,bound),data in groups.items():
            self.assertEqual(set(data),set(im.PIDS))
            dist,contributions = zip(*data.values())
            self.assertLessEqual(max(dist) if scope=="each" else sum(dist)/30,F(bound))
            if kind=="zero":
                self.assertEqual(zeroes[arm,scope],bound)
                self.assertEqual(sum(contributions),0)
            else:
                key = "min_exact" if label=="low" else "max_exact"
                self.assertEqual(sum(contributions)/30,F(endpoints[arm,scope,bound][key]))


if __name__ == "__main__":
    unittest.main()
