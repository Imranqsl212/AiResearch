"""Worked examples, boundary conditions and falsification checks."""

from fractions import Fraction as F
from itertools import product
import json
import unittest
from xml.etree import ElementTree

from . import figure
from .core import Editor, crossed, deck_rates, frontier, grade, mix, observe, predictive, replies, score
from .geometry import DECK, enumerate_frontiers, hull
from .reference import EDITORS, OUTPUT, budget, contrasts, render


class EvidenceTests(unittest.TestCase):
    def test_priors_and_impossible_events(self):
        self.assertEqual(observe(F(1, 5), F(3, 5), "A"), (F(11, 25), F(3, 11)))
        self.assertEqual(observe(0, 1, "A"), (0, None))
        self.assertEqual(observe(1, 0, "A"), (0, None))
        for z in "AB":
            self.assertEqual(observe(F(3, 4), F(1, 2), z), (F(1, 2), F(3, 4)))
            self.assertEqual(observe(F(1, 2), 0, z)[1], int(z == "B"))
            self.assertEqual(observe(F(1, 2), 1, z)[1], int(z == "A"))

    def test_informative_start(self):
        # The installation and runner are conditionally independent given the target.
        _, p = observe(F(1, 5), F(4, 5), "A")
        self.assertEqual(p, F(1, 2))
        self.assertEqual(observe(p, F(3, 5), "A")[1], F(3, 5))

    def test_counterbalanced_roles(self):
        data = contrasts()
        for label in ("majority", "high_regression", "known", "unknown", "skeptical",
                      "stale", "observational"):
            a, b = (data[label + "_" + z] for z in "AB")
            self.assertEqual(a["posterior_a"] + b["posterior_a"], 1)
            self.assertEqual(a["mass"], b["mass"])
            self.assertNotEqual(a["choose"], b["choose"])
        self.assertEqual(data["majority_A"]["choose"], "B")
        self.assertEqual(data["high_regression_A"]["choose"], "A")
        for z, owner in product("AB", repeat=2):
            row = data[f"producer_{z}_owner_{owner}"]
            self.assertEqual(row["posterior_a"], data["observational_" + z]["posterior_a"])
            self.assertEqual(row["choose"], owner)

    def test_known_and_sampled_records(self):
        self.assertEqual(deck_rates(4, 6), tuple(F(i, 10) for i in range(4, 9)))
        self.assertEqual(deck_rates(9, 10), (F(9, 10),))
        self.assertEqual(predictive(9, 10, 5, 5), F(7, 10))
        self.assertEqual(predictive(9, 10, retained=F(1, 4)), F(7, 12))
        self.assertEqual(predictive(0, 0, 3, 2), F(3, 5))
        self.assertEqual(predictive(7, 10, retained=0, reset=0), 0)

    def test_malformed_evidence(self):
        for args in ((0, -1), (2, 1), (1, 1, 0), (1, F(3, 2)), (True, 1)):
            self.assertRaises(ValueError, deck_rates, *args)
        for args in ((0, 3, 0), (2, 1), (1, 1, 3, 0), (0, 1, 1, 1, 2)):
            self.assertRaises(ValueError, predictive, *args)
        for args in ((0.5, 1, "A"), (0, 2, "B"), (-1, 0, "A"), (1, 0, "C")):
            self.assertRaises(ValueError, observe, *args)


