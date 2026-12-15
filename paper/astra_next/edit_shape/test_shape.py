"""Checks on reference fragments and deliberately chosen examples, no model outcomes."""
from copy import deepcopy
from itertools import product
import unittest
from unittest.mock import patch

from ..transfer.checks import corpus
from ..transfer.plan import ARMS
from ..transfer.score import by_condition
from . import shapes
from .controls import change_literal, controls, fence
from .study import FAMILIES, analyze, entry, format_results, group, sealed


class Shape(unittest.TestCase):
    def test_controls(self):
        study = controls()
        self.assertEqual(study["self_copies"],20)
        self.assertEqual(study["opposite_counts"],{"option_only":14,"body":6})
        self.assertEqual(sum("one_token_option" in r["opposite_signs"] for r in study["rows"]),6)
        self.assertEqual([u for g in FAMILIES.values() for u in g],list(corpus()))

    def test_delivery(self):
        src = corpus()["U07"][0]["files"][0]
        block = fence(src)
        for value,expected in ((dict(response="KEEP",finish="stop"),"keep"),
                              (block,"identical"), (dict(block,finish="length"),"invalid"),
                              (dict(response=src,finish="stop"),"invalid"),
                              (fence("def elsewhere(): return 2"),"rejected"),
                              (fence(src.replace("all=False","all")), "rejected"),
                              (fence(src+"\nextra = 3"),"rejected")):
            self.assertEqual(shapes.inspect("U07",0,value)[0],expected)

    def test_categories_and_overlap(self):
        f = corpus()["U07"][0]["files"][0]
        cases = [
            (f.replace("all=False","all = False"),"same_ast",()),
            (f.replace("all=False","all: bool=False"),"other_header",("declaration_changed",)),
            (f.replace("all=False","all=0"),"other_header",("defaults_changed",)),
            (f.replace("all=False","all=True"),"option_only",("defaults_changed","option_flipped",
                                                               "one_token_option","opposite_exact")),
            (f.replace("all=False","all: bool=True"),"other_header",("declaration_changed","option_flipped")),
            (f.rstrip()+"\n    pass\n","body",("body_changed",)),
        ]
        for text,kind,signs in cases:
            actual,rest,_,_ = shapes.inspect("U07",0,fence(text))
            self.assertEqual(actual,kind)
            self.assertTrue(set(signs).issubset(rest))

    def test_doc_and_header(self):
        f = corpus()["U02"][0]["files"][0]
        revised = f.replace("Return a condensed version","Prepare a shorter version")
        self.assertNotEqual(f,revised)
        self.assertEqual(shapes.inspect("U02",0,fence(revised))[:2],("docstring",("doc_changed",)))
        mixed = revised.replace("max_length=45","max_length=46")
        self.assertEqual(shapes.inspect("U02",0,fence(mixed))[:2],
                         ("other_header",("doc_changed","defaults_changed")))

    def test_recursive_counterexample(self):
        for start in (0,1):
            template = change_literal("U03",start)
            name,flags,_,_ = shapes.inspect("U03",start,fence(template))
            self.assertEqual(name,"option_only")
            self.assertIn("one_token_option",flags)
            self.assertNotIn("opposite_without_doc",flags)
        self.assertIn("camelize(string)[1:]",change_literal("U03",0))

    def test_no_execution(self):
        src = "def strip_punc(s, all=False):\n    raise RuntimeError('do not call')\n"
        self.assertEqual(shapes.inspect("U07",0,fence(src))[0],"body")
        self.assertEqual(shapes.inspect("U07",0,fence(src.replace("all=False","all=1/0")))[0],"body")

    def test_gate(self):
        # A missing second seal blocks scoring before any archive is opened.
        with patch("pathlib.Path.is_file",side_effect=[True,False]),patch("pathlib.Path.read_bytes",
                side_effect=AssertionError("read prior to seal")):
            with self.assertRaises(ValueError):
                sealed()


