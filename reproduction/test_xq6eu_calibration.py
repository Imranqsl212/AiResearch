"""Separate forward scoring and analytic upper bounds for channel sensitivity."""
from collections import Counter
import csv
from dataclasses import replace
from fractions import Fraction as F
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_calibration as cal

BITS = (0, 1)
ONE = F(1, 10)
HALF = F(1, 2)
POLICIES = ("hidden", "stated", "posterior", "smaller", "larger")


def verified(stem):
    path = cal.ARTICLE / "results" / f"{stem}.csv"
    name = "paper/xq6eu_tse/results/" + path.name
    pins = [r.split("  ") for r in (cal.ARTICLE/"SHA256SUMS").read_text().splitlines()]
    with path.open("rb") as src:
        if [d for d, p in pins if p == name] != [file_digest(src, "sha256").hexdigest()]:
            raise ValueError("unverified table")
    with path.open(encoding="utf-8", newline="") as src:
        return list(csv.DictReader(src))


def conditional_counts():
    """Count wrong calls conditional on target, regime and runner choice.

    At most one full row per distinct (project, profile, setting, layout,
    regime). For ties the same display is reused for both runner choices.
    """
    roster = {r["project"]: r for r in verified("roster")}
    counts, seen = Counter(), Counter()
    for row in verified("sort_links"):
        if row["mode"] != "main":
            continue
        pid = row["project"]
        dist = roster[pid]["mask"].count("1")
        regime = {1:0, 9:1}[int(row["rate"])]
        o = int(row["obs"])
        p0 = int(row["p0"])
        if (p0 == 5) != (o == 2) or (o == 2) != bool(int(roster[pid]["shared"])):
            raise ValueError("inconsistent observation")
        a,b,c,d = (int(row["choice_"+s]) for s in ("h", "s", "first0", "first1"))
        posterior = (c, d)
        smaller = ((c,d) if p0 == 5 else (c,c) if p0 < 5 else (d,d))
        larger = ((c,d) if p0 == 5 else (d,d) if p0 < 5 else (c,c))
        actions = (a,a), (b,b), posterior, smaller, larger
        for runner in BITS if o == 2 else [o]:
            seen[pid,regime,runner] += 1
            for target, i in product(BITS, range(5)):
                wrong = sum(y != target for y in actions[i])
                counts[pid,regime,runner,target,i] += dist * wrong
    if len(seen) != 120 or set(seen.values()) != {12}:
        raise ValueError("incomplete exposure")
    return counts


def forward(counts, pid, low, high, i):
    # Two request-specific success probabilities per regime.
    total = 0
    for r, target, runner in product(BITS, repeat=3):
        p = (low,high)[r][target]
        total += (p if target == runner else 1-p)*counts[pid,r,runner,target,i]
    return F(total, 2*2*3*4*2*8)


def policy_cost(rule, channel, shared):
    total = 0
    for t,r,o in product(BITS, repeat=3):
        pr = channel[r][t]
        observed = 0 if shared else o
        y = rule[observed] if len(rule) == 2 else rule[2*r+observed]
        if y != t:
            total += pr if t == o else 1-pr
    return F(total, 4)


def dual(scores, radius):
    """No sorting or primal solution. Minimize the upper bound over prices.

    Valuing a unit at p permits independent choice of lower/upper bounds
    on each residual. Any price certifies an upper bound. A tight price
    with a positive rightward coefficient also excludes all smaller radii.
    """
    lo, hi = max(F(0), ONE-radius), ONE+radius
    values = []
    for price in set(scores):
        residual = [w-price for w in scores]
        pos = sum(w for w in residual if w > 0)
        neg = sum(w for w in residual if w < 0)
        values.append((len(scores)*ONE*price+hi*pos+lo*neg,
                       pos-(neg if radius <= ONE else 0)))
    upper = min(v for v,_ in values)
    return upper, max(s for v,s in values if v == upper)