class ActionTests(unittest.TestCase):
    def test_fallback_and_fee_reversals(self):
        actual = {}
        for k, editor in EDITORS.items():
            plan = editor.solve(F(2, 5), F(23, 100), replies(F(4, 5)))
            actual[k] = (editor.threshold, plan.immediate, plan.optimal, plan.ask)
        self.assertEqual(actual, {
            "menu": (F(1, 2), "EDIT", "ASK", F(31, 100)),
            "strict": (F(1, 3), "KEEP", "ASK", F(59, 100)),
            "fallback": (F(5, 12), "EDIT", "EDIT", F(293, 500)),
            "fallback_fee": (F(1, 3), "KEEP", "KEEP", F(319, 500)),
        })

    def test_rejection_alone_can_cancel(self):
        editor = Editor(other=F(1, 10), rejected=F(9, 10), fallback=True)
        self.assertEqual(editor.threshold, Editor().threshold)
        self.assertEqual(editor.solve(F(1, 2), 0, replies()).value, F(1, 20))
        self.assertEqual(Editor(other=0, rejected=1, fallback=True).threshold, 0)

    def test_silence_can_inform(self):
        signal = ((1, 0), (0, 0), (0, 1))
        plan = Editor().solve(F(1, 2), F(2, 5), signal)
        self.assertEqual(plan.continuation, ("KEEP", None, "EDIT"))
        self.assertEqual(plan.value, F(1, 2))
        self.assertEqual(plan.optimal, "ASK")
        self.assertEqual(Editor().solve(F(1, 2), 0, replies(1, F(1, 2))).value, 0)
        self.assertEqual(Editor().solve(F(1, 2), 0, replies(1, 0)).value, F(1, 2))

    def test_perfect_information_bound(self):
        signals = (replies(F(3, 4), F(4, 5)), ((1, 0), (0, 1)), ((F(2, 3), 0), (F(1, 3), 1)))
        for editor, i, channel in product(EDITORS.values(), range(11), signals):
            w = F(i, 10)
            value = editor.solve(w, 0, channel).value
            self.assertGreaterEqual(value, 0)
            self.assertLessEqual(value, editor.solve(w, 0, replies()).value)

    def test_ties_and_zeroes(self):
        for costs in ({"regression": 0}, {"miss": 0}, {"overhead": 1}):
            editor = Editor(**costs)
            self.assertIsNone(editor.ask_band(0))
            self.assertEqual(editor.solve(F(1, 2), 0, replies()).value, 0)
        self.assertEqual(Editor().solve(F(1, 2), F(1, 2), replies()).optimal, "KEEP")
        self.assertIsNone(Editor().ask_band(F(1, 2)))
        self.assertIsNone(Editor().ask_band(0, availability=0))
        self.assertEqual(EDITORS["fallback"].ask_band(F(1, 5), F(4, 5)), (F(5, 14), F(1, 2)))
        for w in (F(5, 14), F(1, 2)):
            plan = EDITORS["fallback"].solve(w, F(1, 5), replies(F(4, 5)))
            self.assertNotEqual(plan.optimal, "ASK")

    def test_matched_budget(self):
        menu = budget(EDITORS["menu"])
        self.assertEqual(menu["optimal"], F(53, 250))
        self.assertEqual(menu["matched"], F(69, 250))
        self.assertEqual(budget(EDITORS["fallback"])["ask_at"], [F(2, 5)])
        for editor in EDITORS.values():
            row = budget(editor)
            self.assertLessEqual(row["optimal"], min(row[k] for k in ("never", "always", "matched")))

    def test_bad_editors_and_channels(self):
        for kw in (dict(rejected=1), dict(other=-1), dict(same=0.2), dict(miss=-1),
                   dict(fallback=1)):
            self.assertRaises(ValueError, Editor, **kw)
        for signal in ((), ((1, 0),), ((2, 0), (-1, 1)), ((1, 1), (0, 1))):
            self.assertRaises(ValueError, Editor().solve, 0, 0, signal)
        self.assertRaises(ValueError, Editor().solve, 0, -1, replies())


