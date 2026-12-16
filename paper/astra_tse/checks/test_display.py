"""Failure cases for allocation and triple comparisons, independent of the data."""
from itertools import product
from unittest import TestCase

from ..analysis.display import allocate, contrast, masked, RESPONSES
from .display import comparison, mask_summary


def sites():
    return [dict(case=str(i), project="test"+str(i), block=str(i), base=b, shown=d)
            for i,(group,b,d) in enumerate(product(range(15), ("old","new"), ("new","old")),1)]


def panel(keep,change):
    out = []
    for state in allocate(sites()).values():
        for m in ("new","old"):
            y = keep if state["aligned"] else change
            out.append({**state,"mode_A":m,"test":y})
    return out


class Display(TestCase):
    def test_duplicate_positions(self):
        records = sites()
        records[3]["block"] = records[0]["block"]
        with self.assertRaisesRegex(ValueError,"repeated site"):
            allocate(records)

    def test_unbalanced_with_correct_margins(self):
        records = sites()
        a,b = records[0],records[5]
        a["shown"],b["shown"] = b["shown"],a["shown"]
        with self.assertRaisesRegex(ValueError,"unbalanced"):
            allocate(records)

    def test_copy_ignore_or_invert(self):
        for a,b,value,hits in (("K","S",60,120),("K","K",0,60),("S","K",-60,0),
                               ("S","S",0,60),("X","X",0,0),("K","X",60,60)):
            with self.subTest(a=a,b=b):
                rows = panel(a,b)
                r = contrast(rows,"test")
                self.assertEqual((r["keep_difference"],r["follow"]),(value,hits))
                self.assertEqual((r["delete_min"],r["delete_max"]),(value*14//15,)*2)
                for item in rows:
                    item["group"] = str(item["group"])
                self.assertEqual(r,comparison(rows,"test"))

    def test_two_labels_do_not_make_two_site_pairs(self):
        rows = panel("K","S")
        for x in rows:
            if x["mode_A"]=="old":
                x["test"]="S" if x["test"]=="K" else "K"
        values = contrast(rows,"test")
        self.assertEqual((values["zero"],values["positive"],values["negative"]),(30,0,0))
        with self.assertRaisesRegex(ValueError,"balance"):
            contrast(rows[:-1],"test")

    def test_all_mask_and_invalid_combinations(self):
        for h,l,m,a in product(RESPONSES,RESPONSES,RESPONSES,(0,1)):
            with self.subTest(h=h,l=l,m=m,a=a):
                unit = dict(high=h, low=l, mask=m, aligned=a,
                            base="old", shown="old" if a else "new")
                rows = [unit]*120
                out = masked(rows)
                self.assertEqual(out,mask_summary(rows))
                self.assertEqual(out["incomplete"],120*int("X" in (h,l,m)))

    def test_double_change_cancels_without_implying_invariance(self):
        twice = [dict(high="K",low="K",mask="S",aligned=1)]*120
        r = masked(twice)
        self.assertEqual((r["twice"],r["unchanged"]),(120,0))
        self.assertEqual((r["better"],r["worse"],r["tenths"]),(120,120,0))

    def test_same_visible_choice_can_hide_lost_coverage(self):
        repeated = [dict(high="X",low="X",mask="S",aligned=0)]*120
        r = masked(repeated)
        self.assertEqual((r["incomplete"],r["twice"],r["unchanged"]),(120,0,0))
        self.assertEqual((r["better"],r["worse"],r["tenths"]),(0,240,-1200))
