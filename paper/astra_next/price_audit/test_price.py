"""Frozen prompts and deliberately constructed inputs only."""
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import unittest

spec = spec_from_file_location("price_verifier", Path(__file__).with_name("audit.py"))
a = module_from_spec(spec)
spec.loader.exec_module(a)


def example(b, raw, count, r=0, c=0):
    return dict(raw=(b, raw, r), count=(b, count, c))


class Prices(unittest.TestCase):
    def test_public_prompts_with_synthetic_truthful_answers(self):
        plans, panels = a.design()
        sealed = {}
        for wave, (header, rows) in plans.items():
            items = []
            for trial in rows:
                m = trial["meta"]
                value = ""
                if m["view"] in a.VIEWS and m.get("mode", "one") == "one":
                    p_a = m["n"] if m["labels"][m["producer"]] == "A" else 10-m["n"]
                    value = str(p_a) if wave.startswith("forecast") else ("A" if p_a >= 5 else "B")
                end = dict(trial_id=trial["trial_id"], status="received", finish="stop",
                           response=json.dumps(dict(answer=value)))
                items.append((trial, end))
            sealed[wave] = header, items
        results = a.audit(sealed)
        for profile, result in results.items():
            self.assertEqual(len(panels[profile]), 200)
            self.assertEqual(result["matches"], 400)
            common = result["pooled"]["common"]
            self.assertEqual(common["brier"], dict(raw=F(91, 500), count=F(91, 500), oracle=F(91, 500)))
            self.assertEqual(common["equal"]["raw"]["strict"], [1000, 1000, 200, 400, F(3, 20)])
            self.assertEqual(common["equal"]["count"]["valid_disagree"], [0, 20, 20])
            self.assertEqual(result["balanced_common"]["curves"], common["curves"])
        sealed.pop("forecast_t")
        with self.assertRaisesRegex(ValueError, "four sealed"):
            a.audit(sealed)

    def test_schema_failures(self):
        for bad in ['{"answer":"1","answer":"1"}', '{"answer":1}', '{"answer":"11"}',
                    '{"answer":"1","other":""}', '[["answer","1"]]']:
            self.assertIsNone(a.answer(dict(finish="stop", response=bad), a.GRID))
        self.assertIsNone(a.answer(dict(finish="length", response='{"answer":"1"}'), a.GRID))

    def test_sign_changes_jumps_and_endpoints(self):
        result = a.analysis([example(4, 1, 5)])
        self.assertEqual(result["brier"], dict(raw=F(33, 100), count=F(1, 4), oracle=F(6, 25)))
        self.assertEqual(result["length"], dict(raw=F(1, 10), count=F(3, 10), tie=F(3, 5)))
        gap = result["curves"]["gap"]
        self.assertEqual((gap[8]+gap[9])/2, F(-1, 20))
        self.assertEqual(gap[9:11], [F(-1, 10), 0])
        self.assertEqual(a.curve([(4, 10)])[-2:], [F(3, 5), 0])
        self.assertEqual(a.curve([(4, 11)])[-1], F(3, 5))
        inside = a.analysis([example(3, 1, 5), example(4, 1, 5)])
        self.assertIn([F(7, 20), "tie", "raw"], inside["at_right"])

    def test_delivery_failures_and_ties(self):
        out = a.report([example(4, None, 5, 1, None)])
        self.assertEqual(out["common"], {"n": 0})
        self.assertEqual(out["fallback"]["brier"]["raw"], F(2, 5))
        self.assertEqual(out["own"]["raw"]["penalty"], 1)
        self.assertIsNone(out["own"]["raw"]["mean"])
        self.assertEqual(out["fallback"]["equal"]["raw"]["replay_disagree"], [1, 1])
        self.assertEqual(out["fallback"]["equal"]["count"]["replay_disagree"], [0, 1])
        rows = [(5, 5, 0), (5, 5, 1), (6, 6, 0), (1, None, 1), (4, 0, None)]
        self.assertEqual(a.agreement(rows)["valid_disagree"], [1, 1, 1])

    def test_unequal_common_support(self):
        a1, a2 = example(1, 1, 9), example(9, 9, 1)
        groups = {"a": a.report([a1, a1]), "b": a.report([a2, example(9, None, 1)])}
        balanced = a.equal_projects(groups)
        self.assertEqual(balanced["curves"], a.analysis([a1, a2])["curves"])
        self.assertNotEqual(balanced["curves"], a.analysis([a1, a1, a2])["curves"])
        with self.assertRaises(ValueError):
            a.analysis([{"raw": a1["raw"], "count": a2["count"]}])

    def test_every_grid_point(self):
        for b in a.RATES:
            for f in range(11):
                self.assertEqual(a.brier([(b, f)]), F(b*(10-b)+(b-f)**2, 100))
                for j, cost in enumerate(a.curve([(b, f)])[::2]):
                    oracle = a.curve([(b, b)])[2*j]
                    self.assertLessEqual(oracle, cost)


if __name__ == "__main__":
    unittest.main()
