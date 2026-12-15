"""Tests for the finite counterexample, prospective game and replay failures."""
from copy import deepcopy
from fractions import Fraction
import json
import re
from unittest import TestCase
from unittest.mock import patch

from ..identification.score import adaptive
from ..panel_score import observations
from .construct import LOOKUP, PAIRS, flips, verify
from .fit import BITS, N, REPEATED, exact_fit, fitter
from .search import optimize
from .study import HERE, collect, distances, precision, raw_bounds
from .verify import check_game, draws, lower


class Counterexample(TestCase):
    def test_all_prefixes_and_disagreement(self):
        stats = verify()
        self.assertEqual(stats["projections"], 175)
        self.assertEqual(stats["anchor_patterns"], 16)
        self.assertEqual(stats["flip_patterns"], {"0000": 4, "0011": 20, "0110": 20,
                                                "1010": 4, "1100": 12})
        for j, (i, k) in enumerate(PAIRS):
            values = {}
            for x in BITS:
                key = x[:2] + x[i-1] + x[k-1]
                bit = flips(x)[j]
                self.assertEqual(values.setdefault(key, bit), bit)
        self.assertEqual({i for i, x in enumerate(BITS) if not any(flips(x))}, set(REPEATED))

    def test_flip_error_detected(self):
        with patch.dict(LOOKUP, {"00": ("1111",)*4}):
            with self.assertRaises(ValueError):
                verify()

    def test_sensitivity_scope(self):
        self.assertAlmostEqual(precision(64)["discordance_upper"], .045729702)
        self.assertAlmostEqual(raw_bounds()["overall_upper_given_zero"], .469715313)
        self.assertEqual(raw_bounds()["certain_repeat_agreement_numerator"], 448)
        self.assertLess(precision(224)["flip_upper"], precision(64)["flip_upper"])

    def test_zero_and_boundary(self):
        self.assertIsNone(draws(Fraction(0), 20))
        self.assertEqual(draws(Fraction(19, 20), 20), 1)
        self.assertEqual(draws(Fraction(1, 21), 20), 62)
        self.assertEqual(draws(Fraction(1, 15), 20), 44)
        self.assertEqual(draws(Fraction(1, 15), 40), 54)
        self.assertEqual(draws(Fraction(1, 21), 40), 76)

    def test_printed_draw_lists(self):
        note = (HERE/"README.md").read_text()
        schedules = re.findall(r"Draw among ([0-9, and]+)\.", note)
        self.assertEqual(len(schedules), 2)
        certs = json.loads((HERE/"certificates.json").read_bytes())
        for s, (k, name) in zip(schedules, (("g", "C35/00"), ("t", "C35/01")), strict=True):
            rows = list(map(int, re.findall(r"[0-9]+", s)))
            weights = certs[k][name]["rows"]
            self.assertEqual(set(weights), {0, 1})
            self.assertEqual(rows, [i+1 for i, w in enumerate(weights) if w])

    def test_weighted_oracles(self):
        labels = sum(1 << i for i, row in enumerate(BITS) if row.count("1") == 6)
        fit = fitter(labels)
        self.assertEqual(fit([1]*N)[0], 20)
        self.assertEqual(lower(labels, [1]*N), 20)
        for weights in ([int(i in REPEATED) for i in range(N)], [(i*13) % 11 for i in range(N)]):
            cost, changed = fit(weights)
            self.assertEqual(cost, lower(labels, weights))
            self.assertTrue(exact_fit(labels ^ changed))
        self.assertIsNone(optimize(0))


class Game(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = observations("g")
        cls.labels, cls.counts = collect(cls.rows)
        cls.y = cls.labels["code", "C35/00"]
        cls.game = json.loads((HERE/"certificates.json").read_bytes())["g"]["C35/00"]

    def test_sealed_rows_and_corruption(self):
        self.assertEqual(self.counts, dict(code=64, flags=64, map=64, tie=32))
        rows = deepcopy(self.rows)
        next(r for r in rows if r["arm"] == "repeat-raw")["answer"] = "bad"
        with self.assertRaisesRegex(ValueError, "repeat answers"):
            collect(rows)

    def test_lock_consequences(self):
        self.assertEqual(distances(self.y)[0], [2, 2, 2, 2])
        self.assertEqual(distances(self.labels["code", "C35/11"])[0], [6, 8, 2, 2])

    def test_ordinary_solver_agrees_on_every_witness_for_selected_granite(self):
        self.assertEqual(check_game(self.y, self.game), Fraction(1, 21))
        for weight, errors in self.game["trees"]:
            alt = [bool(self.y >> i & 1) ^ (i+1 in errors) for i in range(N)]
            self.assertEqual(adaptive(BITS, alt)["errors"][4], 0)

    def test_reject_bad_weights_and_fake_tree(self):
        game = deepcopy(self.game)
        game["rows"][0] += 1
        with self.assertRaisesRegex(ValueError, "audit mass"):
            check_game(self.y, game)
        game = deepcopy(self.game)
        game["trees"][0][1] = []
        with self.assertRaisesRegex(ValueError, "infeasible"):
            check_game(self.y, game)
        game = deepcopy(self.game)
        game["trees"][0] = game["trees"][1]
        with self.assertRaisesRegex(ValueError, "responder"):
            check_game(self.y, game)

    def test_regeneration(self):
        label = self.labels["code", "C35/01"]
        self.assertEqual(check_game(label, optimize(label)), Fraction(1, 24))
