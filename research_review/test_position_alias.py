"""SYNTHETIC DATA. Entirely fabricated schedules and abstract verdict assignments."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import position_alias as a
import contrast


class Schedule(unittest.TestCase):
    def test_81_policies_two_polarities_and_all_verdict_pairs(self):
        p = a.fake.p
        codes = ["a"*32, "b"*32]
        actual = p.order(codes)
        self.assertEqual(len(actual),16)
        orders = {}
        for left,right in zip(actual[::2],actual[1::2],strict=True):
            code,early,bits = left.split(".")
            other,late,other_bits = right.split(".")
            self.assertEqual((code,bits),(other,other_bits))
            self.assertEqual({early,late},{"withheld","shown"})
            if bits=="00":
                orders[code] = 1 if early=="withheld" else -1
        self.assertEqual(set(orders.values()),{-1,1})
        coefs = Counter()
        for rule in product((-1,0,1),repeat=4):
            k = a.sensitivity(rule)
            coefs[k] += 1
            raw = []
            for i,uid in enumerate(actual):
                first = "A" if uid[-1]=="0" else "B"
                raw.append((uid,"completed",a.answer(rule,first,i%2==0)))
            actions = p.decode(codes,raw)
            for code in codes:
                row = actions[code]
                self.assertEqual(row["withheld"].count("invalid"),row["shown"].count("invalid"))
                for prev,merged in product((0,1),repeat=2):
                    expected = k*orders[code]*(prev-merged)
                    bounds = contrast.bounds((prev,merged),row)[contrast.PRIMARY]
                    self.assertEqual(bounds,(expected,expected), (code,prev,merged,rule))
        self.assertEqual(set(coefs), {F(i,4) for i in range(-4,5)})
        self.assertEqual(sum(coefs.values()),81)

    def test_input_blind_switches_and_empty_contrast(self):
        fixed = a.fixture_row(a.STATIONARY)
        alt = a.fixture_row(a.ALTERNATING)
        for result in (fixed,alt):
            self.assertEqual(result["planned"],120)
            self.assertEqual(result["gain_pp"],"0")
            self.assertEqual(result["invalid_involved"]+result["unknown_decision"],0)
        self.assertEqual(fixed["switch"],0)
        self.assertEqual(alt["constant_in_both"],30)
        self.assertEqual(alt["switch"],120)
        self.assertEqual((alt["switch_help"],alt["switch_harm"]),(60,60))
        self.assertEqual(alt["old_check_missed"],120)

    def test_unchanged_rule_may_depend_on_first_letter(self):
        for x,y in product((-1,0,1),repeat=2):
            self.assertEqual(a.sensitivity((x,x,y,y)),0)
        self.assertEqual(a.sensitivity((1,-1,-1,1)),0)
        self.assertEqual(a.sensitivity((1,0,1,0)),F(1,2))

    def test_malformed_policy_and_counts(self):
        for bad in [(0,0,True), (-1,0,1), (1,30,1), (1.0,0,0)]:
            with self.assertRaises(ValueError):
                a.assignment_counts(*bad)
        for bad in [(0,0,0,False), (1,), (-1,-1,1,2)]:
            with self.assertRaises(ValueError):
                a.sensitivity(bad)
        self.assertIsNone(a.summary((0,0,0)))


class Allocations(unittest.TestCase):
    def test_direct_allocations_through_ten_repositories(self):
        for n in range(1,11):
            for plus in range(n+1):
                for minus in range(n-plus+1):
                    equal=n-plus-minus
                    verdict=[1]*plus+[-1]*minus+[0]*equal
                    observed=Counter()
                    for first in combinations(range(n),(n+1)//2):
                        observed[sum(x if i in first else -x for i,x in enumerate(verdict))]+=1
                    self.assertEqual(observed,a.assignment_counts(plus,minus,equal))

    def test_all_5455_nonempty_compositions(self):
        # Independent moments of a sum from simple random sampling without replacement.
        checked=0
        for n in range(1,31):
            m=(n+1)//2
            for plus in range(n+1):
                for minus in range(n-plus+1):
                    d=plus-minus
                    row=a.summary((plus,minus,n-plus-minus))
                    self.assertEqual(row["allocations"],comb(n,m))
                    self.assertEqual(F(row["mean_pp"]),F(100*(2*m-n)*d,n*n))
                    var=F(0)
                    if n>1:
                        var=F(40000*m*(n-m),n**3*(n-1))*(plus+minus-F(d*d,n))
                    self.assertEqual(F(row["variance_pp2"]),var)
                    checked+=1
        self.assertEqual(checked,comb(33,3)-1)

    def test_illustrative_numbers(self):
        r=a.summary((15,0,15))
        self.assertEqual((r["minimum_pp"],r["maximum_pp"]),("-50","50"))
        self.assertEqual((r["zero"],r["magnitude_ge_10pp"],r["allocations"]),
                         (0,72299070,155117520))
        self.assertEqual(a.summary((5,0,0))["minimum_pp"],"20")
        self.assertEqual(a.summary((15,15,0))["maximum_pp"],"100")
        self.assertEqual(a.summary((30,0,0))["zero"],155117520)

    def test_written_design_examples(self):
        body = (a.HERE/"DESIGN_HARDENING.md").read_text(encoding="utf8")
        block = body.split("## Could a service that ignores the issue", 1)[1]
        published = [line for line in block.splitlines() if line.startswith("| ")][1:]
        expected = []
        for counts in a.EXAMPLES[1:]:
            out = a.summary(counts)
            lo,hi = (int(out[k]) for k in ("minimum_pp","maximum_pp"))
            value = f"{lo:+d} only" if lo==hi else f"{lo:d} to {hi:+d}"
            limits = "0 only" if lo==hi==0 else value.replace("-","−")
            expected.append(f"| {' / '.join(map(str,counts))} | {limits} | "
                            f"{out['allocations']:,} | {out['magnitude_ge_10pp']:,} |")
        self.assertEqual(published,expected)
        row=a.summary((15,0,15))
        self.assertIn(f"{100*row['magnitude_ge_10pp']/row['allocations']:.2f}%",block)


if __name__=="__main__":
    unittest.main()
