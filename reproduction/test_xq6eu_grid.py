"""Check both grid diagonals, all direct replies and loss without reusing the pair matcher."""
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as Q
import csv
from itertools import product
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import xq6eu_grid as g
sys.path.insert(0,str(g.PAPER))
import design
from records import Source
import response_maps
import streams


def diagonals(y):
    # An additive score has equal sums on opposite diagonals. Strictly positive
    # on one and nonpositive on the other is impossible. The rest have witnesses.
    return y[0]==y[3] and y[1]==y[2] and y[0]!=y[1]


class Artificial(unittest.TestCase):
    def test_all_boolean_tables(self):
        kinds=Counter()
        self.assertEqual(g.TARGET,(1,0,0,1))
        self.assertEqual(len(g.RULES),14)
        for y in product((0,1),repeat=4):
            kinds[g.name(y)]+=1
            self.assertEqual(g.distance(y),int(diagonals(y)))
            self.assertEqual(y in g.RULES,not diagonals(y))
            # With zero ties permitted at the threshold, strict witnesses still exist.
            if not diagonals(y):
                self.assertTrue(any(all((constant+a*x+b*z)*(2*pick-1)>0
                                   for (x,z),pick in zip(g.POINTS,y,strict=True))
                                   for constant,a,b in product((-1,0,1),repeat=3)))
        self.assertEqual(kinds,dict(modal=1,inverse=1,one_hit=4,one_miss=4,
                                    observation=2,rate=2,constant=2))

    def test_bad_or_incomplete(self):
        for y in ((1,0,0),(0,1,None,1),(0,True,1,1),(0,1,2,0)):
            with self.assertRaises(ValueError):
                g.name(y)
        base=response_maps.Pair("main","example","fake",0,1,0,0,(0,1),(1,2),(0,1),(0,1),6,True)
        other=replace(base,modal=1,locations=(3,4))
        self.assertEqual(list(g.reconstruct([base,other]))[0].outputs,(0,1,0,1))
        for bad in ([base],[base,base],[base,replace(other,locations=(2,4))],
                    [base,replace(other,both=False)],[base,replace(other,named=(1,1))]):
            with self.assertRaises(ValueError):
                list(g.reconstruct(bad))


def places(data):
    """Read the model's original serialized letters and use the inverse printed assignment."""
    out=defaultdict(dict)
    ctrl=defaultdict(list)
    for (mode,profile),lane in data.items():
        if mode not in ("main","repeat","table"):
            continue
        for t,r in lane.items():
            letter=("A","B").index(json.loads(r.raw).strip())
            file=letter if t.flip==0 else 1-letter
            cell=mode,profile,t.pid,t.flip,t.menu
            if t.arm=="copy":
                ctrl[cell].append(letter==t.target)
            elif t.arm=="named":
                ctrl[cell].append(file==t.target)
            elif t.obs!=2 and t.arm in ("stated","posterior"):
                key=cell+(t.first,)
                if (t.obs,t.rate) in out[key]:
                    raise ValueError("repeated position")
                out[key][t.obs,t.rate]=t,file
    return out,ctrl


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as src:
            cls.panel=design.clients(src)
            bank,_,_=streams.read_all(src,cls.panel)
        cls.by_key,cls.ctrl=places(bank)
        cls.tables=g.archive()
        cls.results=list(g.summaries(cls.tables))

    def test_cells_and_physical_calls(self):
        unused=set(self.by_key)
        self.assertEqual(len(self.tables),2124)  # (27+27+5) x 3 profiles x 12 layouts
        for r in self.tables:
            key=r[:6]
            unused.remove(key)
            jobs=self.by_key[key]
            self.assertEqual(set(jobs),set(product((0,1),(1,9))))
            y=tuple(jobs[k][1] for k in sorted(jobs))
            self.assertEqual(y,r.outputs)
            self.assertEqual(len(self.ctrl[key[:5]]),4)
            self.assertEqual(all(self.ctrl[key[:5]]),r.clean)
            client=self.panel[r.project]
            self.assertEqual((r.different,r.both),(sum(client.mask),client.both))
            self.assertEqual(r.counts()["edits"],int(diagonals(y)))
            # Directly count mismatches for 4 x 8 x 10 requests; compare to
            # the balanced hidden reference without computing a modal action.
            actual=baseline=0
            for t,file in jobs.values():
                for pair in client.tests:
                    for ticket in range(10):
                        actual+=pair[file]!=pair[int(ticket>=t.p0())]
                        baseline+=pair[file]!=pair[ticket%2]
            self.assertEqual(baseline-actual,8*r.counts()["signed"])
        self.assertFalse(unused)

    def test_categories_by_response_changes(self):
        for r in self.tables:
            y=r.outputs
            v=sum(x!=z for x,z in zip(y[:2],y[2:]))
            h=int(y[0]!=y[1])+int(y[2]!=y[3])
            score=sum((t.p0()<5)==bool(action) for t,action in self.by_key[r[:6]].values())
            independent={(0,0,2):"constant",(2,0,2):"observation",(0,2,2):"rate",
                         (1,1,3):"one_miss",(1,1,1):"one_hit",(2,2,4):"modal",(2,2,0):"inverse"}
            self.assertEqual(independent[v,h,score],g.name(y))

    def test_primary_accounting(self):
        self.assertEqual(len(self.results),96)
        for row in self.results:
            c=row["counts"]
            self.assertEqual(c["all"]["tables"],sum(row["patterns"].values()))
            self.assertEqual(sum(c[k]["pp"] for k in g.CLASSES),c["all"]["pp"])
            self.assertTrue(all(c[k]["pp"]==0 for k in ("constant","observation","rate")))
            if (row["scope"],row["group"],row["profile"])!=("main","all","panel"):
                continue
            if row["arm"]=="stated":
                self.assertEqual([c[k]["tables"] for k in g.CLASSES],[0,0,21,37,160,99,7])
                self.assertEqual(c["all"]["pp"],Q(-3,4))
            else:
                self.assertEqual([c[k]["tables"] for k in g.CLASSES],[29,2,156,31,270,156,4])
                self.assertEqual(c["all"]["pp"],Q(943,288))

    def test_recover_rate_pairs_in_every_profile(self):
        with (g.PAPER/"results/reversals.csv").open(encoding="utf8") as f:
            sources={r["profile"]:r for r in csv.DictReader(f) if r["shared"]=="0"}
        for r in self.results:
            if (r["scope"],r["group"],r["arm"])!=("main","all","stated"):
                continue
            ref=sources.pop(r["profile"])
            c=r["counts"]["all"]
            self.assertEqual(c["correct_switch"],int(ref["correct"]))
            self.assertEqual(c["opposite_switch"],int(ref["reversed"]))
            self.assertEqual(2*c["tables"]-c["correct_switch"]-c["opposite_switch"],int(ref["same"]))
        self.assertFalse(sources)

    def test_project_denominators(self):
        posterior=[t for t in self.tables if t.mode=="main" and t.first!=-1]
        full=[t for t in posterior if g.hits(t.outputs)==4]
        self.assertEqual({r.profile for r in full},{"olmo"})
        self.assertEqual(len({r.project for r in full}),18)
        self.assertEqual(sum(t.clean for t in full),25)
        self.assertEqual({r.profile for r in posterior if g.hits(r.outputs)==0},{"rnj"})
        self.assertEqual(len({r.project for r in posterior if g.hits(r.outputs)==0}),2)


if __name__=="__main__":
    unittest.main()
