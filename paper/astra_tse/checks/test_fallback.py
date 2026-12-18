"""Policy inputs, preservation and reversal controls."""
from itertools import product
from unittest import TestCase

from ..analysis.archive import Answer, Block, INVALID
from ..analysis.fallback import RULES, resolve, score
from ..analysis.pairs import ARMS


class FallbackTests(TestCase):
    def test_protect_observed_values(self):
        for rule, value, installed, shown in product(RULES, (0, 1), (0, 1), (0, 1)):
            self.assertEqual(resolve(rule, value, installed, shown), value)

    def test_no_preference_for_a_release(self):
        for rule, known, shown in product(RULES, (0, 1), (0, 1)):
            left = resolve(rule, INVALID, known, shown)
            right = resolve(rule, INVALID, 1-known, 1-shown)
            self.assertEqual(left+right, 1)

    def test_all_reject(self):
        for start, display in product((0,1), repeat=2):
            block = Block("test", "A", start, display, {}, {})
            for f, arm in product((0,1), ("keep","change","high","low","mask")):
                block.answers[f, arm] = Answer("x", -1, -1, "stop", 1, "test", 1)
            for policy in RULES:
                row = score(block, False, policy)
                self.assertEqual(row["mask_filled"], 2)
                self.assertEqual((row["masked_mass"], row["visible_mass"]), (20,20))
                for task in ARMS:
                    self.assertEqual((row[task+"_hits"], row[task+"_sites"]), (2,0))
                if policy == "keep":
                    self.assertEqual((row["keep"], row["change"]), (2,0))
                elif policy == "switch":
                    self.assertEqual((row["keep"], row["change"]), (0,2))
                else:
                    self.assertEqual((row["high"], row["low"]), (2,0))
