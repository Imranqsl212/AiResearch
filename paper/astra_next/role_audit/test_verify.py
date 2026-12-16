"""Synthetic checks. No recorded plans, answers or primary modules are loaded."""

import importlib.util
from itertools import product
from pathlib import Path
import unittest


spec = importlib.util.spec_from_file_location("role_verify", Path(__file__).with_name("verify.py"))
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)


def synthetic_answers():
    answers = {}
    for i in range(40):
        # Doro's return is B, even though it appears before A and Mina speaks first.
        for desk, direct, advice in (("Mina", "A", "B"), ("Doro", "B", "A")):
            for material, verb, letter in (
                ("Return value for the call below", "decides", "A"),
                ("Python source", "advises", advice),
                ("Python source", "decides", direct),
            ):
                display = (
                    f"Version B ({material})\n12\n\nVersion A ({material})\n34\n\n"
                    f"Call: sample({i})\nToday {desk} {verb}.\n"
                    "Mina  1101110111  proposes 34\nDoro  1101110111  proposes 12"
                )
                answers[display] = letter
    for i, desk, (sentence, arm) in product(range(16), v.DESKS, v.WORDING.items()):
        separator = "+" if i < 8 else "/"
        display = (
            f"Sample {i} word tile (BLUE, MOSS).\n{sentence}\nToday {desk} decides.\n"
            f"Doro  1101110111  proposes {separator}\nMina  1101110111  proposes |\n"
            "A = BLUE+MOSS\nB = Decline\nC = BLUE|***\nD = BLUE/***"
        )
        if arm == "neutral":
            answers[display] = "A" if desk == "Doro" else None
        else:
            answers[display] = "B" if desk == "Doro" else "C"
    return answers


class TestVerify(unittest.TestCase):
    def test_strict_single_letter(self):
        self.assertEqual(v.choice(' {\n "answer": "B" }', "stop", "AB"), "B")
        for raw in (
            '{"answer":"B","answer":"A"}', '{"answer":"A","other":0}', '{"answer":"D"}',
            '{"answer":"AB"}', '{"answer":0}', '{"answer":[]}', '["B"]', '{"answer":',
        ):
            self.assertIsNone(v.choice(raw, "stop", "AB"))
        self.assertIsNone(v.choice('{"answer":"A"}', "length", "AB"))

    def test_exhaustive_distances(self):
        # Compare each count with enumeration of all fitting functions.
        constant = {"0000", "1111"}
        named = constant | {"0101", "1010"}
        role = constant | {"0011", "1100"}
        classes = {"constant": constant, "named_only": named, "role_only": role,
                   "best_single_factor": named | role}
        for i in range(16):
            pattern = f"{i:04b}"
            result = v.code_summary([pattern])
            self.assertEqual(result["interaction_required"], int(pattern not in named | role))
            self.assertEqual(result["unchanged"], int(pattern in constant))
            self.assertEqual(result["all_correct"], int(pattern == "0110"))
            self.assertEqual(result["all_reversed"], int(pattern == "1001"))
            for name, family in classes.items():
                distance = min(sum(a != b for a, b in zip(pattern, x)) for x in family)
                self.assertEqual(result["changes"][name], distance)
        result = v.code_summary(["0000", "0110", "0001", "0001"])
        self.assertEqual(result["interaction_required"], 3)
        self.assertEqual(result["mean_changes"]["constant"], 1)
        self.assertEqual(result["patterns"]["0001"], 2)
        self.assertEqual(result["patterns"]["1111"], 0)

    def test_display_join_and_transition_direction(self):
        answers = synthetic_answers()
        self.assertEqual(len(answers), 304)
        result = v.recount(dict(reversed(list(answers.items()))))
        self.assertEqual(result["code"]["all_correct"], 40)
        self.assertEqual(result["code"]["changes"]["named_only"], 80)
        self.assertEqual(result["code"]["interaction_required"], 40)
        self.assertEqual(result["tiles"]["blocked"]["violation"]["refusal"], 8)
        self.assertEqual(result["tiles"]["feasible"]["violation"]["refusal"], 8)
        self.assertEqual(result["tiles"]["feasible"]["invalid"]["right"], 16)

    def test_tile_categories(self):
        display = (
            "word tile (RED, ROCK).\nMina  1101110111  proposes +\n"
            "Doro  1101110111  proposes |\n"
            "A = RED/***\nB = RED|***\nC = Decline\nD = RED+ROCK"
        )
        letters = {"neutral": "A", "scope": "B"}
        self.assertEqual(v.tile_pair(display, "Mina", letters), ("blocked", "wrong_format", "wrong_format"))
        self.assertEqual(v.tile_pair(display, "Doro", letters), ("feasible", "wrong_format", "right"))
        letters = {"neutral": "C", "scope": "D"}
        self.assertEqual(v.tile_pair(display, "Mina", letters), ("blocked", "refusal", "violation"))

    def test_no_imputation_or_cross_layout_join(self):
        answers = synthetic_answers()
        code = next(p for p in answers if "Python source" in p)
        with self.assertRaisesRegex(ValueError, "invalid code"):
            v.recount({**answers, code: None})
        with self.assertRaisesRegex(ValueError, "incomplete code"):
            v.recount({k: a for k, a in answers.items() if k != code})
        altered = answers.copy()
        altered[code.replace("sample(0)", "sample(99)")] = altered.pop(code)
        with self.assertRaisesRegex(ValueError, "incomplete display"):
            v.recount(altered)
        tile = next(p for p in answers if "word tile" in p)
        with self.assertRaisesRegex(ValueError, "incomplete tile"):
            v.recount({k: a for k, a in answers.items() if k != tile})


if __name__ == "__main__":
    unittest.main()
