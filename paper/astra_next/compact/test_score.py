"""Test endpoints and routing using real plans, artificial text and an inert bank."""
from unittest import TestCase
from unittest.mock import patch

from ..compact_eval import grade as adapter
from ..compact_eval.test_grade import BASE, SWITCH, FakeBank
from . import design as d
from . import score as s


def reply(text="[]", finish="stop"):
    return dict(response=text, finish=finish, input_tokens=101, output_tokens=9, seconds=1.007)


def simulate(m):
    # A perfect implementation table, always keep on a masked or raw question.
    if m["confirmation"] in (m["start"],None):
        return reply()
    return reply('[["rate=3","rate=4"]]' if m["start"]==0 else '[["rate=4","rate=3"]]')


class Scores(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()

    def setUp(self):
        cases = {u:(dict(entry="price",files=[BASE,SWITCH]),{}) for u in s.OWNERS}
        self.enterContext(patch.object(adapter,"corpus",return_value=cases))

    def evaluate(self,p,rule=simulate,complete=True):
        pairs = [(r,rule(r["meta"])) for r in self.plans["compact_"+p]]
        toys = [(r,reply()) for r in self.plans["toy_"+p]]
        return s.profile(p,pairs,toys,FakeBank(),complete)

    def test_all(self):
        for p in "gt":
            a = self.evaluate(p)
            self.assertEqual(a["usage"]["received"],320)
            self.assertEqual(a["toys"]["received"],8)
            z = a["estimates"]
            self.assertEqual(z["primary"],dict(improved=True, repair_delta=40,
                                               preserve_delta=40-d.STRICT_PRESERVED[p]))
            self.assertEqual(z["same_text"],0)
            self.assertEqual(sum(z["losses"]["strict"].values()),0)
            self.assertEqual(len(z["projects"]),10)
            self.assertEqual(len(z["owner_omissions"]),9)
            for owner,data in z["owner_omissions"].items():
                n = 32 if owner=="pallets" else 36
                self.assertEqual(data["strict"]["direct"]["repair"],n)
            for policy in s.POLICIES:
                for v, size in (("raw",1000),("masked",200),("confirmed",40)):
                    r = z["all"][policy][v]
                    self.assertEqual(r["one_lookup"],r["one_perfect"])
                    self.assertEqual(r["optimal_lookup"],r["ideal_choice"])
                    self.assertEqual(r["direct"]["preserve"],size)
                    self.assertEqual(r["direct"]["repair"],size if v=="confirmed" else 0)
            self.assertEqual(z["all"]["strict"]["confirmed"]["optimal_tool"]["repair"],30)

    def test_no_answer_and_rejection(self):
        z = self.evaluate("t",lambda r:reply("[]","length"))["estimates"]
        self.assertFalse(z["primary"]["improved"])
        self.assertEqual(z["losses"]["strict"],dict(receipt=40,insertion=40,behavior=0,assignment=0))
        self.assertEqual(z["losses"]["guarded"],dict(receipt=40,insertion=0,behavior=0,assignment=0))
        self.assertEqual(z["same_text"],40)
        self.assertEqual(z["all"]["strict"]["confirmed"]["direct"]["preserve"],0)
        self.assertEqual(z["all"]["guarded"]["confirmed"]["direct"]["preserve"],40)
        out = self.evaluate("t",lambda r:None,False)
        self.assertIsNone(out["estimates"])
        self.assertEqual(out["grades"],[])
        for rule in s.POLICIES:
            b = out["bounds"][rule]
            self.assertEqual(b["confirmed"]["preserve"]["bounds"],[0,40])
            self.assertEqual(b["masked"]["repair"]["bounds"],[0,200])
            self.assertEqual(b["raw"]["preserve"]["bounds"],[0,1000])

    def test_missing_order(self):
        def rule(m):
            if m["uid"]=="U03" and m["start"]==0 and m["producer"]==0:
                return None
            return simulate(m)
        out = self.evaluate("g",rule,False)
        self.assertEqual(out["usage"]["missing"],8)
        self.assertEqual(out["observed"]["n"],312)
        for policy in s.POLICIES:
            b = out["bounds"][policy]
            self.assertEqual(b["confirmed"]["repair"]["bounds"],[39,40])
            self.assertEqual(b["raw"]["repair"]["bounds"],[0,25])
            self.assertEqual(b["masked"]["repair"]["bounds"],[0,5])

    def test_joint_rule(self):
        for n in (28,32):
            for repair,preserve,expect in ((0,n,False),(1,n,True),(0,40,False),(2,n-1,False)):
                result = s.gate(dict(edit=dict(preserve=n,repair=0,denominator=40),
                                     direct=dict(preserve=preserve,repair=repair,denominator=40)))
                self.assertEqual(result["improved"],expect)
