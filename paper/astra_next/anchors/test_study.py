"""Exhaustive small missing-response checks and invariants of the public roster."""
import unittest
from itertools import product

from .study import (analyze, archive, bounds, joint, make_grid,
                    C1, C9, O1, O9, region, counts, extreme)


class Algebra(unittest.TestCase):
    def test_any_pattern(self):
        for pattern in product((0, 1, None), repeat=4):
            states = dict(zip((C1, C9, O1, O9), pattern))
            observed = {k: v for k, v in states.items() if v is not None}
            domain = [(x,) if x is not None else (0, 1) for x in pattern]
            actual = {b-a+c-d for a, b, c, d in product(*domain)}
            self.assertEqual(actual, set(range(extreme(observed, False), extreme(observed, True)+1)))

    def test_budget_and_joint_cost(self):
        # Two unknowns and two possible disagreements, with both coefficient signs.
        a = []
        for cell, status in product((C1, C9), ("same_text", "absent")):
            y = {C1: 0, C9: 1, O1: 0, O9: 1}
            if status == "absent":
                del y[cell]
            a.append(dict(agrees=(cell == C1), y=y, status={cell: status}))
        s = region(a)
        oracle = {}
        for bits in product(range(2), repeat=4):
            d = z = spent = 0
            for r, claim in zip(a, bits):
                c, = r["status"]
                spent += int(c in r["y"] and claim != r["y"][c])
                delivery = dict(r["y"], **{c: claim})
                term = delivery[C9]-delivery[C1]+delivery[O1]-delivery[O9]
                d += term
                z += term if r["agrees"] else -term
            oracle[d, z] = min(oracle.get((d, z), 10), spent)
        for d, z in product(range(-10, 11), repeat=2):
            self.assertEqual(joint(s["layers"], d, z), oracle.get((d, z)))
        for b in range(3):
            x, y = zip(*[p for p, c in oracle.items() if c <= b])
            self.assertEqual(bounds(s["follow"], b), [min(x), max(x)])
            self.assertEqual(bounds(s["correct"], b), [min(y), max(y)])
        with self.assertRaises(ValueError):
            bounds(s["correct"], -1)

    def test_partial_and_unseen(self):
        histories = [("toy", i) for i in range(2)]
        g = {(h, s, p): {} for h, s, p in product(histories, "AB", "AB")}
        for key in g:
            if key[0] == histories[1] or key[1] == "A":
                g[key] = {C9: 1, C1: 0, O1: 0, O9: int(key[0] == histories[1])}
        self.assertEqual(counts(g, "equal_history")["lo"], 4)
        self.assertEqual(counts(g, "union")["denominator"], 6)
        self.assertEqual(counts(g, "factorial")["lo"], -2)
        self.assertEqual(counts(g, "factorial")["hi"], 6)


class Actual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report, cls.rows = analyze()

    def test_counterexample(self):
        for k, result in self.report.items():
            case = result["neutral"]["all"]
            low, high = case["copy"], case["invert"]
            for f in ("follow", "follow_current"):
                self.assertEqual(low[f], high[f])
            for f in ("preserve", "repair", "preserve_current", "repair_current"):
                self.assertLess(low[f], 0)
                self.assertGreater(high[f], 0)
                self.assertEqual(high[f]-low[f], 26)
            if k != "Luna_low":
                self.assertEqual(low["falling"]+high["falling"], 0)
                self.assertGreater(result["sensitivity"][58]["follow"][0], 0)
                for name, alt in result["neutral"].items():
                    if name.startswith("omit_"):
                        self.assertGreater(bounds(alt["adjusted"]["follow"], 58)[0], 0)
            self.assertLess(result["grid"]["factorial"]["lo"], 0)

    def test_middle_assumption(self):
        for k, result in self.report.items():
            row = result["monotonicity"]["both"]
            if k.startswith("Sol"):
                self.assertEqual(row["repair"]["correct_current"], [-2, -2])
            else:
                self.assertGreater(row["incompatible"], 0)

    def test_visible_replacement(self):
        for k in self.report:
            data = [r for r in self.rows if r["profile"] == k]
            for c, n in ((C1, 56), (C9, 54)):
                different = [r for r in data if r["status"][c] != "original"]
                self.assertEqual(len(different), n)
                self.assertEqual(sum(x["status"][c] == "absent" for x in different), 26)
                self.assertTrue(all((c == C1) == r["agrees"] for r in different))
                self.assertEqual(len({r["prompts"][c] for r in data}), 128)

    def test_corrupt_rejected(self):
        panel = archive()
        groups = next(iter(panel.values()))
        groups[O9][1]["producer"] = groups[O9][0]["producer"]
        groups[O9][1]["start"] = groups[O9][0]["start"]
        with self.assertRaises(ValueError):
            make_grid(panel, "Sol_high")