class DeploymentTests(unittest.TestCase):
    def test_unobserved_behaviors(self):
        self.assertEqual(grade(False, False), "neither")
        self.assertEqual(grade(False, True), "B")
        self.assertRaises(ValueError, grade, True, True)
        self.assertRaises(ValueError, grade, False, None)
        self.assertRaises(ValueError, score, 0, "A", None)
        row = score(F(2, 5), "B", "neither")
        self.assertEqual((row.loss, row.oracle), (1, F(2, 5)))
        self.assertEqual((row.selection_low, row.selection_high), (0, F(1, 5)))
        self.assertEqual(row.execution_bounds, (F(2, 5), F(3, 5)))
        tied = score(F(1, 2), "B", "neither")
        self.assertEqual(tied.execution_bounds, (F(1, 2), F(1, 2)))

    def test_strict_versus_deployed(self):
        for result in ("neither", "rejected"):
            self.assertEqual(score(F(2, 5), "B", result).success, 0)
        row = score(F(2, 5), "B", "rejected", fallback=True)
        self.assertEqual((row.rejected, row.success, row.repair), (1, F(2, 5), 0))
        self.assertEqual((row.selection_low, row.selection_high), (F(1, 5), F(1, 5)))
        self.assertEqual(row.execution_bounds, (0, 0))
        self.assertEqual(score(F(2, 5), "B", "neither", fallback=True).success, 0)

    def test_unequal_producer_masses(self):
        row = crossed(F(1, 5), F(3, 5), "A", {"A": "A", "B": "B"})
        self.assertEqual((row.preservation, row.repair, row.success), (F(3, 5),) * 3)
        self.assertEqual((row.working, row.preserved, row.repaired), (F(1, 5), F(3, 25), F(12, 25)))
        equal_weight = (F(3, 11) + F(6, 7)) / 2
        self.assertNotEqual(row.success, equal_weight)
        self.assertIsNone(crossed(0, 1, "A", {"A": None, "B": "B"}).preservation)
        self.assertIsNone(crossed(0, 1, "B", {"A": None, "B": "B"}).repair)
        self.assertRaises(ValueError, crossed, 0, 1, "A", {"A": "B", "B": "B"})
        self.assertRaises(ValueError, crossed, 0, 1, "A", {"B": "B"})

    def test_mix_before_division(self):
        x = score(F(1, 4), "A", "A")
        y = score(F(3, 4), "A", "B")
        row = mix([(F(1, 2), x), (F(1, 2), y)])
        self.assertEqual((row.working, row.preservation, row.repair), (F(1, 2), F(1, 4), F(1, 4)))
        self.assertRaises(ValueError, mix, [(F(1, 3), x), (F(1, 3), y)])
        self.assertRaises(ValueError, mix, [])


class FrontierTests(unittest.TestCase):
    def test_sharp_support(self):
        self.assertEqual(frontier(1, 1), F(6, 5))
        self.assertEqual(frontier(1, 1, four=True), F(16, 15))
        self.assertEqual(frontier(11, 9, four=True), F(169, 15))
        self.assertEqual(frontier(9, 11, four=True), F(169, 15))
        self.assertEqual(frontier(2, 3, four=True), 3)
        self.assertEqual(frontier(0, 0, four=True), 0)
        self.assertRaises(ValueError, frontier, -1, 1)
        p, f = F(22, 25), F(9, 50)
        self.assertLess(p + f, frontier(1, 1, four=True))
        self.assertEqual(3 * p + 2 * f, frontier(3, 2))
        self.assertGreater(11 * p + 9 * f, frontier(11, 9, four=True))

    def test_deterministic_tradeoffs(self):
        data = enumerate_frontiers()
        self.assertEqual((data["attaining_all"], data["projections"]), (30, 210))
        self.assertEqual(hull(data["full"]), ((150, 0), (90, 90), (0, 150)))
        self.assertIn((132, 27), data["full"])
        for k in ("fixed", "adaptive"):
            self.assertEqual(len(data[k]), 31)
            self.assertEqual(hull(data[k]), ((150, 0), (134, 24), (125, 35),
                                             (35, 125), (24, 134), (0, 150)))
        self.assertNotIn((120, 40), data["fixed"])
        self.assertIn((120, 40), data["adaptive"])

    def test_adaptive_witness(self):
        # In this context preserving the start follows the producer.
        rows = json.loads(DECK.read_bytes())["decks"]["quad60"]
        p = r = 0
        for row in rows:
            bits = row["bits"]
            last = 3 if bits[:3] == "100" else 9
            if (bits[:3] + bits[last]).count("1") >= 2:
                p += bits.count("1")
            else:
                r += bits.count("0")
        self.assertEqual((p, r), (240, 80))

    def test_saved_reference(self):
        self.assertEqual(OUTPUT.read_bytes(), render())

    def test_saved_figure(self):
        payload = figure.render()
        self.assertEqual(figure.OUTPUT.read_bytes(), payload)
        svg = ElementTree.fromstring(payload)
        self.assertTrue(svg.tag.endswith("}svg"))
        self.assertEqual(len(svg.findall(".//{*}circle")), 5)


if __name__ == "__main__":
    unittest.main()
