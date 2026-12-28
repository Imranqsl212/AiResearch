"""SYNTHETIC DATA. Enumerate completions and shuffle whole verdict pairs directly."""
from dataclasses import replace
from fractions import Fraction as Q
from itertools import permutations, product
from math import factorial
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alignment as a
sys.path.pop(0)
Case = a.Case
C = a.info.j.ledger.switches.c
P, M, I = 0,1,2
STATES = {P:C.P, M:C.M, I:C.I, None:None}
KEYS = ("gain","common","alignment")


def registered(rows):
    """Check the proposed primary endpoint, using repository IDs, not display slots."""
    locked, verdicts, decisions = {}, {}, {}
    for j,row in enumerate(rows,1):
        k = str(j)
        locked[k] = (j,"cluster")
        verdicts[k] = row.verdicts
        decisions[k] = dict(withheld=[STATES[v] for v in row.w],
                            shown=[STATES[v] for v in row.s])
    panel = C.reduce_panel(locked,verdicts,decisions)["panel"]
    return list(panel[C.PRIMARY]) if rows else None


def enumerate_scores(rows):
    # Real permutations of the n verdict PAIRS. W and S stay together, preserving
    # chronological orientation. Every permutation is equally weighted including
    # those mapping equal verdict pairs to one another.
    n = len(rows)
    def trials(row):
        fields = [(0,1) if x is None else (x,) for x in row.verdicts]
        fields += [(0,1,2) if x is None else (x,) for x in row.w+row.s]
        return list(product(*fields))
    result = {key:set() for key in KEYS}
    for completed in product(*(trials(r) for r in rows)):
        x = [r[:2]+(1,) for r in completed]
        def gain(order):
            return sum(sum(out[v] for v in data[2:6])-sum(out[v] for v in data[6:])
                       for data,out in zip(completed,order,strict=True))
        actual = Q(gain(x),4*n)
        average = Q(sum(gain(arr) for arr in permutations(x)),4*n*factorial(n))
        for name,v in zip(KEYS,(actual,average,actual-average),strict=True):
            result[name].add(v)
    return {k:[min(v),max(v)] for k,v in result.items()}


def blank(n):
    return (Case((None,None),(None,)*4,(None,)*4),)*n


