"""Synthetic checks. No replay data or model code is loaded."""
from itertools import combinations_with_replacement, permutations, product
from pathlib import Path
import unittest
from unittest.mock import patch

from . import study


def direct(h):
    # Enumerate the ten equally weighted requirements per delivery.
    p = r = 0
    for w, y in zip((1, 4, 5, 6, 9), h, strict=True):
        for card in range(10):
            p += card < w and y == "S"
            r += card >= w and y == "D"
    return p, r, p + r


def roster():
    rows = []
    for mode, (uid, s, p), (view, n, reply) in product(study.MODES, study.CONTEXTS, study.ARMS):
        grade = reply
        if view == "raw":
            grade = p if n >= 5 else 1 - p
        elif view == "count":
            grade = s if n > 5 else 1 - s
        elif view == "posterior" and mode != "edit":
            grade = s
        rows.append(dict(mode=mode, uid=uid, start=s, producer=p, view=view, n=n,
                         confirmation=reply, valid=view != "masked", joint=grade))
    return rows


class AlignmentTests(unittest.TestCase):
    def test_all_orders_and_all_mixes(self):
        for history in product("SD-", repeat=5):
            h = "".join(history)
            possibilities = [direct(order) for order in permutations(h)]
            result = study.compare([h], "S")
            self.assertEqual(tuple(result["observed"].values()), direct(h))
            for key, op in (("upper", max), ("lower", min)):
                corner = tuple(op(values) for values in zip(*possibilities))
                self.assertIn(corner, possibilities)
                self.assertEqual(tuple(result[key].values()), corner)
            for i, key in enumerate(("preservation", "repair", "success")):
                self.assertEqual(result["equal"][key] * 120, sum(row[i] for row in possibilities))
                self.assertEqual(result["change"][key], result["mix"][key] + result["alignment"][key])

    def test_less_frequent_retention_higher_preservation(self):
        a = study.compare(["DD-SS"] * 2, "SD")
        self.assertEqual(a["delivered"], {"S": 4, "D": 4, "neither": 2})
        self.assertEqual(a["observed"], study.mass(30, 30))
        self.assertEqual(a["lower"], study.mass(10, 10))
        self.assertEqual(a["mix"], study.mass(-5, -5))
        self.assertEqual(a["alignment"], study.mass(10, 10))
        self.assertTrue(a["over_masked"]["observed"]["both_strict"])
        self.assertFalse(a["over_masked"]["equal"]["pareto"])
        b = study.compare(["SS-DD"] * 2, "SD")
        self.assertTrue(b["over_masked"]["possible"]["both_strict"])
        self.assertFalse(b["over_masked"]["observed"]["pareto"])

    def test_no_cross_context_moves_or_spurious_strict_gains(self):
        a = study.compare(["SSSSS", "DDDDD"], "SD")
        self.assertEqual(a["lower"], a["upper"])
        self.assertEqual(a["change"], study.mass(0, 0))
        self.assertFalse(a["over_masked"]["possible"]["pareto"])
        b = study.compare(["SSSSS", "DDDDD"], "S-")
        self.assertEqual(b["over_masked"]["guaranteed"], dict(pareto=True, both_strict=False))

    def test_pareto_for_every_two_context_mix(self):
        support = {"".join(h): {direct(order)[:2] for order in permutations(h)}
                   for h in combinations_with_replacement("SD-", 5)}
        for a, b in combinations_with_replacement(support, 2):
            points = {(p + q, r + s) for (p, r), (q, s) in product(support[a], support[b])}
            for mask in ("SS", "SD", "S-", "DD", "D-", "--"):
                x, y = 25 * mask.count("S"), 25 * mask.count("D")
                flags = study.compare([a, b], mask)["over_masked"]
                for name, op in (("possible", any), ("guaranteed", all)):
                    self.assertEqual(flags[name]["pareto"],
                                     op(p >= x and r >= y and (p, r) != (x, y) for p, r in points))
                    self.assertEqual(flags[name]["both_strict"], op(p > x and r > y for p, r in points))

    def test_full_design_and_guard(self):
        rows = roster()
        data = study.report(dict(g=rows, t=rows[::-1]))
        self.assertEqual(data["profiles"]["g"], data["profiles"]["t"])
        for mode, record in data["profiles"]["t"].items():
            self.assertEqual(record["masked"]["observed"], study.mass(1000, 0))
            self.assertEqual(record["masked"]["delivered"]["S"], 40)
            self.assertEqual(record["raw"]["observed"], study.mass(700, 700))
            self.assertEqual(record["count"]["observed"], study.mass(400, 600))
            self.assertEqual(record["count"]["alignment"], study.mass(0, 0))
            expected = study.mass(0, 0) if mode == "edit" else study.mass(1000, 0)
            self.assertEqual(record["posterior"]["observed"], expected)

    def test_incomplete_duplicate_or_missing_profile(self):
        rows = roster()
        with self.assertRaises(ValueError):
            study.report(dict(t=rows))
        for bad in (rows[:-1], rows + rows[:1], [rows[1], *rows[1:]]):
            with self.assertRaises(ValueError):
                study.profile(bad)

    def test_both_seals_before_replay(self):
        for profile in ("t", "g"):
            def only_one(path):
                return path.parent.name == f"transfer_{profile}" and path.name == "seal.json"
            with patch.object(Path, "is_file", only_one), self.assertRaisesRegex(ValueError, "both transfer seals"):
                study.sealed_report()


if __name__ == "__main__":
    unittest.main()