def bound(coef, label, rad, split, complement, orientation):
    # Bound orientation * gain. Independent coordinates per regime unless
    # complement is required. Keep project weights even for unequal groups.
    const = sum(sum(row) for row in coef)*HALF*orientation
    gain = slope = F(0)
    for group in (set(label) if split else [None]):
        selected = [row for row, lab in zip(coef,label,strict=True)
                    if group is None or lab == group]
        vectors = [[sum(row) for row in selected]] if complement else zip(*selected, strict=True)
        for vec in vectors:
            value, derivative = dual([-orientation*x for x in vec], rad)
            gain += value
            slope += derivative
    return (const+gain)/len(coef), slope/len(coef)


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = cal.archive()
        cls.count = conditional_counts()
        cls.summary = cal.report(cls.rows, witnesses=True)

    def test_all_30_choices_projected_independently(self):
        self.assertEqual(len(self.rows), 30)
        # Corners of both request-specific probability squares include
        # displays of probability zero. Also exercise interior asymmetry.
        scenarios = list(product(tuple(product(BITS, repeat=2)), repeat=2))
        scenarios += [((F(1,5), 0), (F(4,5), 1)), ((0,F(2,5)), (F(3,4),F(7,8)))]
        for x,(low,high),i in product(self.rows, scenarios, range(5)):
            cost = forward(self.count, x.project, low, high, i)
            self.assertEqual(x.risk(POLICIES[i], sum(low)*HALF, 1-sum(high)*HALF), cost)

    def test_nominal_records(self):
        risks = self.summary["policy_risks"]
        self.assertEqual(risks["hidden"], F(41,120))
        self.assertEqual(risks["stated"], F(419,1200))
        self.assertEqual(self.summary["optimal"], [F(41,120), F(7,75)])
        self.assertEqual([self.summary["comparisons"][k]["original"] for k in
                          ("hidden-stated","stated-posterior","smaller-larger")],
                         [-F(3,400), F(1159,28800), F(83,1600)])
        self.assertEqual([r["common"] for r in self.summary["comparisons"].values()],
                         [(F(1,2880),-F(11,576)), (F(607,11520),F(23,480)),
                          (F(283,5760),F(29,360))])

    def test_all_channel_witnesses_and_duals(self):
        labels = [r.shared for r in self.rows]
        self.assertEqual(labels.count(True), 3)
        for name, rec in self.summary["comparisons"].items():
            ia, ib = (POLICIES.index(p) for p in name.split("-"))
            for mode, table in rec["bounds"].items():
                split = mode.startswith("split")
                complement = mode.endswith("complement")
                for epsilon, cell in table["limits"].items():
                    rad = F(epsilon)
                    for sign, end in ((-1,"min"), (1,"max")):
                        qs = cell[end+"_q"]
                        self.assertEqual(len(qs), 30)
                        for low,high in qs:
                            self.assertTrue(0 <= low <= HALF <= high <= 1)
                            self.assertLessEqual(max(abs(low-ONE),abs(high-9*ONE)),rad)
                            if complement:
                                self.assertEqual(low+high,1)
                        for label in ([True,False] if split else [None]):
                            block = [p for p,l in zip(qs,labels,strict=True)
                                     if label is None or label == l]
                            self.assertEqual(tuple(sum(col)/len(block)
                                                   for col in zip(*block,strict=True)),(ONE,9*ONE))
                        def loss(i):
                            return sum(forward(self.count, r.project, (l,l), (h,h), i)
                                       for r,(l,h) in zip(self.rows,qs,strict=True))/30
                        self.assertEqual(loss(ia)-loss(ib),cell[end])
                        upper,slope = bound(rec["project_coefficients"],labels,rad,split,complement,sign)
                        self.assertEqual(upper,sign*cell[end])
                        if table["zero"] == rad and upper == 0:
                            self.assertGreater(slope, 0)
                extreme = table["limits"]["2/5"]
                if table["zero"] is None:
                    self.assertGreater(extreme["min"]*extreme["max"], 0)
                else:
                    self.assertEqual(table["limits"][str(table["zero"])]["max"], 0)
                    self.assertGreater(extreme["max"], 0)

    def test_exact_first_zero_radii(self):
        bounds = self.summary["comparisons"]["hidden-stated"]["bounds"]
        self.assertEqual({k:r["zero"] for k,r in bounds.items()},
                         {"all_free": F(58,395), "split_free": F(247,1580),
                          "all_complement": None, "split_complement": None})
        for k in ("stated-posterior","smaller-larger"):
            self.assertTrue(all(b["zero"] is None
                                for b in self.summary["comparisons"][k]["bounds"].values()))

    def test_published_sensitivity_table_and_example(self):
        note = Path(__file__).with_name("XQ6EU_CALIBRATION.md").read_text()
        def display(x):
            value = round(x*1000000)
            sign = "+" if value > 0 else "−"
            return sign+f"{abs(value)//10000}.{abs(value)%10000:04}"
        headings = {"Hidden − stated":"hidden-stated","Stated − posterior":"stated-posterior",
                    "Smaller − larger first":"smaller-larger"}
        table = [s.strip("|").split("|") for s in note.splitlines() if s.startswith("| ")]
        self.assertEqual(len(table),10)
        self.assertEqual([v.strip() for v in table[3][2:]], [f"{v} pp" for v in (5,10,20,40)])
        seen = set()
        for title, typ, *printed in table[4:]:
            key = headings[title.strip()]
            mode = typ.strip().lower().replace(", ","_")
            seen.add((key,mode))
            cells = self.summary["comparisons"][key]["bounds"][mode]["limits"]
            for e, record in zip(cal.RADII[1:],printed,strict=True):
                cell = cells[str(e)]
                self.assertEqual(record.strip(),f"[{display(cell['min'])}, {display(cell['max'])}]")
        self.assertEqual(len(seen),6)
        qs = []
        for row, name in zip(table[1:3], ["Low", "High"], strict=True):
            regime, selected, on, off = [s.strip() for s in row]
            self.assertEqual(regime,name)
            members = set(selected.split())
            self.assertEqual(len(members),10)
            self.assertEqual(sum(r.shared for r in self.rows if r.project in members),1)
            qs.append([F(on if r.project in members else off) for r in self.rows])
        witness = self.summary["comparisons"]["hidden-stated"]["bounds"]["split_free"]
        self.assertEqual(list(zip(*qs,strict=True)), witness["limits"]["1/5"]["max_q"])
        losses = [sum(forward(self.count,r.project,(l,l),(h,h),i)
                      for r,l,h in zip(self.rows,*qs,strict=True))/30 for i in (0,1)]
        self.assertIn(f"{losses[0]} and {losses[1]}",note)
        self.assertEqual((losses[0]-losses[1])*100, F("0.09375"))

    def test_indeterminate_and_duplicate_records_block(self):
        row = self.rows[0]
        for bad in ([], [row, row]):
            with self.assertRaises(ValueError):
                cal.report(bad)
        for change in (dict(distance=True),dict(distance=-1),dict(shared=0),
                       dict(alignment=((1,)*5, (1,)*5)), dict(alignment=((0,)*4,)*2)):
            with self.assertRaises(ValueError):
                replace(row, **change)
        args = "P", [(0,1)]*10
        for missing in (None, (None,1), (False,1), (0,0), (0,1)):
            lane = {("P","hidden",0,0,0,-1,-1,-1): missing} if missing else {}
            lane["P","stated",0,0,0,1,-1,-1] = (1,1)
            with self.assertRaises(ValueError):
                cal.read_row(*args, {m:lane for m in cal.PROFILES})


