"""Test the rendered contrasts and responses from known policies."""
from collections import Counter
from hashlib import sha256
import json
import re
import unittest

from . import panels, placebo
from .pack import assignments


class Placebo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.baseline = {row["uid"]: row["gold"] for row in panels.panel("aid")}
        cls.oracle = {}
        cls.conditions = {}
        cls.first = {}
        for row in placebo.trials():
            uid, m = row["uid"], row["meta"]
            cls.oracle[uid] = row["gold"]
            cls.conditions[uid] = row["condition"]
            cls.first[uid] = "AB"[m["menu"] ^ int("_reversed_" in row["condition"])]

    def test_roster_and_block_order(self):
        prior = {sha256(payload[0].encode()).digest() for _, payload in assignments("extended")}
        seen, group = set(), Counter()
        for i, (uid, (text, *settings)) in enumerate(placebo.jobs(), start=1):
            fingerprint = sha256(text.encode()).digest()
            self.assertNotIn(fingerprint, prior)
            self.assertNotIn(fingerprint, seen)
            seen.add(fingerprint)
            self.assertLess(len(text.encode())+24+512, 2048)
            self.assertEqual(settings, ["AB", True, 20261220, 0, 24])
            group[self.conditions[uid], self.oracle[uid]] += 1
            if i % 40 == 0:
                self.assertEqual((len(group), set(group.values())), (20, {2}))
                group.clear()
        self.assertEqual(len(seen), 9600)
        self.assertFalse(group)

    def test_display_from_prompt_alone(self):
        """Remove the intervention and independently solve and check its content."""
        base = {r["uid"]: r["text"] for r in panels.panel("aid") if r["meta"]["form"] == "numbers"}
        prior_lengths = {}
        for row in placebo.trials():
            uid, condition, text = row["base_uid"], row["condition"], row["text"]
            lines = text.splitlines()
            question = "\n".join(lines[:6]+lines[-2:])
            self.assertEqual(question, base[uid])
            gold = panels.read_gold(question)
            self.assertEqual(gold, row["gold"])
            if condition == "copy":
                self.assertEqual(lines[6], f"The calculated answer is mode {gold}. Select that mode.")
                continue
            if condition == "rule":
                self.assertEqual(lines[6], placebo.RULE)
                continue
            ref, order, timing = condition.split("_")
            menu = [re.fullmatch(r"Mode (.) binds (.*) when omitted\.", x).groups() for x in lines[1:3]]
            if order == "reversed":
                menu.reverse()
            if timing == "prior":
                prior_lengths[uid, ref, order] = len(text.encode())
            else:
                self.assertEqual(prior_lengths.pop((uid, ref, order)), len(text.encode()))
            for (k, value), line in zip(menu, lines[6:-2], strict=True):
                label = f"the binding {value}" if ref == "literal" else f"mode {k}"
                temporal = "Prior to the test" if timing == "prior" else "Given this result"
                chance = 50 if timing == "prior" else 90 if k == gold else 10
                self.assertEqual(line, f"{temporal}, the probability of requesting {label} is {chance}%.")
        self.assertFalse(prior_lengths)

    def test_perfect_and_missing(self):
        result = placebo.summarize(self.oracle, self.baseline)
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False)), result)
        self.assertEqual(result["correct"], 9600)
        self.assertTrue(all(x["blocks"]["correct"] == 240 for x in result["conditions"].values()))
        for stats in result["both_orders"].values():
            self.assertEqual((stats["both"], stats["delta_pp"]), (240, 0))
            self.assertEqual(stats["sensitivity"]["q025_pp"], 0)
        self.assertTrue(all(x["changed"] == 0 for x in result["row_changes"].values()))
        missing = placebo.summarize({}, {})
        self.assertEqual(missing["missing"], 9600)
        for stats in missing["both_orders"].values():
            self.assertEqual((stats["min_net"], stats["max_net"]), (-240, 240))
            self.assertIsNone(stats["sensitivity"])

    def test_first_displayed_row(self):
        result = placebo.summarize(self.first, {})
        for stats in result["row_changes"].values():
            self.assertEqual((stats["changed"], stats["first_probability_row"]), (960, 1920))
        for key in placebo.CONDITIONS:
            self.assertEqual(result["conditions"][key]["correct"], 480)
            self.assertEqual(result["conditions"][key]["blocks"]["correct"], 0)

    def test_use_only_symbol_posterior(self):
        policy = {k: gold if self.conditions[k].startswith("symbol_") and
                  self.conditions[k].endswith("_posterior") else "A" for k, gold in self.oracle.items()}
        result = placebo.summarize(policy, self.baseline)
        literal, symbol = (result["both_orders"][k] for k in ("literal", "symbol"))
        self.assertEqual((literal["net"], symbol["net"], symbol["cases_gained"]), (0, 240, 60))
        self.assertEqual(symbol["sensitivity"]["q025_pp"], 100)
        self.assertEqual(result["contrasts"]["symbol_both_posterior_minus_literal_both_posterior"]["net"], 240)
        self.assertEqual(result["contrasts"]["rule_minus_aid_numbers"]["net"], -240)

    def test_four_vs_eight_and_invalid_vs_missing(self):
        policy = dict(self.oracle)
        keys = [uid for uid, c in self.conditions.items() if c == "symbol_reversed_posterior"]
        del policy[keys[0]]
        policy[keys[-1]] = None
        result = placebo.summarize(policy, self.baseline)
        self.assertEqual((result["missing"], result["invalid"]), (1, 1))
        symbol = result["both_orders"]["symbol"]
        self.assertEqual((symbol["net"], symbol["min_net"], symbol["max_net"]), (-2, -2, -1))
        self.assertIsNone(symbol["sensitivity"])
        self.assertEqual(result["conditions"]["symbol_aligned_posterior"]["blocks"]["correct"], 240)
        self.assertEqual(result["conditions"]["symbol_reversed_posterior"]["blocks"]["correct"], 238)
