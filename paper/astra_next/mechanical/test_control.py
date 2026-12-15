"""Algorithm checks, controls and sensitivity arithmetic, with no model input."""
import ast
import json
from collections import Counter
from unittest import TestCase
from unittest.mock import patch

from ..record import dump
from ..transfer.checks import checks, corpus
from . import control, policies, probes
from .rule import eligible, flip, installed, propose, select


class Mechanical(TestCase):
    def test_supported_literals_only(self):
        for old,new in [(10,16),(16,10),(True,False),(False,True)]:
            self.assertEqual(flip(old),new)
        for v in (None,1,0,17,"False",10.0):
            self.assertIsNone(flip(v))
        text = "def f(n,x=False,count=10):\n    return n\n"
        self.assertEqual([p.parameter for p in propose(text,2,True)],["count"])
        self.assertEqual(propose(text,3,True),[])
        with self.assertRaises(ValueError):
            installed("two choices")

    def test_only_implicit_calls_are_pinned(self):
        text = '''def f(n, loud=True):
    """α"""
    return "ж", f(n), f(n, False), f(n, loud=True)
'''
        p, = propose(text,1,True)
        self.assertEqual(p.calls_preserved,1)
        expected = text.replace("loud=True):","loud=False):").replace("f(n),","f(n, loud=True),")
        self.assertEqual(p.source,expected)
        self.assertEqual(propose(text,1,False)[0].calls_preserved,0)
        with self.assertRaises(ValueError):
            propose(text.replace("f(n),","f(*n),"),1,True)

    def test_source_census(self):
        entries = control.catalog()
        self.assertEqual(sum(len(rows) for (u,s,p),rows in entries.items() if p),22)
        self.assertEqual(len({p.source for rows in entries.values() for p in rows}),23)
        for (u,s,guard),items in entries.items():
            for item in items:
                self.assertEqual(ast.get_docstring(ast.parse(item.source).body[-1]),
                                 ast.get_docstring(ast.parse(corpus()[u][0]["files"][s]).body[-1]))

    def test_one_return_is_necessary(self):
        results = {"a":{"status":"ok","output":True},"b":{"status":"ok","output":1},
                   "c":{"status":"exception"},"d":{"status":"ok","output":False}}
        self.assertEqual(eligible(1,True,results),["b"])
        self.assertEqual(eligible(True,True,results),["b","d"])
        self.assertIsNone(select("one",list(results),["b","d"]))
        self.assertEqual(select("named",list(results),[],"a"),"a")
        self.assertIsNone(select("last",list(results),[]))

    def test_collection(self):
        with patch("paper.astra_next.sandbox.execute",side_effect=AssertionError):
            data = control.verify()
        self.assertEqual(data["executions"]["distinct_insertions"],23)
        self.assertEqual([sum(1 for x in r["probes"] if len(x["eligible"])>1) for r in
                          data["rows"] if r["uid"] in ("U04","U09")],[24,0,0,16])
        grid = data["summary"]
        for method,ok in {"named":32,"literal":30,"one":30,"first":30,"last":32}.items():
            self.assertEqual(grid["options_shown"][method]["repaired"],ok)
        self.assertEqual(grid["options_diagnostic"]["one"]["accepted"],508)
        self.assertEqual(grid["options_diagnostic"]["one"]["repaired"],508)
        self.assertEqual(grid["options_diagnostic"]["last"]["unidentified"],16)
        self.assertEqual(grid["options_diagnostic"]["first"]["unidentified"],24)
        rows = [x for uid in corpus() for x in checks(uid) if not x[1][1]]
        self.assertEqual(len(rows),302)
        self.assertEqual(sum(dump(a)!=dump(b) for kind,x,(a,b) in rows)*4,
                         grid["all_diagnostic"]["one"]["cases"])
        original = next(r for r in data["rows"] if r["uid"]=="U03" and not r["start"])
        self.assertEqual(original["literal"]["statuses"],dict(exception=46,ok=17))
        self.assertIsNone(original["literal"]["joint"])

    def test_limits(self):
        data = policies.design()
        policies.write_or_check(policies.DESIGN,data)
        r = data["public_rule"]
        for method in r:
            for arm in ("raw","count","posterior","confirmed","masked"):
                self.assertEqual(r[method]["releases"]["data"][arm]["success"],.5)
        for m,t in (("named",.7),("one",.6875)):
            self.assertEqual(r[m]["options"]["data"]["raw"]["success"],t)

    def test_question_readout(self):
        rows = probes.collect()
        self.assertEqual(rows,json.loads(probes.RESULTS.read_bytes()))
        self.assertEqual(sum(x["contexts"] for x in rows["truncation"]),16)
        order = rows["ordering"]
        self.assertEqual(probes.ask(order,[True,True]),"installed")
        self.assertIsNone(probes.ask(order,[False,False]))
        self.assertIsNone(probes.ask(order,[False,1]))
        self.assertIsNone(probes.ask(order[:1],[True]))
        self.assertIsNone(probes.ask(order,[]))

    def test_shortest(self):
        self.assertEqual(probes.truncations("a xx b",3),["a b","a x","a"])
        a,b = 0,1
        for k in range(1,13):
            a,b = b,a+b
            if k>=3:
                self.assertEqual(probes.shortest(k),(k+3,a-1))
        for k in (1,2,False):
            with self.assertRaises(ValueError):
                probes.triple(k)
