"""Frozen prompts only. Every response and outcome in this test is synthetic."""
from copy import deepcopy
from itertools import product
import json
from unittest import TestCase

from . import archive, decode, design, tally
from .archive import AuditError, ROOT


def response(x, side, *, tokens=111):
    return dict(finish="stop", response=json.dumps({"answer": x.labels[side]}), input_tokens=tokens,
                started_utc="2026-12-15T18:01:00+00:00", finished_utc="2026-12-15T18:01:01+00:00")


class CrossedTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = decode.fixtures(ROOT)
        cls.roster = archive.plan(ROOT, "crossed_t")
        cls.grid = design.crossing(cls.roster, cls.cases)

    def test_ideal_and_controls(self):
        ends = []
        for x in self.grid.problems:
            if x.view in design.TIES:
                side = x.producer if x.view == "short" else 1 - x.producer
            else:
                side = x.producer if x.active.bits.count("1") == 9 else 1 - x.producer
            ends.append(response(x, side, tokens=111 + int(x.view == "neutral" and x.start == 1)))
        out = tally.crossed_totals(self.grid, ends)
        raw = out["views"]["raw"]
        self.assertEqual((raw["policy_matches"], raw["expected_correct_tenths"]), (1024, 9216))
        self.assertEqual(raw["all_eight_correct"], 128)
        self.assertEqual(raw["conflict_active_1_to_9"]["net_toward_follow"], 256)
        self.assertEqual(raw["agreement_Iris_to_Opal"]["mode_changed"], 0)
        self.assertEqual(raw["active_rate_1_to_9"]["net_toward_follow"], 512)
        self.assertEqual(raw["other_rate_1_to_9"]["net_toward_follow"], 0)
        self.assertEqual(raw["labels_AB_to_BA"]["mode_changed"], 0)
        self.assertEqual(raw["labels_AB_to_BA"]["letter_changed"], 512)
        self.assertEqual(out["views"]["neutral"]["expected_correct_tenths"], 1280)
        self.assertEqual(out["views"]["short"]["policy_denominator"], 0)
        ctrl = out["presentation_pairs"]["short_to_neutral"]
        self.assertEqual((ctrl["mode_changed"], ctrl["mode_changed_equal_input_tokens"]), (256, 128))
        self.assertEqual(ctrl["input_token_delta"], {"0": 128, "1": 128})

    def test_fixed_runner_and_fixed_label(self):
        raw = [x for x in self.grid.problems if x.view == "raw"]
        iris = [tally.choice(x, response(x, x.producer ^ int(x.rates[0] == 1))) for x in raw]
        self.assertEqual(tally.total(iris)["policy_matches"], 768)
        self.assertEqual(tally.crossed_effects(iris)["conflict_active_1_to_9"]["net_toward_follow"], 0)
        fixed = [tally.choice(x, response(x, x.labels.index("A"))) for x in raw]
        self.assertEqual(tally.total(fixed)["policy_matches"], 512)
        self.assertEqual(tally.total(fixed)["expected_correct_tenths"], 5120)

    def test_all_binary_caller_tables(self):
        keys = [k for k in self.grid.index if k[0][:5] == design.LAYOUTS[0][:5]
                and k[0][-1] == "Iris" and k[1] == "raw"]
        cells = [self.grid.problems[self.grid.index[k]] for k in keys]
        self.assertEqual(len(cells), 8)
        best_blind = 0
        for values in product((0, 1), repeat=8):
            outcomes = [tally.Outcome(x, v, 20, "choice") for x, v in zip(cells, values)]
            stats = tally.crossed_effects(outcomes)
            self.assertTrue(stats["complete_action_identities_checked"])
            if len({(r.x.rates, r.value) for r in outcomes}) == 4:
                best_blind = max(best_blind, sum(r.match for r in outcomes))
        self.assertEqual(best_blind, 6)

    def test_all_partial_pair_bounds(self):
        x = self.grid.problems[0]
        for first, second in product((None, 0, 1), repeat=2):
            def outcome(v):
                return tally.Outcome(x, v, 10, "invalid" if v is None else "choice")
            observed = tally.switch([(outcome(first), outcome(second))])
            possible = [int(b == x.producer) - int(a == x.producer) for a, b in product((0, 1), repeat=2)
                        if first in (None, a) and second in (None, b)]
            self.assertEqual(observed["net_if_invalids_resolved_min_max"], [min(possible), max(possible)])
            if None in (first, second):
                self.assertEqual(observed["net_toward_follow"], 0)

    def test_invalid_and_duplicate_choices(self):
        x = self.grid.problems[0]
        for text in ('{"answer":"A","answer":"B"}', '{"answer":"B","x":true}', '{"answer":[]}',
                     '["A"]', '{"answer":"a"}', 'A'):
            self.assertIsNone(tally.choice(x, dict(response(x, 0), response=text)).value)
        bad = tally.choice(x, dict(response(x, 0), finish="length"))
        self.assertEqual(tally.total([bad])["expected_correct_tenths"], 0)

    def test_metadata_no_authority(self):
        original = self.roster.rows[0]
        fake = deepcopy(original)
        fake["meta"]["producer"] ^= 1
        x = decode.crossed(fake["prompt"], self.cases)
        self.assertEqual(x.producer, original["meta"]["producer"])
        with self.assertRaisesRegex(AuditError, "prompt/metadata mismatch"):
            design.metadata(archive.Plan(self.roster.header, [fake]), [x])
        with self.assertRaisesRegex(AuditError, "wrong exposed probability"):
            decode.crossed(original["prompt"].replace(": 1/10", ": 9/10"), self.cases)


class CycleTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cases = decode.fixtures(ROOT)
        prior = archive.plan(ROOT, "panel_t")
        cls.grid = design.balanced(ROOT, archive.plan(ROOT, "cycle_t"), prior, cases)
        cls.n_old = len(prior.rows)

    def test_independent_ceiling(self):
        words = design.cycle_words()
        self.assertEqual([design.adaptive_ceiling(words, k) for k in (0, 3, 4, 5)], [20, 28, 28, 40])
        self.assertEqual(self.grid.report["copies_by_arm"], {"current": 32, "flags": 32, "raw": 64})

    def test_context_boundary_and_exact_repeats(self):
        xs = self.grid.problems
        answers = [response(x, x.producer ^ int(x.n < 5)) for x in xs]
        for context, failures in zip(design.CONTEXTS, (12, 11)):
            for k in range(1, failures + 1):
                i = self.grid.index[context, f"cycle40-{k:02d}"]
                answers[i] = response(xs[i], 1 - xs[i].target)
        prior = [None] * self.n_old
        for i, j in self.grid.copies.items():
            prior[j] = dict(answers[i], started_utc="2026-12-15T17:59:59+00:00",
                            finished_utc="2026-12-15T18:00:01+00:00")
        first, second, third, fourth = list(self.grid.copies)[:4]
        answers[first]["response"] += " "
        answers[second] = response(xs[second], 1 - xs[second].target, tokens=110)
        answers[third]["finish"] = "length"
        answers[fourth]["response"] = prior[self.grid.copies[fourth]]["response"] = "{}"
        result = tally.cycle_totals(self.grid, answers, prior)
        self.assertEqual(result["contexts_above_28"], 15)
        self.assertEqual(result["balanced"]["policy_matches"], 640 - 23)
        self.assertEqual(result["balanced"]["expected_correct_tenths"], 640 * 6 - 23 * 2)
        repeats = result["repeats"]["overall"]
        self.assertEqual((repeats["pairs"], repeats["both_have_mode"], repeats["mode_changed"]), (128, 126, 1))
        self.assertEqual(repeats["invalid_delivery_pairs"], 2)
        self.assertEqual(repeats["byte_identical_reply"], 126)
        self.assertEqual(repeats["byte_and_finish_identical"], 125)
        self.assertEqual(repeats["equal_input_tokens"], 127)
        self.assertEqual(repeats["different_bishkek_dates_started_utc"], 128)
        self.assertEqual(repeats["different_bishkek_dates_finished_utc"], 0)
