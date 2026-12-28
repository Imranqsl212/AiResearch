"""Independent table projection and finite optimization checks for XQ6EU."""
from collections import Counter
import csv
from fractions import Fraction as Q
from hashlib import file_digest
from itertools import combinations, product
from pathlib import Path
import re
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_mix as mix


def table(name):
    folder = Path(__file__).resolve().parents[1]/"paper/xq6eu_tse"
    path = folder/"results"/(name+".csv")
    ref = {n: h for h,n in (r.split("  ") for r in (folder/"SHA256SUMS").read_text().splitlines())}
    with path.open("rb") as f:
        if file_digest(f,"sha256").hexdigest() != ref["paper/xq6eu_tse/results/"+path.name]:
            raise ValueError("unverified "+name)
    with path.open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def projected():
    """Invert the uniform design from recorded observation probabilities."""
    roster = {r["project"]:(int(r["different"]),int(r["shared"])) for r in table("roster")}
    counts, totals = Counter(), Counter()
    for r in table("sort_links"):
        if r["mode"] != "main":
            continue
        pid, p0 = r["project"], int(r["p0"])
        d, shared = roster[pid]
        h, s = int(r["choice_h"]), int(r["choice_s"])
        for truth,p in enumerate((p0,10-p0)):
            # 2/#observations converts ten posterior tickets into runner tickets.
            key = pid, truth, int(r["rate"])
            totals[key] += p*(1+shared)
            counts[key] += p*(1+shared)*d*((h != truth)-(s != truth))
    cells = ((0,1), (0,9), (1,1), (1,9))
    if len(totals) != 120 or set(totals.values()) != {120}:
        raise ValueError("ticket coverage")
    return tuple(tuple(counts[pid,t,r] for t,r in cells) for pid in sorted(roster))


def risk(rows, weights):
    return sum(sum(x*p for x,p in zip(row, ps, strict=True))
               for row,ps in zip(rows,weights,strict=True))/(960*len(rows))


