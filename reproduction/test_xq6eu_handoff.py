"""Read-only cross-checks from archived tables and synthetic decision problems."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import file_digest
from itertools import product
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_handoff as h


def source(name):
    path = h.PAPER / "results" / (name+".csv")
    ref = {k:v for v,k in (line.split("  ") for line in
           (h.PAPER / "SHA256SUMS").read_text().splitlines())}
    with path.open("rb") as stream:
        if file_digest(stream,"sha256").hexdigest() != ref[path.relative_to(h.PAPER.parents[1]).as_posix()]:
            raise ValueError(name+" digest")
    with path.open(encoding="utf8",newline="") as stream:
        return list(csv.DictReader(stream))


def rebuilt():
    """Integrate posterior probabilities from the archived pair table, no runner tickets."""
    specs = {r["project"]:(bool(int(r["check_both"])),Q(r["different"])/8)
             for r in source("roster")}
    pairs = defaultdict(list)
    for r in source("sort_links"):
        if r["mode"] != "main":
            continue
        pairs[r["profile"],r["project"]].append((Q(r["p0"])/10,
                int(r["choice_first0"]),int(r["choice_first1"])))
    result = {}
    for (model,pid),lookup in pairs.items():
        both,price = specs[pid]
        # Integrate over the latent true request within each distinct
        # observation, counting each initial row order once.
        counts = Counter()
        for p0,a,b in lookup:
            base = Q(1,2*len(lookup))
            for answer in (a,b):
                correct = (p0,1-p0)[answer]
                counts[a!=b,correct,False] += base*correct
                if both:
                    counts[a!=b,correct,True] += base*(1-correct)
        total = sum(counts.values())
        switch = sum((m for (s,_,_),m in counts.items() if s),Q())
        weaker = sum((m for (_,p,_),m in counts.items() if p<Q(1,2)),Q())
        # Shared (1/2) beliefs form a single tier by themselves.
        def frac(want, n, first):
            if first:
                return min(Q(1),want/n)
            return max(Q(),(want-n)/(total-n))
        for cap, volume in (("matched",switch),("1/4",total/4)):
            result[cap,model,pid] = Counter()
            for (s,p,wrong),m in counts.items():
                key = (both,wrong,price,frac(volume,switch,s),frac(volume,weaker,p<Q(1,2)))
                result[cap,model,pid][key] += m
    return result


def exhaustive(cells, cap, endpoint):
    """Vertex search in three dimensions, retaining both budgets.

    Two linear capacity inequalities and 0 <= z_i <= 1. Vertices have
    zero, one, or two nonintegral variables. All constraints are kept,
    including those that the analytical derivation proves redundant at
    the optimum. No ordering by effect size is used.
    """
    need = [sum(x.mass * getattr(x,k) for x in cells)*cap for k in "dp"]
    matrix = [[x.mass * getattr(x,k) for x in cells] for k in "dp"]
    n = len(cells)
    low, high = Q(1), Q(-1)
    for start in product((Q(),Q(1),None),repeat=n):
        free = [i for i,z in enumerate(start) if z is None]
        if len(free)>2:
            continue
        a,b = matrix
        rest = [n0-sum(w*z for w,z in zip(row,start,strict=True) if z is not None)
                for row,n0 in zip(matrix,need,strict=True)]
        options = []
        if len(free)==0:
            options.append(())
        elif len(free)==1:
            i, = free
            options.extend((n0/row[i],) for row,n0 in zip(matrix,rest,strict=True) if row[i])
        else:
            i,j = free
            determinant = a[i]*b[j]-a[j]*b[i]
            if determinant:
                m,n0 = rest
                options.append(((m*b[j]-a[j]*n0)/determinant,(a[i]*n0-m*b[i])/determinant))
        for option in options:
            z = list(start)
            for i,v in zip(free,option,strict=True):
                z[i]=v
            if not all(0<=v<=1 for v in z) or any(
                    sum(w*v for w,v in zip(row,z,strict=True)) > v0
                    for row,v0 in zip(matrix,need,strict=True)):
                continue
            score = sum(x.mass * (x.d-x.p) * v *
                        (Q(x.distance>0) if endpoint=="silent" else x.distance)
                        for x,v in zip(cells,z,strict=True))
            low,high = min(low,score),max(high,score)
    return low,high


class CheckHandoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blocks = h.archive()
        cls.panel = {c:{k:h.summary(h.pool(cls.blocks,c),k) for k in h.ENDPOINTS} for c in h.CAPS}

    def test_published_margins(self):
        h.match_paper(self.blocks,self.panel)
        for name in ("review_budget","review_strata"):
            self.assertTrue(source(name))

    def test_two_reconstructions(self):
        got = {}
        for key,cells in self.blocks.items():
            got[key] = Counter()
            for x in cells:
                got[key][x.both,x.wrong,x.distance,x.d,x.p] += x.mass
        self.assertEqual(len(got),180)
        self.assertEqual(got,rebuilt())

    def test_fractional_vertices_keep_both_caps(self):
        profiles = [(Q(),Q(1),Q(1,2)),(Q(1,5),Q(2,3),Q(1)),(Q(),Q(1,2),Q(1,2))]
        for d in profiles:
            for p in (d,d[::-1],d[1:]+d[:1],(sum(d)/3,)*3):
                for distance in ((Q(1),Q(3,8),Q(5,8)),(Q(1),Q(),Q())):
                    cells = [h.Cell(Q(1,3),True,False,k,a,b) for a,b,k in
                             zip(d,p,distance,strict=True)]
                    for e,endpoint in product((Q(),Q(1,10),Q(1,4),Q(1,2),Q(1)),h.ENDPOINTS):
                        volume = e*sum(d)/3
                        lower = h.maximize(h.frontier(cells,endpoint,"p",True),volume)[0]
                        upper = h.maximize(h.frontier(cells,endpoint,"d",True),volume)[0]
                        self.assertEqual(exhaustive(cells,e,endpoint),(-lower,upper))

    def test_portfolio_caps_are_equal(self):
        for cells in self.blocks.values():
            for part in (False,True):
                self.assertEqual(sum(x.mass*x.d for x in cells if x.both==part),
                                 sum(x.mass*x.p for x in cells if x.both==part))

    def test_only_one_pass_is_protected(self):
        cells = [h.Cell(Q(1,3),False,False,Q(7,8),Q(1),Q(1))]
        z = h.summary(cells,"mismatch")
        self.assertEqual(z["unresolved"],0)
        for route in z["risks"].values():
            self.assertEqual(route["1"]["joint"],[0,0])
        self.assertFalse(z["comparison"]["specific"]["reverses"])

    def test_no_referral_no_coverage_gain(self):
        x = h.Cell(Q(1),True,True,Q(1,4),Q(),Q())
        out = h.summary([x],"mismatch")
        self.assertEqual(out["risks"]["d"]["1"]["conditional"],[Q(1,4)]*2)
        self.assertEqual(out["comparison"]["base-d"]["tie"],0)

    def test_same_review_cancels_only_with_shared_assumption(self):
        cells = [h.Cell(Q(1),True,False,Q(1),Q(1),Q(1))]
        s = h.summary(cells,"mismatch")
        self.assertEqual(s["comparison"]["common"]["bounds"]["1"]["joint"],[0,0])
        self.assertEqual(s["comparison"]["specific"]["bounds"]["1"]["joint"],[-1,1])

    def test_separate_improvement_and_relative_tie(self):
        s = self.panel["matched"]["mismatch"]
        self.assertEqual((s["passed"],s["referred"],s["unresolved"]),
                         (Q(773,900),Q(27,160),Q(191,1440)))
        cuts = s["comparison"]
        self.assertEqual(cuts["specific"]["tie"],Q(317,955))
        self.assertEqual(cuts["common"]["tie"],Q(503567681,1425108300))
        self.assertEqual(cuts["base-p"]["tie"],Q(1611,1910))
        for route in ("specific","common"):
            lower = cuts[route]["bounds"]
            self.assertGreater(lower["1/4"]["joint"][0],0)
            self.assertLess(lower["1/2"]["joint"][0],0)
        self.assertLess(cuts["base-d"]["bounds"]["1/2"]["joint"][0],0)
        self.assertGreater(cuts["base-p"]["bounds"]["1/2"]["joint"][0],0)

    def test_any_disagreement_unweighted_threshold(self):
        for cap in h.CAPS:
            s = self.panel[cap]["silent"]
            for k,base in (("specific",s["d"]),("base-p",s["baseline"])):
                self.assertEqual(s["comparison"][k]["tie"],(base-s["p"])/s["unresolved"])

    def test_score_only_rules_by_initial_error_tier(self):
        # Integrate over each disclosed probability conditional on the
        # initial selection. Never use a held-out value to decide.
        registry = {r["project"]:r for r in source("roster")}
        groups = defaultdict(Counter)
        for r in source("sort_links"):
            if r["mode"]!="main" or registry[r["project"]]["check_both"]!="1":
                continue
            p0 = Q(r["p0"])/10
            self.assertNotEqual(p0,Q(1,2))
            a,b = int(r["choice_first0"]),int(r["choice_first1"])
            for answer in (a,b):
                groups[r["project"],r["profile"]][a!=b,(p0,1-p0)[answer]] += 1
        self.assertEqual(len(groups),63)
        settings = {"keep":(0,0),"flip":(1,1),"modal":(1,0),"fair":(Q(1,2),Q(1,2)),
                    "fractional":(Q(2,7),Q(1,6))}
        for cap,ep in product(h.CAPS,h.ENDPOINTS):
            total = defaultdict(Counter)
            for (pid,model),counts in groups.items():
                n = sum(counts.values())
                volume = Q(n,4) if cap=="1/4" else sum(v for (s,_),v in counts.items() if s)
                price = Q(registry[pid]["different"])/8 if ep=="mismatch" else Q(1)
                def selected(axis,key):
                    above = sum(v for k,v in counts.items() if
                                (k[0]>key[0] if axis=="d" else k[1]<key[1]))
                    equal = sum(v for k,v in counts.items() if
                                (k[0]==key[0] if axis=="d" else k[1]==key[1]))
                    return min(Q(1),max(Q(),Q(volume-above,equal)))
                block = defaultdict(Counter)
                for (switch,p),v in counts.items():
                    for axis in ("d","p"):
                        share = selected(axis,(switch,p))
                        for rule,(weak,strong) in settings.items():
                            flip = share * (weak if p < Q(1,2) else strong)
                            block[rule][axis] += Q(v,n)*price*((1-flip)*(1-p)+flip*p)
                margin = block["modal"]["d"]-block["modal"]["p"]
                self.assertGreaterEqual(margin,0)
                for rule,(a,b) in settings.items():
                    self.assertEqual(block[rule]["d"]-block[rule]["p"],(a+b)*margin)
                    total[rule].update(block[rule])
            for name, pair in self.panel[cap][ep]["score_rules_conditional"].items():
                self.assertEqual(pair,{k:total[name][k]/90/Q(773,900) for k in ("d","p")})

    def test_all_breakpoints_and_witnesses(self):
        for c,ep in product(h.CAPS,h.ENDPOINTS):
            row = self.panel[c][ep]
            for result in row["comparison"].values():
                for name in ("subtract","add"):
                    segments = [h.Segment(**rec) for rec in result[name]]
                    total = sum((p.capacity for p in segments),Q())
                    self.assertLessEqual(total,row["unresolved"])
                    cost = gain = Q()
                    for k in segments:
                        cost += k.capacity
                        gain += k.capacity*k.price
                        got,required,other,price = h.maximize(segments,cost)
                        self.assertEqual((got,required),(gain,cost))
                        self.assertLessEqual(other,cost)
                        self.assertLessEqual(price,k.price)
                target = row["unresolved"] * result["tie"]
                self.assertEqual(h.maximize([h.Segment(**v) for v in result["subtract"]],
                                            target)[0],result["initial"])

    def test_infeasible_and_boundary_margins(self):
        terms = [h.Segment(Q(1,2),Q(1,2),Q())]
        self.assertEqual(h.crossover(terms,Q(1),Q(1,3)),(None,False))
        self.assertEqual(h.crossover(terms,Q(1),Q(1,4)),(Q(1,2),False))
        self.assertEqual(h.crossover(terms,Q(1),Q(1,8)),(Q(1,4),True))

    def test_published_note_tables(self):
        expected=[]
        matched=self.panel["matched"]["mismatch"]
        for e in ("0","1/4","1/2"):
            row=[]
            for k in ("d","p","specific","common"):
                block = (matched["risks"][k] if k in ("d","p")
                         else matched["comparison"][k]["bounds"])
                row.extend(dict.fromkeys(block[e]["conditional"]))
            expected.append(row)
        for cap,ep in product(h.CAPS,h.ENDPOINTS):
            entries=self.panel[cap][ep]["comparison"]
            expected.append([entries[k]["tie"] for k in ("specific","common","base-d","base-p")])
        for policy in ("keep","modal","fair","flip"):
            expected.append([matched["score_rules_conditional"][policy][k] for k in ("d","p")])
        lines=Path(__file__).with_name("XQ6EU_HANDOFF.md").read_text().splitlines()
        table=[re.findall(r"−?\d+\.\d{4}",line) for line in lines if line.startswith("|")]
        actual=[row for row in table if row]
        wanted=[[f"{float(100*x):.4f}".replace("-","−") for x in row] for row in expected]
        self.assertEqual(actual,wanted)

    def test_reject_bad_inputs(self):
        with self.assertRaises(ValueError):
            h.Cell(Q(1),False,True,Q(1),Q(),Q())
        with self.assertRaises(ValueError):
            h.maximize([h.Segment(Q(1),Q(1,4),Q(1,2))],Q(1))
        with self.assertRaises(ValueError):
            h.maximize([],0.4)
        with self.assertRaises(ValueError):
            h.maximize([],Q(-1))
        with self.assertRaises(ValueError):
            h.paths("P01",[(0,1)]*9,{})


if __name__ == "__main__":
    unittest.main()
