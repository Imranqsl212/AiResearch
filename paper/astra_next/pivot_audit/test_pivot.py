"""Synthetic actions and public prompts only. Never load service events."""
from fractions import Fraction as F
from functools import cache
import json
from pathlib import Path
import sys
import unittest

if __package__:
    from . import design as d, scored as s
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import design as d
    import scored as s


def fixture(wave, panel):
    rows, blocks, _ = panel
    by_id = {i.trial: i for i in s.items(blocks)}
    pairs = []
    for row in rows:
        item = by_id[row["trial_id"]]
        # Artificial g picks the exact optimum. Artificial t uses only eight fields.
        answer = item.target if wave.endswith("_g") else item.x.shortcut
        pairs.append((row, dict(trial_id=item.trial, status="received", finish="stop",
                               response=json.dumps(dict(answer=item.x.labels[answer])))))
    return dict(wave=wave, count=len(pairs), plan_sha256=d.PINS[wave]), pairs


class TestPivots(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = d.load()
        cls.samples = {k: fixture(k, v) for k, v in cls.data.items()}

    def test_observable_caps(self):
        for k, (_, _, audit) in self.data.items():
            self.assertEqual(audit["bins"], 76)
            self.assertEqual(audit["eight"], audit["upper"])
            if k.startswith("priors"):
                self.assertEqual((audit["upper"], audit["mixed"], audit["perfect"]), (460, 4, 110))
            else:
                self.assertEqual((audit["upper"], audit["mixed"], audit["perfect"]), (720, 36, 0))
                self.assertEqual((audit["two"], audit["two_plus_length"]), (720, 912))
                self.assertEqual(audit["edits"], {k: 480 for k in (*d.AXES, "rename")})

    def test_fact_likelihoods_and_costs(self):
        for it in s.items(self.data["priors_g"][1]):
            x = it.x
            if x.matches == 9 and x.k == 5 and min(x.prior0, 100-x.prior0) == 20:
                target_p = F(9, 13) if x.rule == "D" else F(7, 19)
                self.assertEqual(x.risks()[x.producer], 1-target_p)
        for it in s.items(self.data["pivot_g"][1]):
            x = it.x
            if x.matches == 6 and x.regression == 2:
                keep = F(14, 23) if x.producer == x.start else F(7, 9)
                self.assertEqual(x.risks()[x.start], keep)
                self.assertEqual(x.risks()[1-x.start], 2*(1-keep))

    def test_independent_tree_recursion(self):
        self.assertEqual([len(d.trees(k)) for k in range(4)], [2, 8, 62, 256])

        @cache
        def rec(mask, actions, depth):
            best = min((actions & mask).bit_count(), (mask & ~actions).bit_count())
            if depth:
                for axis in range(3):
                    split = sum(1 << j for j, p in enumerate(d.CORNERS) if p[axis]) & mask
                    best = min(best, rec(split, actions, depth-1) + rec(mask ^ split, actions, depth-1))
            return best

        for valid in (255, 62, 0):
            for acts in range(256):
                self.assertEqual(d.distance(acts, valid), rec(valid, acts, 2))

    def test_four_wave_summary(self):
        result = s.audit(self.samples)
        old, new = result["priors_t"]["total"], result["pivot_g"]
        self.assertEqual((old["correct"], old["perfect"]), (460, 110))
        self.assertEqual(new["total"]["perfect"], 60)
        self.assertEqual(new["total"]["perfect_cubes"], 120)
        self.assertEqual(new["total"]["above_six"], 120)
        self.assertEqual(new["total"]["min_errors"], 240)
        self.assertEqual(new["edges"]["all/producer/flip"]["both"], 240)
        self.assertEqual(new["edges"]["all/history/stable"]["same"], 240)
        self.assertEqual(new["edges"]["all/rename/stable"]["same"], 480)
        self.assertEqual({k: v["correct"] for k, v in new["baselines"].items()},
                         dict(keep=480, A=480, B=480, producer=480, sign=720, C=720, eight=720))
        restricted = result["pivot_t"]
        self.assertEqual(restricted["total"]["min_errors"], 0)
        self.assertEqual(restricted["arms"]["constant"]["correct"], 480)
        self.assertEqual(restricted["arms"]["responsive"]["correct"], 240)
        with self.assertRaisesRegex(ValueError, "four sealed"):
            s.audit({"pivot_g": self.samples["pivot_g"]})

    def test_prefix_and_invalid(self):
        panel = self.data["pivot_g"]
        _, pairs = self.samples["pivot_g"]
        self.assertEqual(s.prefix(panel, [])[1]["perfect_range"], [0, 60])
        self.assertEqual(s.prefix(panel, pairs[:96])[1]["perfect_range"], [6, 60])
        row, end = pairs[0]
        observed = [(row, dict(end, finish="length"))] + pairs[1:96]
        self.assertEqual(s.prefix(panel, observed)[1]["perfect_range"], [5, 59])
        with self.assertRaisesRegex(ValueError, "order"):
            s.prefix(panel, [pairs[1]])
        for invalid in ('{"answer":"A","answer":"B"}', '{"answer":"C"}',
                        '{"answer":true}', '[["answer","B"]]'):
            self.assertIsNone(s.parse(dict(end, response=invalid), "AB"))

    def test_tamper_controls(self):
        rows = self.data["priors_g"][0]
        row = rows[0]
        with self.assertRaisesRegex(ValueError, "metadata"):
            d.panel([dict(row, meta=dict(row["meta"], producer=1-row["meta"]["producer"]))],
                    "g", d.cases())
        with self.assertRaisesRegex(ValueError, "nonidentifying"):
            d.decode(d.re.sub(r"(?m)^Today's exact output .+$",
                              "Today's exact output (JSON) = [987654321]", row["prompt"]), d.cases())
        with self.assertRaisesRegex(ValueError, "byte count"):
            d.edits("costs 2.", "costs 18.", "arm")


if __name__ == "__main__":
    unittest.main()
