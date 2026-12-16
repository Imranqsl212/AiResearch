"""Verify all small matching bounds and cross-check the paired scores against independent slices."""
from copy import deepcopy
from itertools import product, permutations
import json
from unittest import TestCase

from ..record import ROOT
from .study import PATH, bounds, pair, summary


def record(o,e,same,offered,start=0):
    """Artificial context with producer 0."""
    return dict(one=o,edit=e,same=same,switch=offered,tool=o if offered else ("II" if start else "FF"))


class Matched(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(PATH.read_bytes())

    def test_all_permutations(self):
        # For fixed counts, enumerate all possible overlaps on each of four contexts.
        for i,j in product(range(5),repeat=2):
            labels = [1]*j+[0]*(4-j)
            actual = []
            for z in set(permutations(labels)):
                y = [(int(k<i),item) for k,item in enumerate(z)]
                rules = (lambda r:r[0],lambda r:r[1],lambda r:None)
                lo,here,hi = bounds(y,*rules)
                actual.append(here)
            self.assertEqual(set(actual),set(range(lo,hi+1)))

    def test_actions(self):
        for n,s,w,a,b,c,d in product((0,1,4),(0,1),(False,True),"FI","FI","FI-","FI-"):
            for tie in (False,True) if c==d else (False,):
                sample = record(a+b,c+d,tie,w,s)
                sample["task"]="A"
                z = summary([sample],n)
                self.assertEqual(z["score"]["tool"]["success"]-z["ceiling"],
                                 (10-2*n)*(z["silent_tool"]-z["other_distinct"]-z["reversed_tool"]))
                def wins(x,y):
                    return dict(F=n,I=10-n).get(x,0)+dict(I=n,F=10-n).get(y,0)
                self.assertEqual(z["score"]["edit"]["success"],wins(c,d))
                self.assertEqual(z["ceiling"],max(wins(x,y) for x,y in product("FI",repeat=2)
                                                  if x==y or not tie))

    def test_reject_equal_text_changed_grade(self):
        base = dict(grade=0,response="same",labels="AB",trial="a")
        v = {(k,t):dict(base) for k,t in product(("one","edit"),range(2))}
        self.assertEqual(pair(("U",1,0),v,False)["tool"],"II")
        bad = deepcopy(v)
        bad["edit",1]["grade"] = 1
        with self.assertRaisesRegex(ValueError,"equal text"):
            pair(("U",1,0),bad,True)
        v["one",0]["labels"] = "BA"
        with self.assertRaisesRegex(ValueError,"context changed"):
            pair(("U",1,0),v,True)
        with self.assertRaises(ValueError):
            pair(("U",1,0),{},True)

    def test_other_ledgers(self):
        py = json.loads((ROOT/"mailbox_control/results.json").read_bytes())
        js = json.loads((ROOT/"js_handoff/results.json").read_bytes())["profiles"]
        for k in "tg":
            for view in ("raw","posterior"):
                box = self.rows["js_"+k][view+"_1"]
                ref = js[k][view]["all"]
                self.assertEqual(box["ceiling"],ref["bound"]["text_cap"])
                for m in ("one","tool","edit"):
                    self.assertEqual(box["score"][m]["success"],sum(ref[m]))
            for view in ("raw","count","posterior","confirmed"):
                data = py[k]["views"][view]
                if view=="confirmed":
                    trials = [self.rows["py_"+k]["confirmed_0"]]
                else:
                    trials = [self.rows["py_"+k][view+"_"+i] for i in "14"]
                for mode,name in (("one","ideal"),("tool","unique")):
                    tally = data["policies"]["one"][name]
                    # All 40 ties at five matches are worth exactly half under these binary policies.
                    self.assertEqual(sum(t["score"][mode]["success"] for t in trials)
                                     +200*int(view!="confirmed"),tally["kept"]+tally["repaired"])
                if view=="confirmed":
                    self.assertEqual(trials[0]["ceiling"],data["replies"]["edit"]["ceiling"])

    def test_examples_and_unavoidable_overlap(self):
        for k,expected in (("t",[22,23,24]),("g",[8,9,10])):
            g = self.rows["js_"+k]["posterior_1"]
            self.assertEqual(g["tasks"]["repeat"],expected)
            self.assertEqual(g["tasks"]["both"],[0,0,0])
            changed = sorted((r["task"],r["one"],r["edit"]) for r in g["rows"]
                             if r["edit"]=="IF" or (r["one"]=="IF" and not r["same"]))
            self.assertEqual(changed,{"t":[("C09","IF","FI"),("C27","FF","IF")],
                                        "g":[("C15","IF","FF")]}[k])
        self.assertEqual(sum(v["counts"]["all"] for g in self.rows.values() for v in g.values()),784)
        self.assertTrue(all(v["tasks"]["both"]==[0,0,0] for g in self.rows.values() for v in g.values()))
        self.assertTrue(all(summary(v["rows"],int(key[-1]))=={a:b for a,b in v.items()
                        if a not in ("packages","rows")} for g in self.rows.values() for key,v in g.items()))

    def test_independent_fields(self):
        other = json.loads((ROOT/"joint_pairs/counts.json").read_bytes())
        mapping = dict(all="pairs",one="one_good",edit="edit_good",both="both_good",repeat="one_same",
                       one_tool="one_tool",decoder_tool="one_decoder",distinct="different")
        fields = 0
        for name,comparisons in self.rows.items():
            language,key = name.split("_")
            table = other[{"py":"python","js":"javascript"}[language]][key]
            for kind,data in comparisons.items():
                view,n = kind.split("_")
                label = "confirmed" if n=="0" else f"{kind}_{10-int(n)}"
                expected = {k:table[label][v] for k,v in mapping.items()}
                self.assertEqual(data["counts"],expected)
                fields += len(expected)
        self.assertEqual(fields,144)

    def test_markdown(self):
        text = PATH.with_name("README.md").read_text()
        rows = [[s.strip() for s in r.strip("|").split("|")] for r in text.splitlines()
                if r.startswith(("| Qwen3","| Granite"))]
        self.assertEqual(len(rows),18)
        seen = set()
        for i,(name,view,contrast,one,edit,same,apply,decode) in enumerate(rows):
            sample = ("py_" if i<14 else "js_")+{"Qwen3":"t","Granite":"g"}[name]
            n = {"Opposite orders":"0","1 and 9":"1","4 and 6":"4"}[contrast]
            key = view.lower()+"_"+n
            row = self.rows[sample][key]
            seen.add((sample,key))
            lower,joint,upper = row["tasks"]["repeat"]
            self.assertEqual(same,f"{joint} [{lower},{upper}]")
            self.assertEqual(list(map(int,[one,edit,apply,decode])),
                             [row["counts"][k] for k in ("one","edit","one_tool","decoder_tool")])
        self.assertEqual(len(seen),18)
