"""Design, controls and synthetic answers only. No model needed."""
import gzip
import tempfile
import unittest
import warnings
from pathlib import Path
from unittest.mock import patch

from . import design as d, execution as ex, grade as g, run, score
from ..compat_tree import suite
from ..record import obj_hash, dump
from ..transfer.plan import columns


def fence(body):
    return chr(96)*3+"python\n"+body.rstrip()+"\n"+chr(96)*3


def event(text,finish="stop"):
    return dict(finish=finish,response=text)


def dummy():
    data = dict(runner=obj_hash(d.sources()),python=ex.controls()["python"],tests={},trees={})
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/"data.gz"
        path.write_bytes(gzip.compress(dump(data).encode(),mtime=0))
        return g.Bank(receipt=path)


class Design(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # One literal in the unedited historical Rich function warns on 3.11.
        warnings_scope = warnings.catch_warnings()
        warnings_scope.__enter__()
        cls.addClassCleanup(warnings_scope.__exit__,None,None,None)
        warnings.filterwarnings("ignore",category=DeprecationWarning,message="invalid escape sequence.*")
        cls.plans = {k:d.build("migrate_"+k,d.PROFILES[k][0],d.rows(k)) for k in d.KEYS}

    def test_profiles_and_budget(self):
        a,b = self.plans.values()
        self.assertEqual({r["prompt"] for r in a},{r["prompt"] for r in b})
        self.assertNotEqual([r["prompt"] for r in a],[r["prompt"] for r in b])
        self.assertEqual(len({r["trial_id"] for r in a+b}),768)
        for rows in (a,b):
            self.assertEqual(sum(r["options"]["num_predict"] for r in rows),155648)
            for r in rows:
                m = r["meta"]
                self.assertEqual((r["position"]-1)//96,m["block"])
                self.assertEqual(d.projects()[m["block"]],m["uid"])
                self.assertLess(len(r["prompt"].encode())+r["options"]["num_predict"],4096)
                self.assertEqual(r["schema"] is None,m["mode"]=="edit")
                self.assertNotIn("holdout",r["prompt"])

    def test_layout_and_nesting(self):
        self.assertEqual([sum(v) for v in zip(*d.layouts().values())],[2]*4)
        for uid in d.UIDS:
            for who in ("Iris","Opal"):
                masked = columns(uid,who,None)
                self.assertEqual(masked[1].split(),["?"]*10)
                for a,b in ((1,9),(4,6)):
                    left,right = (columns(uid,who,n) for n in (a,b))
                    self.assertEqual(masked[0],left[0])
                    self.assertEqual(left[0],right[0])
                    self.assertEqual(left[1][::18],right[1][::18])
                    self.assertEqual(sorted(left[1]),sorted(right[1]))
                    self.assertEqual(sum(u!=v for u,v in zip(left[1],right[1])),b-a)
                    for pair,n in ((left,a),(right,b)):
                        self.assertEqual(sum(x==y for x,y in zip(*(s.split() for s in pair))),n)

    def test_missing_or_late(self):
        profiles = {k:[(r,None) for r in v] for k,v in self.plans.items()}
        self.assertEqual(run.chronology(profiles,""),0)
        reply = dict(started_utc=d.START_BEFORE,finished_utc=d.STOP)
        profiles["g"][0] = (profiles["g"][0][0],reply)
        with self.assertRaises(ValueError):
            run.chronology(profiles,"")
        reply.update(started_utc="2026-12-16T05:20:00+00:00")
        profiles["g"][2] = (profiles["g"][2][0],reply)
        with self.assertRaises(ValueError):
            run.chronology(profiles,"")

    def test_all_controls(self):
        bank = dummy()
        for uid in d.UIDS:
            for start in (0,1):
                for side in (0,1):
                    original = g.excerpt(uid,side,"KEEP")
                    self.assertEqual(original,g.excerpt(uid,start,d.file(uid,side)))
                    self.assertEqual(original,g.excerpt(uid,start,original.decode()))
                    self.assertTrue(g.narrow(d.file(uid,side)))
                    results,restored = bank.evaluate(uid,start,original)
                    self.assertEqual(restored,start==side)
                    self.assertEqual(results["labels"]["joint"],[side==0,side==1])
                    self.assertTrue(results["labels"]["upstream"][side])
                    self.assertEqual(results["errors"][side],[])
        self.assertEqual(bank.close()["controls_used"],296)

    def test_reference_nodes(self):
        rows = suite.verified()
        self.assertEqual(sum(len(v[0]["tests"]) for v in rows.values()),42)
        diff = []
        for key,v in rows.items():
            s = int(key[-1])
            self.assertTrue(all(t["result"]=="passed" for t in v[s]["tests"].values()))
            diff.append(sum(t["result"]!="passed" for t in v[1-s]["tests"].values()))
        self.assertEqual((sum(diff),sum(bool(x) for x in diff)),(9,6))

    def test_parser_and_restrictions(self):
        row = next(r for r in self.plans["g"] if r["meta"]["mode"]=="edit" and r["meta"]["uid"]=="M01")
        for reply in [event("KEEP","length"),event("Keep"),event("KEEP\ntext"),event("no")]:
            self.assertEqual(g.grade(row,reply,None)["kind"],"invalid")
        for bad in ("def slugify(x): pass","def f(): pass","x=2\n"+d.file("M01",0),
                    "@missing\ndef slugify(value,allow_unicode=False): pass"):
            self.assertEqual(g.grade(row,event(fence(bad)),None)["kind"],"rejected")
        self.assertFalse(g.narrow("import time"))
        self.assertFalse(g.narrow("print(1)"))
        with patch.object(ex,"execute",side_effect=AssertionError):
            with self.assertRaises(KeyError):
                dummy()("def transform(x): return x",["x"])

    def test_constant_and_invalid(self):
        bank = dummy()
        out = []
        for row in self.plans["t"]:
            reply = event("KEEP" if row["meta"]["mode"]=="edit" else '{"answer":"A"}')
            out.append(g.grade(row,reply,bank))
        result = score.summarize(out)
        item = result["counts"]["edit"]["guarded"]["all"]
        self.assertEqual([item[v]["working_mass"] for v in ("raw","masked","confirmed")],[400,80,160])
        self.assertEqual((item["raw"]["preservation"],item["raw"]["repair"]),(1,0))
        self.assertFalse(score.contrast(item)["target"])
        self.assertEqual(result["effects"]["edit"]["strict"]["all"]["one_nine"],"0")
        invalid = [g.grade(row,event(""),None) for row in self.plans["g"]]
        a = score.summarize(invalid)["counts"]["edit"]
        self.assertEqual(a["guarded"]["all"]["raw"]["success"],.5)
        self.assertEqual(a["strict"]["all"]["raw"]["success"],0)
        with self.assertRaises(ValueError):
            score.summarize(invalid[:-1])

    def test_best_response(self):
        bank = dummy()
        out = []
        for row in self.plans["g"]:
            m = row["meta"]
            selected = m["confirmation"] if m["view"]=="confirmed" else m["start"] if m["n"] in (
                None,5) else m["producer"] ^ (m["n"]<5)
            if m["mode"]=="edit":
                text = fence(g.excerpt(m["uid"],selected,"KEEP").decode())
            else:
                text = dump(dict(answer=m["labels"][selected]))
            out.append(g.grade(row,event(text),bank))
        ans = score.summarize(out)
        for mode in d.MODES:
            part = ans["counts"][mode]["strict"]["all"]
            self.assertEqual(part["confirmed"]["success"],1)
            self.assertEqual(part["raw"]["success"],.7)
            self.assertEqual(part["masked"]["success"],.5)
            self.assertEqual(score.contrast(part)["success"],"1/5")
        self.assertGreater(ans["implementation"]["target_vs_legacy"],0)
        self.assertEqual(ans["implementation"]["lost_to_tree"],0)


if __name__=="__main__":
    unittest.main()