class Alignment(unittest.TestCase):
    def checked(self, rows, *, enumerate_all=True):
        info = a.report(rows,domain=a.TAG,witnesses=True)
        actual = info["bounds"]
        self.assertEqual(actual["gain"],registered(rows))
        if enumerate_all:
            self.assertEqual(actual,enumerate_scores(rows))
        for key in KEYS:
            for v, witness in zip(actual[key],info["witnesses"][key],strict=True):
                fills = tuple(Case(**t) for t in witness)
                self.assertEqual(len(fills),len(rows))
                for row,fill in zip(rows,fills,strict=True):
                    for left,right in zip(row.verdicts+row.w+row.s,fill.verdicts+fill.w+fill.s,strict=True):
                        self.assertIsNotNone(right)
                        if left is not None:
                            self.assertEqual(left,right)
                measured = a.describe(fills)
                self.assertEqual(measured[key],v)
                self.assertEqual(measured["gain"],measured["common"]+measured["alignment"])
        return actual

    def test_identical_summaries_opposite_signs(self):
        panels = a.examples()
        for k,mix,rem in [("positive",1,1),("zero",2,0),("negative",3,-1)]:
            rows = panels[k]
            self.checked(rows)
            out = a.describe(rows)
            self.assertEqual(out["w"],Q(1,4))
            self.assertEqual(out["s"],Q(1,8))
            self.assertEqual(out["gain"],Q(1,8))
            self.assertEqual(out["common"],Q(mix,16))
            self.assertEqual(out["alignment"],Q(rem,16))
            self.assertEqual(out["switches"],[2,0,4])
            self.assertEqual(out["invalid_pairs"],0)
            self.assertEqual(out["invalid_frequency"],dict.fromkeys(KEYS,0))
            self.assertEqual([r.verdicts for r in rows], [(1,0),(1,0),(0,0),(0,0)])

    def test_displayed_comparisons_and_denominators(self):
        text = Path(__file__).with_name("ALIGNMENT.md").read_text()
        records = [row.strip("| ").split(" | ") for row in text.splitlines() if row.startswith("| ")]
        self.assertEqual(len(records),4)
        for row,k in zip(records[1:],("positive","zero","negative"),strict=True):
            cases = a.examples()[k]
            self.assertEqual(row[0]," and ".join("".join("PM"[x] for x in r.s) for r in cases[2:]))
            out = a.describe(cases)
            self.assertEqual(16-sum(out["switches"]),10)
            for s,key in zip(row[1:],("w","s",*KEYS),strict=True):
                self.assertEqual(Q(s.replace("−","-").rstrip("% p")),100*out[key])

    def test_empty_one_and_no_data(self):
        self.assertIsNone(a.report((),domain=a.TAG)["bounds"])
        self.assertIsNone(registered(()))
        self.assertIsNone(a.describe(()))
        out = self.checked(blank(1))
        self.assertEqual(out,dict(gain=[-1,1],common=[-1,1],alignment=[0,0]))

    def test_both_fail_both_pass_invalid_and_constant_verdicts(self):
        for v in product((0,1),repeat=2):
            r = Case(v,(P,I,P,M),(I,I,None,P))
            s = Case(v,(I,M,I,None),(I,None,I,P))
            self.assertEqual(self.checked((r,s))["alignment"], [0,0])
        rows = a.examples()["invalid_only"]
        self.checked(rows)
        self.assertEqual(a.describe(rows)["invalid_frequency"]["gain"],1)
        self.assertEqual(a.describe(rows)["relative_file_mix"]["gain"],0)
        # Invalid recovery can also covary with the ease of a test.
        easy = Case((0,0),(I,)*4,(M,)*4)
        hard = Case((1,1),(P,)*4,(I,)*4)
        pair = a.describe((easy,hard))
        self.assertEqual(pair["invalid_frequency"]["alignment"],Q(1,2))
        self.assertEqual(pair["relative_file_mix"]["alignment"],0)

    def test_all_two_project_verdict_states(self):
        for p0,m0,p1,m1 in product((None,0,1),repeat=4):
            rows = (Case((p0,m0),(P,P,I,None),(M,M,I,M)), Case((p1,m1),(M,I,M,M),(P,None,M,P)))
            self.checked(rows)

    def test_mixed_three_project_assignments(self):
        rng = Random(4203)
        for _ in range(48):
            data = [rng.choice((0,1,None)) for i in range(6)]
            positions = rng.choices((P,M,I), k=24)
            for index in rng.sample(range(24),rng.randrange(5)):
                positions[index] = None
            rows = tuple(Case(tuple(data[2*i:2*i+2]),tuple(positions[8*i:8*i+4]),
                              tuple(positions[8*i+4:8*i+8])) for i in range(3))
            self.checked(rows)

    def test_proof_over_all_missing_full_panel_and_odd_sizes(self):
        for n in (2,3,5,9,13,30):
            r = self.checked(blank(n),enumerate_all=False)
            width = Q(4*(n//2)*(n-n//2),n*n)
            self.assertEqual(r,dict(gain=[-1,1],common=[-1,1],alignment=[-width,width]))

    def test_one_shared_unknown_cannot_vary_by_arm(self):
        row = Case((None,0),(P,)*4,(P,)*4)
        self.assertEqual(self.checked((row,row)),dict.fromkeys(KEYS,[0,0]))
        arm = Case((None,None),(P,)*4,(M,)*4)
        self.assertEqual(self.checked((arm,arm))["alignment"],[0,0])
        # Independent subtraction would return [-2, 2].
        self.assertEqual(self.checked((arm,arm))["gain"],[-1,1])
        self.assertEqual(self.checked((arm,arm))["common"],[-1,1])

    def test_unchanged_unfiled_fixture_reduction(self):
        plan = a.info.j.prepare()
        for pattern in a.info.j.PATTERNS:
            panel = a.info.meter(plan,pattern)
            rows = a.cases(panel)
            self.checked(rows,enumerate_all=False)
            expected = a.info.report(panel)["bounds"]["recorded_contrast"]["fractions"]
            self.assertEqual(expected,[str(x) for x in registered(rows)])
            self.assertEqual(len(rows),12)
            v = [r.verdicts for r in rows]
            self.assertEqual([v.count(k) for k in [(0,1),(1,0),(1,1),(0,0),(None,0)]],[3,3,1,1,4])
            top = Q(1,3) if pattern == "meter-adopt" else 0
            self.assertEqual(a.report(rows,domain=a.TAG)["bounds"],
                             dict(gain=[0,top],common=[0,top],alignment=[0,0]))

    def test_permutations_arm_swap_and_global_file_reversal(self):
        rows = (Case((0,None),(P,I,None,M),(M,I,P,M)),Case((1,0),(M,P,P,M),(I,None,P,P)),
                Case((0,1),(I,M,None,P),(M,M,I,P)))
        original = self.checked(rows)
        rev = {P:M, M:P, I:I, None:None}
        def invert(r):
            return Case(r.verdicts[::-1],tuple(map(rev.get,r.w)),tuple(map(rev.get,r.s)))
        self.assertEqual(self.checked(tuple(map(invert,rows))), original)
        self.assertEqual(self.checked(rows[::-1]),original)
        self.assertEqual(self.checked(tuple(Case(r.verdicts,r.s,r.w) for r in rows)),
                         {k:[-hi,-lo] for k,(lo,hi) in original.items()})

    def test_partial_schedules_and_projection_tamper(self):
        p = a.example_panel(("MPPM","MMMM"))
        for cut in range(33):
            events = tuple(replace(row,reply=None) if i>=cut else row
                           for i,row in enumerate(p.rows.values()))
            new = a.info.prepare(tuple(p.tasks.values()),events,domain=a.TAG)
            rows = a.cases(new)
            self.assertEqual(sum(r.w.count(None)+r.s.count(None) for r in rows),32-cut)
            self.checked(rows,enumerate_all=cut>=30)
        unsafe = replace(p,choices=dict(p.choices))
        unsafe.choices[next(iter(p.choices))] = (I,)*4
        with self.assertRaises(ValueError):
            a.cases(unsafe)

    def test_decline_inconsistent_panels(self):
        for bad in [blank(31), [blank(1)[0]], ("unknown",)]:
            with self.assertRaises(ValueError):
                a.report(bad,domain=a.TAG)
        with self.assertRaises(ValueError):
            a.report(blank(1),domain="ARCHIVAL STUDY")
        for invalid in (True,-1,3,0.0,"A","invalid"):
            with self.assertRaises(ValueError):
                Case((None,None),(0,1,2,invalid),(0,0,0,1))
        for bad in ((),(0,),(1,True),(2,0),(1,None,0)):
            with self.assertRaises(ValueError):
                Case(bad,(0,)*4,(1,)*4)
        with self.assertRaises(ValueError):
            a.describe(blank(1))


if __name__ == "__main__":
    unittest.main()
