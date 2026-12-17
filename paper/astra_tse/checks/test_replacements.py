"""Adversarial checks of the targeted replacement calculation."""
from itertools import product
from unittest import TestCase

from ..analysis.replacements import compare, curve, margin
from .replacements import minimum_costs


def panel():
    return [dict(series="letters",case=f"Z{i}",project=str(i),mode_A=m,base="old",shown="new",
                 aligned="0",keep="K",change="S",high="K",low="K")
            for i in range(60) for m in ("old","new")]


class Replacements(TestCase):
    def test_all_four_unit_costs_against_exhaustive_subsets(self):
        for items in product(range(5),repeat=4):
            cheapest = [17]*5
            for used in product((0,1),repeat=4):
                cost = sum(x*b for x,b in zip(items,used))
                wins = sum(bool(b) or x==0 for x,b in zip(items,used))
                for k in range(wins+1):
                    cheapest[k] = min(cheapest[k],cost)
            self.assertEqual(curve(items,2,4)["path"],cheapest)
            self.assertEqual(minimum_costs(items),cheapest)

    def test_one_success_and_all_successes_differ(self):
        rows = panel()
        rows[0]["high"] = "S"
        table,stats = compare(rows)
        self.assertEqual(stats["sites"]["baseline"],0)
        self.assertEqual(stats["sites"]["path"][1],1)
        self.assertEqual(stats["sites"]["minimum"],119)
        self.assertEqual(table[-1]["cumulative"],119)

    def test_unusable_answers_are_correctable_but_never_free(self):
        rows = panel()
        for r in rows:
            r.update(high="X",low="X")
        _,stats = compare(rows)
        self.assertEqual(stats["sites"]["path"][1],4)
        self.assertEqual(stats["pairs"]["path"][1],2)
        self.assertEqual(stats["prompts"]["path"][1],1)
        self.assertEqual(stats["sites"]["minimum"],240)

    def test_passed_units_already_meet_smaller_targets(self):
        for n,want in ((0,0),(1,0),(2,0),(3,2),(4,6)):
            self.assertEqual(curve([4,0,2,0],n,4)["minimum"],want)

    def test_controls_have_individual_inclusive_thresholds(self):
        self.assertEqual(margin(120,90,120)["to_fail"],1)
        self.assertEqual(margin(89,120,120)["to_fail"],0)
        self.assertEqual(margin(91,91,120)["to_fail"],2)
        with self.assertRaisesRegex(ValueError,"margins"):
            margin(120,123,120)

    def test_wrong_denominator_or_cost(self):
        for args in (([0,1],3,2),([1,-1],1,2),([5],1,4)):
            with self.assertRaisesRegex(ValueError,"replacement parameters"):
                curve(*args)

    def test_no_mixed_series_or_duplicate_menus(self):
        for update in (dict(series="other"),dict(mode_A="new"),dict(shown="old"),dict(keep="O")):
            rows = panel()
            rows[0].update(update)
            with self.assertRaises(ValueError):
                compare(rows)
