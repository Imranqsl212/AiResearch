"""Synthetic fixtures only. No development or release outcomes are opened."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from ..binding import plan, switch
from . import analysis as a
from .render import markdown


def fixtures():
    cases = {}
    for i, c in enumerate(plan.development()):
        cases[c["id"]] = dict(c, owner="test/" + str(max(1, i)), same_shape=i != 1)
    waves = {}
    for name in a.WAVES:
        profile = name[-1]
        rows = []
        structured = name.startswith("pick")
        for trial in switch.make("dev") if structured else plan.make(plan.development()):
            m = trial["meta"]
            arm, flip, installed = m["arm"], m["flip"], m["start"]
            target = dict(keep=installed, change=1-installed, high=m["shown"], low=1-m["shown"],
                          mask=installed)[arm]
            choice = "AB"[target ^ flip]
            literal = m["values"][target]
            if structured:
                # One fixture always keeps, even when told to change.
                if profile == "m" and m["case"] == "D2":
                    choice = "AB"[installed ^ flip]
                answer = json.dumps(choice)
            elif profile == "m":
                answer = "mode = " + literal if arm not in ("low", "high") else "unavailable"
            elif profile == "t":
                answer = choice
            elif profile == "g":
                answer = "unavailable"
            else:
                answer = literal
            rows.append((trial, {"response": answer}))
        waves[name] = (dict(model=profile, manifest="test-" + profile, count=len(rows)), rows)
    return cases, waves


class Checks(unittest.TestCase):
    def test_typed_choice_and_bounded_rule(self):
        values = ["False", "1"]
        self.assertEqual(a.strict("0", values), -1)
        self.assertEqual(a.strict("False", values), 0)
        self.assertEqual(a.strict("1.0", values), -1)
        self.assertEqual(a.letter('"A"', 1), 1)
        self.assertEqual(a.letter("A", 1), -1)
        for text, index in [("A", 1), ("B", 0), ('"A"', -1), ("mode=1", 1),
                            ("sample(other=2,mode=False)", 0), ("other(mode=1)", -1),
                            ("'mode=False'", 0), ("mode=1\nmode=1", -1),
                            ("\x60\x60\x60python\n1\n\x60\x60\x60", 1)]:
            self.assertEqual(a.recover(text, values, 1, "sample", "mode"), index)

    def test_probability_weights(self):
        for start, shown in product((0, 1), repeat=2):
            for low, high, masked in product((-1, 0, 1), repeat=3):
                one = dict(keep=start, change=1-start, low=low, high=high, mask=masked)
                answers = {(flip, key): val for key, val in one.items() for flip in (0,1)}
                c = a.tally(start, shown, answers, answers)
                # One out of ten cards or nine out of ten cards favor the displayed program.
                truth = [shown] + [1-shown]*9 + [shown]*9 + [1-shown]
                for view, predictions in (("raw", [low]*10+[high]*10), ("masked", [masked]*20)):
                    for kind, target in (("preserve", start), ("repair", 1-start)):
                        expected = 2*sum(v == t == target for v,t in zip(predictions, truth))
                        self.assertEqual(c[view+"_"+kind], expected)
                self.assertEqual(c["reversal"], int(low == 1-shown and high == shown))

    def test_fixture_analysis_and_reversals(self):
        cases, waves = fixtures()
        report = a.process(cases, waves, 100)
        full = report["subsets"]["all"]
        self.assertEqual(len(full["profiles"]), 10)
        self.assertEqual(len(full["contrasts"]), 8)
        self.assertEqual(full["namespaces"], 3)
        self.assertEqual(report["subsets"]["singletons"]["n"], 2)
        self.assertEqual(full["profiles"]["strict_c"]["gain_pp"], 40)
        self.assertEqual(full["profiles"]["strict_c"]["counts"]["reversal"], 4)
        for direction in full["profiles"]["strict_c"]["directions"].values():
            self.assertEqual(direction, dict(orders=4, keep=4, change=4))
        self.assertEqual(full["profiles"]["recovered_m"]["gain_pp"], -50)
        self.assertEqual(full["profiles"]["strict_g"]["counts"]["collision"], 8)
        self.assertEqual(full["profiles"]["strict_g"]["counts"]["ceiling"], 8)
        self.assertFalse(full["profiles"]["strict_t"]["passes_75"])
        self.assertTrue(full["profiles"]["structured_m"]["passes_75"])
        self.assertEqual(full["contrasts"]["structured_m-minus-strict_m"]["all_four"]["gain"], 3)
        self.assertEqual(full["contrasts"]["structured_m-minus-recovered_m"]["all_four"]["loss"], 1)
        self.assertEqual(full["contrasts"]["structured_t-minus-recovered_t"]["all_four"]["both"], 4)
        self.assertEqual(report["uncertainty"]["recovered_t-minus-strict_t"]["all_four"]
                         ["namespace"]["percentiles"], [100, 100])
        self.assertEqual(len(report["uncertainty"]), 18)
        self.assertIn("−", markdown(report))
        self.assertEqual(json.loads(json.dumps(report))["subsets"], report["subsets"])

    def test_weighting_and_exclusion(self):
        cases, _ = fixtures()
        with patch.object(a, "OVERLAP", {"fixture0", "fixture2"}):
            ids = a.subsets(cases)
        self.assertEqual(ids["combined"], ["D3"])
        self.assertEqual(ids["no_overlap"], ["D1", "D3"])
        self.assertEqual(ids["singletons"], ["D2", "D3"])
        values = {"p1": 0, "p2": 0, "p3": 100}
        scheme = a.blocks({"a":["p1","p2"], "b":["p3"]}, 100)
        self.assertEqual(a.interval(values, scheme)["estimate"], 33.3333)
        self.assertEqual(a.interval(values, scheme, True)["estimate"], 50)
        self.assertEqual(a.interval(values, scheme)["leave_one_out"], [0, 100])
        self.assertEqual(a.interval(values, scheme)["percentiles"], [0, 100])

    def test_fail_closed_for_missing_or_unpaired_input(self):
        cases, waves = fixtures()
        for reason in ("missing", "different", "wrong_order", "truncated", "duplicate", "bad_ticket"):
            bad = deepcopy(waves)
            h, pairs = bad["pickrelease_t"]
            if reason == "missing":
                del bad["pickrelease_m"]
            elif reason == "different":
                h["manifest"] = "different"
            elif reason == "wrong_order":
                pairs.reverse()
            elif reason == "truncated":
                pairs.pop()
            elif reason == "duplicate":
                pairs[1] = pairs[0]
            elif reason == "bad_ticket":
                pairs[2][0]["prompt"] += "?"
            with self.assertRaises(ValueError, msg=reason):
                a.process(cases, bad, 40)

    def test_closed_scope(self):
        cases, waves = fixtures()
        matched = {k:waves[k] for k in a.CLOSED}
        report = a.process(cases, matched, 40, closed=True)
        self.assertEqual(len(report['subsets']['all']['contrasts']), 6)
        self.assertEqual(len(report['rows']), 6)
        with self.assertRaises(ValueError):
            a.process(cases, matched, 40)
        with self.assertRaises(ValueError):
            a.process(cases, waves, 40, closed=True)
        matched.pop('release_t')
        with self.assertRaises(ValueError):
            a.process(cases, matched, 40, closed=True)

    def test_skip_all_when_seals_absent(self):
        with TemporaryDirectory() as path, patch.object(plan, "RUNS", Path(path)), \
                patch.object(a, "finished") as log:
            with self.assertRaisesRegex(ValueError, "must be sealed"):
                a.load_release()
            log.assert_not_called()


if __name__ == "__main__":
    unittest.main()
