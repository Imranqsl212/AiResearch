"""Exact checks of information value, randomized substitution and subset counts."""
from fractions import Fraction as F
from itertools import combinations, product
import json
import unittest

from .gate import Menu, mass
from .study import HERE
from .threshold import budget


class Questions(unittest.TestCase):
    def test_standard_example(self):
        menu = Menu("A", F(3, 5), F(4, 5), F(1, 5))
        d = menu.compare(1, 1)
        self.assertEqual(d["matched"]["orders"], F(12, 25))
        self.assertEqual(mass(d["observed"]["loss"]), 320)
        self.assertEqual(mass(d["matched"]["loss"]), 504)
        self.assertEqual(mass(d["matched"]["saved"]), -184)
        self.assertEqual(mass(menu.compare(0, 1)["matched"]["saved"]), 8)
        self.assertEqual(mass(menu.compare(0, 0)["matched"]["saved"]), 200)

    def test_boundaries(self):
        for b, a, p, d in product([0, F(1, 4), F(1, 2), F(3, 4), 1], repeat=4):
            offered = Menu("A", b, a, F(9, 20)).compare(p, d)
            self.assertEqual(offered["matched"]["orders"], b * a)
            self.assertEqual(offered["matched"]["saved"], F(9, 20) - a*b*(1-b)*(p+d))
            if a == 1:
                self.assertEqual(offered["offer"]["changed"], 0)
            if p == d == 1:
                for value in offered.values():
                    self.assertEqual(value["saved"], value["floor"])

    def test_equality_preserves_selector(self):
        for name in ("selective", "offer"):
            self.assertIsNone(Menu("A", F(1, 2), F(4, 5), F(2, 5)).replace(name))
        self.assertEqual(Menu("A", F(1, 2), F(4, 5), F(41, 100)).replace("offer"), F(2, 5))
        self.assertEqual(Menu("A", F(1, 10), F(4, 5), F(1, 5)).replace("selective"), F(2, 25))

    def test_no_information(self):
        for action in ("A", "L"):
            rate = F(0) if action == "A" else F(4, 5)
            for ticket in ((0, 0), (0, 1), (1, 1)):
                policy = Menu(action, F(3, 5), rate, F(1, 5)).compare(*ticket)
                for name, x in policy.items():
                    if name != "observed":
                        self.assertEqual(x["saved"], F(1, 5))
                        self.assertEqual(x["orders"], 0)

    def test_directs_untouched(self):
        for action in "KS?":
            results = Menu(action, F(9, 10), F(4, 5), F(9, 20)).compare(0, 1)
            self.assertTrue(all(x == results["observed"] for x in results.values()))

    def test_reject_invalid(self):
        for fields in [("X", 1, 1, 1), ("A", F(9, 8), 1, 1), ("L", 1, 1, 0), ("A", .2, 1, 1)]:
            with self.assertRaises(ValueError):
                Menu(*fields)
        with self.assertRaises(ValueError):
            mass(F(1, 3))

    def test_reused_tickets(self):
        w = [0, 8, 5, 3, 5, 1]
        out = budget(dict(enumerate(w)), -8)
        for k, row in enumerate(out["subsets"]):
            values = [sum(q)-8 for q in combinations(w, k)]
            self.assertEqual(row["tie"], values.count(0))
            self.assertEqual(row["positive"], sum(i > 0 for i in values))
        self.assertEqual(out["possible"], 2)
        self.assertEqual(out["assured"], 4)
        self.assertIsNone(budget({1: 8, 2: 0}, -8)["possible"])

    def test_standard_signs(self):
        data = json.loads((HERE/"results.json").read_bytes())
        for all_cases in data["profiles"].values():
            for key, sign in (("selection", -1), ("implementation", 1)):
                z = all_cases["standard"][key]
                self.assertEqual(len(z["by_project"]), 10)
                self.assertTrue(all(sign*x["results"]["matched"]["saved"] > 0
                                    for x in z["by_project"].values()))
                savings = z["points_saved"]["matched"]
                self.assertGreater(sign*F(savings["equal_owner"]), 0)
                self.assertEqual(len(savings["omit_owner"]), 9)
                self.assertTrue(all(sign*F(v) > 0 for v in savings["omit_owner"].values()))

    def test_reported_table(self):
        panels = json.loads((HERE/"results.json").read_bytes())["profiles"]
        thresholds = json.loads((HERE/"threshold.json").read_bytes())["profiles"]
        content = (HERE/"README.md").read_text()
        for name, label in (("t", "Qwen3"), ("g", "Granite")):
            for key, stage in (("selection", "perfect"), ("implementation", "delivered")):
                z = panels[name]["standard"][key]
                obs = z["results"]["observed"]
                other = z["results"]["matched"]
                e = 10 * z["n"]
                net = f'{-other["saved"]/e:+.3f}'.replace("-", "−")
                self.assertIn(f'| {label}, {stage} | {(obs["kept"]-other["kept"])/e:.3f} | '
                              f'{(obs["repaired"]-other["repaired"])/e:.3f} | {obs["fee"]/e:.3f} | {net} |',
                              content)
            cert = thresholds[name]
            first = cert["subsets"][cert["possible"]]
            self.assertIn(f'| {label} | {cert["possible"]} / 20 | {first["positive"]:,} / {first["total"]:,} | '
                          f'{cert["assured"]} / 20 |', content)
            self.assertIn(cert["indifference"], content)
