"""Known policies for the crossed presentation, aid and format rosters."""
import json
import unittest

from .panels import SIZES, panel, read_gold
from .panel_results import summarize


class FollowupPanels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.oracle = {}
        cls.constant = {}
        cls.first_row = {}
        cls.literal = [[], []]
        cls.posterior = []
        cls.numbers = []
        cls.free = []
        for name in SIZES:
            for x in panel(name):
                uid, m = x["uid"], x["meta"]
                cls.oracle[uid] = read_gold(x["text"])
                cls.constant[uid] = m["alphabet"][0]
                cls.first_row[uid] = m["alphabet"][m["menu"]]
                if name == "format":
                    cls.free.append(uid)
                if name == "aid":
                    if m["form"] == "literal":
                        cls.literal[m["target"]].append(uid)
                    if m["strength"] == 9:
                        if m["form"] == "posterior":
                            cls.posterior.append(uid)
                        if m["form"] == "numbers":
                            cls.numbers.append(uid)

    def test_rosters(self):
        self.assertEqual(len(self.oracle), 16320)
        self.assertEqual(list(map(len, self.literal)), [240, 240])
        texts = {}
        decks = {}
        for name in SIZES:
            for row in panel(name):
                m, text = row["meta"], row["text"]
                if name == "format":
                    self.assertEqual(texts[text], (row["gold"], row["labels"]))
                    self.assertFalse(row["constrained"])
                if name == "aid":
                    self.assertTrue(row["constrained"])
                    texts[text] = row["gold"], row["labels"]
                    if m["form"] == "cards" and m["strength"] == 6:
                        decks.setdefault(row["case"], {})[m["rate"]] = m["cards"]
        self.assertEqual(len(decks), 60)
        for deck in decks.values():
            a, b = deck[4], deck[6]
            self.assertEqual((a[:3], a[-3:]), (b[:3], b[-3:]))
            self.assertEqual(sum(x != y for x, y in zip(a, b)), 2)

    def test_perfect(self):
        out = summarize(self.oracle)
        self.assertEqual(json.loads(json.dumps(out, allow_nan=False)), out)
        for k, n in SIZES.items():
            self.assertEqual((out[k]["valid"], out[k]["correct"]), (n, n))
        self.assertEqual(out["order"]["blocks"]["correct"], 1920)
        for factor, row in out["order"]["factors"].items():
            self.assertEqual((row["consistent"], row["both_correct"]), (3840, 3840))
            self.assertEqual(row["physical_changed"], 3840 if factor in ("rate", "shown") else 0)
            expected = 3840 if factor in ("rate", "shown", "flip") else 0
            self.assertEqual(row["symbol_index_changed"], expected)
        p = out["primary"]
        self.assertTrue(p["complete"] and p["control_pass"])
        self.assertEqual((p["both"], p["gained"], p["lost"], p["neither"]), (240, 0, 0, 0))
        self.assertEqual((p["sensitivity"]["q025_pp"], p["sensitivity"]["q975_pp"]), (0, 0))
        self.assertEqual(out["aid"]["by_strength"]["6"]["cards"]["blocks"]["correct"], 240)
        self.assertEqual(out["format"]["by_strength"]["9"]["posterior"]["blocks"]["correct"], 120)
        self.assertEqual(out["format_pairs"]["both"], 1920)

    def test_constant_symbol(self):
        out = summarize(self.constant)
        self.assertFalse(out["primary"]["control_pass"])
        self.assertEqual(out["primary"]["neither"], 240)
        self.assertEqual(out["order"]["blocks"]["correct"], 0)
        self.assertEqual(out["order"]["correct"], 3840)
        factors = out["order"]["factors"]
        self.assertEqual(factors["flip"]["physical_changed"], 3840)
        self.assertEqual(factors["flip"]["symbol_index_changed"], 0)
        self.assertEqual(factors["menu"]["physical_changed"], 0)
        self.assertEqual(factors["rate"]["consistent"], 0)
        self.assertEqual(out["order"]["policy_matches"]["canonical_first"], 7680)

    def test_row_order_and_aid_only(self):
        replies = dict(self.first_row)
        replies.update({uid: self.oracle[uid] for uid in self.posterior})
        for margin in self.literal:
            # Set exactly 180 correct replies in each margin.
            for i, uid in enumerate(margin):
                replies[uid] = self.oracle[uid] if i < 180 else None
        out = summarize(replies)
        self.assertEqual(out["order"]["factors"]["menu"]["physical_changed"], 3840)
        self.assertEqual(out["order"]["policy_matches"]["first_row"], 7680)
        p = out["primary"]
        self.assertTrue(p["control_pass"])
        self.assertEqual((p["gained"], p["net"], p["cases_gained"]), (240, 240, 60))
        self.assertTrue(all(r["net"] == 4 for r in p["by_case"]))
        self.assertEqual(p["sensitivity"]["namespaces"], 54)
        for key in ("equal_namespace_pp", "deletion_min_pp", "deletion_max_pp", "q025_pp", "q975_pp"):
            self.assertEqual(p["sensitivity"][key], 100)

    def test_mixed_unstarted_and_invalid(self):
        replies = dict(self.oracle)
        # An observed invalid fixes one failure. The missing item in the
        # other arm might turn into a success. Remaining blocks all pass.
        replies[self.posterior[0]] = None
        del replies[self.numbers[-1]]
        for uid in self.literal[1][:61]:
            replies[uid] = None
        for uid in self.free[:3]:
            replies[uid] = "AB"
        out = summarize(replies)
        p = out["primary"]
        self.assertFalse(p["control_pass"] or p["control_possible"] or p["complete"])
        self.assertEqual((p["both"], p["gained"], p["lost"], p["neither"]), (238, 1, 1, 0))
        self.assertEqual((p["cases_gained"], p["cases_lost"], p["cases_equal"]), (1, 1, 58))
        self.assertEqual((p["both_valid"], p["net"], p["min_net"], p["max_net"]), (238, 0, -1, 0))
        self.assertIsNone(p["sensitivity"])
        forms = out["aid"]["by_strength"]["9"]
        self.assertEqual(forms["numbers"]["blocks"]["missing"], 1)
        self.assertEqual(forms["posterior"]["blocks"]["invalid"], 1)
        self.assertEqual(out["format"]["invalid"], 3)
        # The first malformed posterior is also invalid with the schema.
        self.assertEqual(out["format_pairs"]["neither"], 1)
        self.assertEqual(out["format_pairs"]["lost"], 2)

    def test_missing(self):
        out = summarize({})
        for k, n in SIZES.items():
            self.assertEqual((out[k]["attempted"], out[k]["invalid"], out[k]["missing"]), (0, 0, n))
            self.assertIsNone(out[k]["valid_accuracy_pct"])
        p = out["primary"]
        self.assertFalse(p["complete"] or p["control_pass"])
        self.assertTrue(p["control_possible"])
        self.assertEqual((p["min_net"], p["max_net"]), (-240, 240))
        self.assertIsNone(p["valid_delta_pp"])
        self.assertEqual(out["order"]["factors"]["flip"]["consistent"], 0)
