"""Post hoc comparisons. Validate hand-built cases and externally saved totals."""
from dataclasses import replace
import csv
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import Task
from streams import Decision
from transitions import OUT, compare, edges, weigh, score, choice, false_pass_flows


def present(t, a):
    return Decision("test",1,t,"",state="valid",raw='"'+"AB"[a^t.flip]+'"',choice=a)


class Presentation(unittest.TestCase):
    def setUp(self):
        self.c=SimpleNamespace(pid="P01",spec={"options":[False,True]},checks=("a","a"),
                              both=True,mask=[1]*3+[0]*5,tests=[(0,1)]*3+[(0,0)]*5,
                              source_hashes={"client0.py":"x","client1.py":"y"})
        self.t=Task("P01","posterior",0,0,0,9,0)

    def test_same_letter_different_file(self):
        x, y=present(self.t,0),present(dict(edges(self.t))["label_only"],1)
        event=compare(self.c,x,y)
        self.assertEqual([event[k] for k in ("letters","physical","changed","mask","outputs","worse",
                                              "new_false_pass_10","right_loss_80")],[0,1,1,1,3,1,9,27])
        self.assertEqual(compare(self.c,y,x)["better"],1)
        self.assertEqual(compare(self.c,y,x)["new_false_pass_10"],1)

    def test_different_letter_same_file(self):
        event=compare(self.c,present(self.t,1),present(dict(edges(self.t))["flip"],1))
        self.assertEqual((event["new_letter_same_file"],event["stable_wrong_with_pass"],event["outputs"]),(1,1,0))

    def test_same_law_and_ties(self):
        for t in (self.t._replace(obs=2),self.t._replace(arm="hidden",rate=-1,first=-1)):
            self.assertEqual(weigh(t),(5,5))
            e=compare(self.c,present(t,0),present(dict(edges(t))["menu"],1))
            self.assertEqual((e["equal_switch"],e["decisive"],e["outputs"]),(1,0,3))
        self.assertEqual(weigh(self.t._replace(rate=1)),(1,9))
        self.assertEqual(weigh(self.t._replace(rate=1,obs=1)),(9,1))

    def test_detectable_switch(self):
        self.c.checks=(0,1)
        self.c.both=False
        self.assertEqual(score(self.c,1,(9,1)),(27,1,0))
        e=compare(self.c,present(self.t,0),present(dict(edges(self.t))["first"],1))
        self.assertEqual((e["mask"],e["worse"],e["new_false_pass_10"]),(0,1,0))

    def test_unscorable_or_evidence_change(self):
        x=present(self.t,0)
        for d in (replace(x,raw='"X"'),replace(x,state="unknown"),replace(x,raw='"B"')):
            with self.assertRaises(ValueError):
                choice(d)
        with self.assertRaises(ValueError):
            compare(self.c,x,present(self.t._replace(rate=1),1))
        self.c.source_hashes["client0.py"]="y"
        with self.assertRaises(ValueError):
            compare(self.c,x,present(dict(edges(self.t))["first"],1))

    def test_shared_request_and_equal_project_weight(self):
        # A second project has twice as many pairs, but the same mass.
        cases=[dict(project=f"P{j:02d}",profile="panel",axis="first",arm="posterior",
                    n=1 if j==1 else 2, mask=int(j<=2), new_false_pass_10=9 if j<=2 else 0,
                    left_false_pass_10=int(j<=2), right_false_pass_10=9 if j<=2 else 0)
               for j in range(1,31)]
        row,=false_pass_flows(cases)
        self.assertEqual((row["gross_exact"],row["net_exact"]),("1/20","1/25"))
        for mutated in [cases[:-1],cases+cases[:1],[dict(cases[0],mask=0)]+cases[1:]]:
            with self.assertRaises(ValueError):
                list(false_pass_flows(mutated))

    def test_observed_frozen_coverage(self):
        def panel(name, **criteria):
            with (OUT/(name+".csv")).open(encoding="utf8") as fp:
                r,=[r for r in csv.DictReader(fp) if r["profile"]=="panel" and r["project"]=="all"
                    and all(r[k]==v for k,v in criteria.items())]
                return r
        r=panel("presentation_transitions",arm="posterior",axis="first")
        self.assertEqual([int(r[k]) for k in ("n","changed","mask","masked_calls","neither_modal",
                                              "stable_wrong_with_pass")],[1368,271,191,977,435,335])
        s=panel("layout_consistency",arm="stated")
        self.assertEqual([int(s[k]) for k in ("decisive","stable_modal","stable_nonmodal","masked_nonmodal")],
                         [324,45,53,42])
        v=panel("check_visibility",arm="stated")
        self.assertEqual((int(v["nonmodal"]),int(v["nonmodal_masked"])),(664,516))


if __name__=="__main__":
    unittest.main()