def best_by_brute_force(rows, options):
    best = None
    for pairs in product(options, repeat=len(rows)):
        if all(sum(k in p for p in pairs) == len(rows)//2 for k in range(4)):
            value = Q(sum(sum(r[k] for k in p) for p,r in zip(pairs,rows,strict=True)),
                      2*len(rows)*960)
            best = value if best is None else max(best, value)
    return best


def policy_gain(q):
    """Minimize over all deterministic maps from observed setting to selected file."""
    def costs(policy, rate, shared):
        errors = 0
        for goal, draw in product((0,1),range(10)):
            observed = goal if draw < rate else 1-goal
            selected = policy[0 if shared else observed]
            errors += selected != goal
        return Q(errors,20)
    result = Q()
    for shared in (0,1):
        distances = sum(int(r["different"]) for r in table("roster") if int(r["shared"]) == shared)
        options = [(costs(y,1,shared), costs(y,9,shared)) for y in product(range(2), repeat=2)]
        hidden = min((1-q)*a+q*b for a,b in options)
        disclosed = min((1-q)*a+q*d for (a,b),(c,d) in product(options,repeat=2))
        result += (hidden-disclosed)*distances/(8*30)
    return result


class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.info = mix.archive()
        cls.bounds = {case: mix.limit(cls.rows, case) for case in mix.OPTIONS}

    def test_conditional_source_and_contributions(self):
        self.assertEqual(self.rows, projected())
        self.assertEqual(self.info,Q(149,240))
        model = mix.rate_mix(self.rows, self.info)
        cells = {(r["axis"],r["level"]):Q(r["contribution_exact"]) for r in table("h1_decomposition")}
        for i, row in enumerate(self.rows, 1):
            self.assertEqual(Q(sum(row),960*4*30), cells["project",f"P{i:02}"])
        for s in ("low","high"):
            self.assertEqual(model[s]/2, cells["rate",s])
        self.assertEqual((model["low"], model["high"]), (Q(1,3600), -Q(11,720)))
        self.assertEqual(model["zero_at"], Q(1,56))
        self.assertEqual((1-model["zero_at"])*model["low"] + model["zero_at"]*model["high"], 0)

    def test_oracle_without_access_to_withheld_results(self):
        model = mix.rate_mix(self.rows, self.info)
        threshold = model["ideal_five_point_lower"]
        self.assertEqual(threshold, Q(15,149))
        for q in [model["zero_at"], threshold, 1-threshold, *(Q(i,100) for i in range(101))]:
            value = policy_gain(q)
            self.assertEqual(value, model["ideal_value_slope"]*min(q,1-q))
            self.assertEqual(value >= Q(1,20), threshold <= q <= 1-threshold)

    def test_continuous_optimality_certificate(self):
        # Reconcile an upper bound without searching over allocations. Subtract
        # column prices. Any feasible plan pays the same total for each column.
        rows = projected()
        for name,b in self.bounds.items():
            potential = b.prices
            if name == "free":
                upper = sum(sum(sorted(x-y for x,y in zip(r,potential,strict=True))[-2:]) for r in rows)
            else:
                left = (0,2) if name=="rate" else (0,3)
                right = tuple(set(range(4))-set(left))
                upper = sum(max(sum(r[k]-potential[k] for k in pair) for pair in (left,right)) for r in rows)
            self.assertEqual(Q(upper+15*sum(potential), 60*960), b.center+b.radius)
            self.assertEqual(b.center,-Q(3,400))

    def test_witnesses_margins_and_zero(self):
        for name,b in self.bounds.items():
            self.assertEqual(b.zero(),dict(rate=Q(54,145), association=Q(18,55), free=Q(144,845))[name])
            for e,sign in product((Q(0),Q(1),Q(1,7),b.zero()),(-1,1)):
                weights = b.weights(e, sign)
                self.assertEqual(len(weights),30)
                self.assertEqual([sum(col) for col in zip(*weights,strict=True)], [Q(15,2)]*4)
                for a,c,d,f in weights:
                    self.assertEqual(a+c+d+f,1)
                    self.assertEqual(set((a,c,d,f)),{(1+e)/4, (1-e)/4})
                    if name=="rate":
                        self.assertEqual((a,c),(d,f))
                    if name=="association":
                        self.assertEqual((a+c,a+d),(Q(1,2), Q(1,2)))
                self.assertEqual(risk(self.rows,weights), b.center + sign*e*b.radius)
            self.assertEqual(risk(self.rows,b.weights(b.zero())),0)
            self.assertLess(risk(self.rows,b.weights(b.zero()-Q(1,10000))),0)

    def test_numbering(self):
        # Relabel requested file 0 and 1 together with both implementations.
        mirrored = tuple(r[2:]+r[:2] for r in self.rows)
        for name,b in self.bounds.items():
            other = mix.limit(mirrored, name)
            self.assertEqual((other.center,other.radius), (b.center,b.radius))
            opposite = [tuple(-x for x in r) for r in self.rows]
            self.assertEqual(risk(opposite, mix.limit(opposite, name).zero_weights()), 0)

    def test_note_matches_certificates(self):
        text = Path(__file__).with_name("XQ6EU_MIX.md").read_text(encoding="utf8")
        lines = [s for s in text.splitlines() if s.startswith("| ")][1:]
        for line, name in zip(lines, ("rate", "association", "free"), strict=True):
            bound = self.bounds[name]
            e = bound.zero()
            lo = (bound.center-bound.radius)*100
            hi = (bound.center+bound.radius)*100
            pair = f"{float(25*(1-e)):.5f}% and {float(25*(1+e)):.5f}%"
            interval = f"[{float(lo):+.5f}, {float(hi):+.5f}]".replace("-", "−")
            self.assertEqual(line.split(" | ")[1:3], [f"{float(bound.radius*100):.5f}", interval])
            self.assertTrue(line.endswith(f" | {e} | {pair} |"))
            self.assertIn(str(bound.prices).replace(" ","").replace("-","−"), text)
        for link in re.findall(r"\]\(([^)]+)\)", text):
            self.assertTrue((Path(__file__).parent/link).exists(),link)


class Synthetic(unittest.TestCase):
    def test_enumerate_allocation_tables(self):
        rng = Random(20261227)
        for n in (2,4):
            for _ in range(12):
                rows = tuple(tuple(rng.randrange(-5,6) for _ in range(4)) for _ in range(n))
                for case,options in dict(rate=[(0,2),(1,3)], association=[(0,3),(1,2)],
                                         free=list(combinations(range(4),2))).items():
                    b = mix.limit(rows,case)
                    self.assertEqual(b.center+b.radius,best_by_brute_force(rows,options))
                    reverse = [tuple(-x for x in r) for r in rows]
                    self.assertEqual(b.center-b.radius,-best_by_brute_force(reverse,options))

    def test_flat_and_zero(self):
        for case in mix.OPTIONS:
            for value in (-960,0,960):
                b = mix.limit([(value,)*4]*4,case)
                self.assertEqual(b.radius,0)
                self.assertEqual(b.zero(), None if value else 0)
        m = mix.rate_mix([(0,)*4]*2,Q(0))
        self.assertTrue(m["all_zero"])
        self.assertIsNone(m["ideal_five_point_lower"])
        self.assertIsNone(mix.rate_mix([(1,2,1,2)]*2,Q(0))["zero_at"])

    def test_reject_bad_inputs(self):
        for rows in ([],[(0,)*4],[(1,2,3)]*2,[(False,)*4]*2,[(961,)*4]*2):
            with self.assertRaises(ValueError):
                mix.limit(rows,"free")
        with self.assertRaises(ValueError):
            mix.limit([(0,)*4]*2,"unknown")
        base = mix.limit([(1,0,0,0)]*2, "rate")
        for e in (2, -1, Q(4,3), 0.25):
            with self.assertRaises(ValueError):
                base.weights(e)

    def test_bad_witness(self):
        rows = ((9,9,0,0), (0,0,9,9))
        for pairs in ([(0,1)]*2,[(2,3),(0,1)],[(0,0),(1,1)]):
            with self.assertRaises(ValueError):
                mix.certificate(rows,"free",pairs)

    def test_bad_lookup(self):
        for decisions in ({}, {p:{} for p in mix.PROFILES},
                          {p:{("A","hidden",0,0,2,-1,-1,-1):(None,1)} for p in mix.PROFILES}):
            with self.assertRaises(ValueError):
                mix.conditional("A",[(0,0)]*10,decisions)


if __name__ == "__main__":
    unittest.main()
