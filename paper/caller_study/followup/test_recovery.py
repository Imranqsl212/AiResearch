"""Known-answer checks for response contracts and paired recovery counts."""
from collections import Counter
from itertools import permutations
import json
import unittest

from .gpu import body
from .panels import panel
from .recovery import BASE, LIMITS, SIZE, analyze, jobs


def result(reply, finish="stop"):
    return dict(reply=reply, finish=finish)


class Recovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = {r["text"]: r for r in panel("format")}
        cls.entries = list(jobs())
        cls.matched = []
        for uid, payload in cls.entries:
            arm = uid.split("-")[1]
            text = payload[0].rsplit("\n", 1)[0] + '\nReturn the requested mode as the JSON string "A" or "B".'
            cls.matched.append((uid, arm, cls.base[text]))

    def test_matched_design(self):
        self.assertEqual(len(self.entries), SIZE)
        self.assertEqual(len(set(k for k, _ in self.entries)), 5760)
        self.assertEqual(len(set(tuple(p) for _, p in self.entries)), 5760)
        self.assertEqual(set(p[0] for _, p in self.entries if p[-1] == 128), set(self.base))
        for (uid, payload), (key, arm, _) in zip(self.entries, self.matched, strict=True):
            self.assertEqual(uid, key)
            self.assertEqual(payload[1:], ["AB", False, 20261220, 0, LIMITS[arm]])
            self.assertNotIn("format", body("test", payload))
        order = Counter()
        for i in range(0, SIZE, 3):
            triplet = self.matched[i:i+3]
            self.assertEqual(len({row["uid"] for _, _, row in triplet}), 1)
            order[tuple(arm for _, arm, _ in triplet)] += 1
        self.assertEqual(order, {p: 320 for p in permutations(LIMITS)})

    def test_cap_recovery(self):
        # Even a syntactically complete response stopped on length earns zero.
        baseline = {r["uid"]: result(json.dumps(r["gold"]), "length") for r in self.base.values()}
        raw = {uid: result(r["gold"] if arm == "bare32" else json.dumps(r["gold"]))
               for uid, arm, r in self.matched}
        out = analyze(raw, baseline)
        self.assertEqual(json.loads(json.dumps(out, allow_nan=False)), out)
        self.assertEqual(out["arms"][BASE]["strict"]["valid"], 0)
        self.assertEqual(out["arms"][BASE]["either"]["correct"], 0)
        for arm in LIMITS:
            self.assertEqual(out["arms"][arm]["strict"]["correct"], 1920)
            self.assertEqual(out["arms"][arm]["strict"]["blocks"]["correct"], 360)
        cap = out["baseline_length_to_long128"]
        self.assertEqual((cap["n"], cap["stopped"], cap["strict"]["correct"]), (1920, 1920, 1920))
        pair = out["pairs"]["long128_minus_baseline24"]["strict"]
        self.assertEqual((pair["gained"], pair["blocks_gained"], pair["valid_gained"]), (1920, 360, 1920))
        self.assertEqual(pair["wrong_to_right"], 0)
        self.assertEqual(out["by_form"]["posterior"]["arms"]["json32"]["strict"]["blocks"]["n"], 120)
        self.assertNotIn("blocks", out["by_form"]["literal"]["arms"]["bare32"]["strict"])

    def test_contracts_and_wrong_choices(self):
        # One arm gives correct answers in the wrong format. Another chooses
        # the opposite literal with the requested syntax.
        raw = {}
        for uid, arm, r in self.matched:
            opposite = "A" if r["gold"] == "B" else "B"
            raw[uid] = result({"long128": r["gold"], "bare32": " " + r["gold"] + "\n",
                               "json32": json.dumps(opposite)}[arm])
        out = analyze(raw, {})
        self.assertEqual(out["arms"]["long128"]["strict"]["valid"], 0)
        self.assertEqual(out["arms"]["long128"]["either"]["correct"], 1920)
        self.assertEqual(out["arms"]["json32"]["strict"]["wrong"], 1920)
        pair = out["pairs"]["bare32_minus_json32"]["strict"]
        self.assertEqual((pair["valid_gained"], pair["both_valid"], pair["wrong_to_right"]), (0, 1920, 1920))
        self.assertEqual(pair["delta_pp"], 100)

    def test_no_prose_extraction_and_no_imputation(self):
        ids = [uid for uid, arm, _ in self.matched if arm == "long128"]
        invalid = ['A and B', 'I choose "A".', '"B"\n"A"', '["A"]', 'null', 'true', '0',
                   '{"mode":"A"}', 'Mode A', "a", "A.", "", None]
        bad = {uid: result(text) for uid, text in zip(ids, invalid)}
        bad[ids[-4]] = None
        bad[ids[-3]] = result("A", "length")
        bad[ids[-2]] = result('"A"', "error")
        bad[ids[-1]] = result(' "\\u0041"\n')
        out = analyze(bad, {})
        k = out["arms"]["long128"]
        self.assertEqual((k["missing"], k["transport"], k["length"], k["other"]),
                         (1920-len(bad), 1, 1, 1))
        self.assertEqual((k["strict"]["valid"], k["either"]["valid"]), (1, 1))
        self.assertEqual(out["arms"][BASE]["missing"], 1920)
        self.assertIsNone(out["arms"]["bare32"]["strict"]["valid_accuracy"])
        with self.assertRaisesRegex(ValueError, "Unknown recovery"):
            analyze({"wrong": None}, {})
        with self.assertRaisesRegex(ValueError, "Unknown baseline"):
            analyze({}, {"format-wrong": None})