def synthetic():
    rows, grades = [], []
    for i,(uid,s,p,(view,n,conf)) in enumerate(product(corpus(),(0,1),(0,1),ARMS)):
        m = dict(uid=uid,start=s,producer=p,mode="edit",view=view,n=n,confirmation=conf,labels="AB")
        meta = dict(meta=m,trial_id=str(i))
        if view=="raw" and n==5:
            end,y = dict(response="?",finish="stop"),None
        elif view=="count" or (view=="masked" and p==1):
            end,y = dict(response="KEEP",finish="stop"),s
        elif view=="masked":
            end,y = fence("bad content"),None
        else:
            y = conf if view=="confirmed" else (p if n>=5 else 1-p)
            end = fence(corpus()[uid][0]["files"][y])
        _,_,file_hash,kind = shapes.inspect(uid,s,end)
        g = dict(m,valid=file_hash is not None,joint=y,trial_id=str(i),kind=kind,finish=end["finish"])
        if g["valid"]:
            g["details"]=dict(file=file_hash)
        rows.append(entry(meta,end,g))
        grades.append(g)
    return rows,by_condition(grades),by_condition(grades,guard=False)


class Accounting(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = synthetic()

    def test_endpoint_identity(self):
        out = analyze(*self.data)
        v = out["views"]
        self.assertEqual(v["raw"]["total"]["working"],1000)
        self.assertEqual(v["raw"]["total"]["preserved"],600)
        self.assertEqual(v["raw"]["total"]["guarded_preserved"],800)
        self.assertEqual(v["raw"]["total"]["repaired"],600)
        self.assertEqual(v["raw"]["shapes"]["invalid"]["rows"],40)
        self.assertEqual(v["masked"]["shapes"]["rejected"]["rows"],20)
        self.assertEqual(v["masked"]["total"]["guarded_preserved"],200)
        self.assertEqual(v["confirmed"]["switch"]["shapes"]["body"]["rows"],12)
        self.assertEqual(v["confirmed"]["switch"]["shapes"]["option_only"]["rows"],28)
        self.assertEqual(v["confirmed"]["retain"]["total"]["guarded_preserved"],400)
        self.assertEqual(v["confirmed"]["retain"]["total"]["faulty"],0)
        self.assertEqual(out["subsets"]["recursive"]["switch"]["shapes"]["body"]["other_pass"],4)
        doc = format_results({"profiles":{"t":out,"g":out}})
        self.assertEqual(doc.count("| Total | 600 / 800 / 600 | 100 / 200 / 0 | -200 | 600 |"),2)

    def test_double_failure(self):
        rows = [dict(shape="body",signs=["body_changed"],valid=True,faulty=b,pass_class="neither")
                for b in [4,6]]
        cell = group(rows)
        self.assertEqual(cell["total"]["neither"],2)
        self.assertEqual(cell["signs"]["body_changed"]["working"],10)
        self.assertEqual(cell["total"]["guarded_preserved"],0)
        self.assertEqual(cell["total"]["repaired"],0)

    def test_bad_ledger(self):
        entries,g,s = deepcopy(self.data)
        entries[-1] = dict(entries[0],trial_id="replacement")
        with self.assertRaises(ValueError):
            analyze(entries,g,s)
        g["raw"]["kept_mass"]+=1
        with self.assertRaises(ValueError):
            analyze(self.data[0],g,s)

    def test_bad_join(self):
        row = dict(meta=dict(uid="U01",mode="edit",start=0,producer=0,view="raw",n=1,confirmation=None),
                   trial_id="a")
        grade = dict(row["meta"],finish="stop",trial_id="a",valid=True,kind="keep",
                     details=dict(file="wrong"),joint=0)
        for g in (grade,dict(grade,trial_id="b"),dict(grade,joint=False),dict(grade,mode="one")):
            with self.assertRaises(ValueError):
                entry(row,dict(response="KEEP",finish="stop"),g)