class Synthetic(unittest.TestCase):
    def test_best_policies_include_asymmetry_and_zero_mass_events(self):
        regimes = tuple(product((0,F(1,5),HALF),repeat=2))
        hidden = list(product(BITS, repeat=2))
        informed = list(product(BITS, repeat=4))
        for shared,low,other in product((False,True),regimes,regimes):
            channel = (low, tuple(1-e for e in other))
            row = cal.Row("unit", shared, F(1), ((0,)*5,)*2)
            brute = tuple(min(policy_cost(rule,channel,shared) for rule in rules)
                          for rules in (hidden,informed))
            self.assertEqual(row.optimal(sum(low)*HALF,sum(other)*HALF), brute)
        # A degenerate observation can leave one response rule unused.
        for channel in (((0,1),(1,0)), ((1,0),(0,1))):
            for rule in hidden+informed:
                self.assertEqual(policy_cost(rule,channel,False), HALF)

    def test_asymmetric_observation_and_symmetric_total_loss(self):
        # In the high regime both give 9/10 mean accuracy. Observing file 0
        # has posterior 1 in the second channel. File 1 gives 5/6.
        first, second = (9*ONE,9*ONE),(8*ONE, F(1))
        self.assertNotEqual(first[0]/(first[0]+1-first[1]),
                            second[0]/(second[0]+1-second[1]))
        self.assertEqual(second[1]/(second[1]+1-second[0]), F(5,6))
        for policy in product(BITS, repeat=4):
            self.assertEqual(policy_cost(policy, (first,first), False),
                             policy_cost(policy, (second,second), False))

    def test_single_block_extrema_by_exhaustive_lattice(self):
        # All vertices are on this lattice. At most one coordinate of
        # a box slice is interior, and that coordinate follows by subtraction.
        for k in range(1, 5):
            for e in (0,F(1,20),ONE,F(3,20),F(1,5),F(2,5)):
                states = [F(i,20) for i in range(11) if abs(i*F(1,20)-ONE)<=e]
                points = [p for p in product(states, repeat=k) if sum(p) == k*ONE]
                for weight in product((-1,0,2), repeat=k):
                    def value(p):
                        return sum(a*b for a,b in zip(weight,p,strict=True))
                    xs = cal.allocation(weight,e)
                    self.assertIn(xs, points)
                    self.assertEqual(value(xs), max(map(value,points)))

    def test_crossing_before_after_clip_and_tie_only(self):
        # Cases with both signs, degeneracies, odd blocks and a last-point tie.
        for coef in (((0,0),), ((1,0),), ((1,0),(-1,0)),
                     ((7,0),(-6,0)), ((-7,0),(6,0)), ((0,-4),(0,3)),
                     ((0,4),(0,-3),(0,0)), ((1,0),) + ((0,0),)*4):
            group = (tuple(range(len(coef))),)
            root = cal.crossing(coef, group, False)
            original = sum(sum(c) for c in coef)
            sign = -1 if original>0 else 1
            value, slope = bound(coef, [False]*len(coef),
                                 4*ONE if root is None else root, False, False, sign)
            if root is None:
                self.assertLess(value,0)
            else:
                self.assertEqual(value,0)
                if original:
                    self.assertGreater(slope,0)
        self.assertEqual(cal.crossing(((1,0),)+((0,0),)*4, ((0,1,2,3,4),), False), 4*ONE)

    def test_flipping_regimes_and_reversing_project_sequence(self):
        labels = (False,True,False,False,False,True,False)
        coef = ((5,3),(0,0),(-7,-1),(8,-3),(2,-9),(0,0),(0,4))
        swapped = [p[::-1] for p in reversed(coef)]
        for group, tied in product((True, False),repeat=2):
            a = cal.partition(labels,group)
            b = cal.partition(labels[::-1],group)
            self.assertEqual(cal.crossing(coef,a,tied), cal.crossing(swapped,b,tied))
            for e,d in product(cal.RADII,(-1,1)):
                self.assertEqual(cal.endpoint(coef,a,tied,e,d)[0],
                                 cal.endpoint(swapped,b,tied,e,d)[0])

    def test_bad_radii_cohorts_and_proofs(self):
        for r in (True, 0.1, -1, HALF):
            with self.assertRaises(ValueError):
                cal.box(r)
        for groups in ((), ((0,0),), ((1,),), ((0,1),())):
            with self.assertRaises(ValueError):
                cal.endpoint([(1,0),(1,1)],groups,True,ONE,1)
        for scores in ((),(F(1),None),(True,),(-0.1,)):
            with self.assertRaises(ValueError):
                cal.allocation(scores,ONE)
        for x in (-1, F(3,2), 0.8, True):
            with self.assertRaises(ValueError):
                cal.Row("unit",False,1,((0,)*5,)*2).risk("hidden",x,F(0))


if __name__ == "__main__":
    unittest.main()
