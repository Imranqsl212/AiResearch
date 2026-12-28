"""Adversarial cases for the supplementary forward calculation and ratio intervals."""
from collections import Counter
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import Client, PROFILES, grid
from forward import (ARMS, compare, forward, action, order, ratio, keyed, check_fields,
                     groups_from_roster)
from records import HERE
from resampling import (estimate, exact_interval, percentile, resamples, units)
from streams import Decision, VALID


def example(shared=False, mask=3):
    c = Client("P00","example","1","owner",{},{},"",[1,1 if shared else 0],
               ("check","check"),tuple((0,int(i<mask)) for i in range(8)),"","","")
    bank = {("main",p):{} for p in PROFILES}
    for t in grid(c.pid,shared):
        for p in PROFILES:
            # A rule that always follows the first probability row when visible
            # and otherwise always selects the first file.
            choice = int(t.first==1)
            bank["main",p][t] = Decision("example",1,t,"",state=VALID,choice=choice)
    return c,bank


class ForwardTests(unittest.TestCase):
    def test_forward_marginal_and_hidden(self):
        for shared,arm in product((False,True),ARMS):
            c,bank = example(shared)
            stats = forward(c,bank,arm)
            for p in ("panel","A","B","keep","switch","observe","opposite"):
                self.assertEqual(stats[p],dict(wrong=F(1,2),passed=1,false_pass=F(1,2),
                                              loss=F(3,16),joint=F(3,16)))
            self.assertEqual(stats["known_request"]["loss"],0)
            self.assertEqual(stats["rate_rule"]["loss"],F(3,16) if shared or arm=="hidden" else F(3,80))

    def test_check_distinguishes_exceptions(self):
        c,bank = example()
        x = replace(c,checks=("raises:KeyError","raises:ValueError"))
        self.assertEqual(compare(x,0,1),(1,0,0,3,0))
        for profile in forward(x,bank,"stated").values():
            self.assertEqual(profile["joint"],0)
            self.assertEqual(profile["false_pass"],0)
            self.assertEqual(profile["passed"],1-profile["wrong"])

    def test_shared_calibration_reduces_message_count(self):
        for shared,n in ((True,8),(False,16)):
            c,bank = example(shared)
            x = order(c,bank,"olmo")
            self.assertEqual((x["pairs"],x["first"],x["masked"],x["output_changes"],x["net10"]),
                             (n,n,n,3*n,0))

    def test_opposite_order_sign(self):
        c,bank = example()
        items = bank["main","olmo"]
        for task,d in items.items():
            if task.arm=="posterior" and task.rate==9 and task.obs==0:
                items[task] = replace(d,choice=1-d.choice)
        self.assertEqual(order(c,bank,"olmo")["net10"],-64)

    def test_no_sensitive_inputs(self):
        c,bank = example(True,mask=0)
        self.assertEqual(order(c,bank,"rnj")["masked"],0)
        result = forward(c,bank,"posterior")["rnj"]
        self.assertEqual(result["loss"],0)
        self.assertEqual(result["false_pass"],0)
        self.assertNotEqual(result["wrong"],0)

    def test_do_not_silently_change_population(self):
        c,bank = example()
        items = bank["main","olmo"]
        t = next(t for t in items if t.arm=="stated")
        items[t] = replace(items[t],state="unknown",choice=None)
        with self.assertRaises(ValueError):
            forward(c,bank,"stated")
        items[t] = replace(items[t],state=VALID,choice=True)
        with self.assertRaises(ValueError):
            action(bank,"olmo",t)

    def test_table_disagreement_rejected(self):
        with self.assertRaises(ValueError):
            keyed([dict(project="P02")]*2,"project")
        with self.assertRaises(ValueError):
            check_fields({"pct":"12.4532"},{"pct":12.4531},"pct")
        with self.assertRaises(ValueError):
            check_fields({"pct":""},{"pct":0},"undefined")


class IntervalTests(unittest.TestCase):
    def test_ratio_of_sums(self):
        # One selected project passes twice as often as the other.
        estimate1 = estimate([F(1,2),0],[F(1,2),1])
        self.assertEqual(estimate1["exact"],"1/3")
        self.assertEqual(estimate1["defined"],10000)
        self.assertNotEqual(estimate1["exact"],"1/2")

    def test_conditional_undefined(self):
        self.assertIsNone(ratio(0,0))
        self.assertEqual(estimate([0,0],[0,0])["defined"],0)
        r = estimate([0,1],[0,1])
        self.assertEqual(r["defined"],sum(any(y) for y in resamples(2)))
        self.assertGreater(r["defined"],0)
        self.assertLess(r["defined"],10000)
        self.assertEqual([r[k] for k in ("low_pct","estimate_pct","high_pct")],[100]*3)

    def test_distribution_matches_enumeration(self):
        v = [F(-1,4),F(1,3),0,F(1,3)]
        groups = ((0,2),(1,),(3,))
        actual = exact_interval(units(v,[1]*4,groups))
        ordinary = Counter()
        for draw in product(groups,repeat=len(groups)):
            selected = [v[i] for g in draw for i in g]
            ordinary[sum(selected)/len(selected)] += 1
        self.assertEqual(actual,ordinary)
        self.assertEqual(sum(actual.values()),27)
        self.assertEqual(estimate(v,groups=groups)["exact"],"5/48")

    def test_no_interpolation(self):
        dist = Counter({-2:250,0:9500,1:250})
        self.assertEqual((percentile(dist,1),percentile(dist,39)),(-2,0))

    def test_partitions(self):
        self.assertEqual(len(groups_from_roster(HERE/"results")),25)
        for groups in ((),((0,),),((0,1),(1,)),((0,1),())):
            with self.assertRaises(ValueError):
                units([0,0],[1,1],groups)


if __name__ == "__main__":
    unittest.main()
