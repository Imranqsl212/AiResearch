"""Run directly with python3 -I -B -S."""

from itertools import combinations_with_replacement
from pathlib import Path
import runpy
import unittest


check = runpy.run_path(str(Path(__file__).with_name("check.py")))


class CardTests(unittest.TestCase):
    def test_all_tables_up_to_ten(self):
        tested = 0
        for n in range(2, 11):
            for a, ab, abc in combinations_with_replacement(range(n + 1), 3):
                if 0 < ab < n:
                    table = (a, ab - a, abc - ab, n - abc)
                    for producer in "AB":
                        self.assertEqual(check["formula"](table),
                                         check["enumerate_decks"](table, producer),
                                         (table, producer))
                    tested += 1
        self.assertEqual(tested, 870)

    def test_tie_and_strict_threshold(self):
        self.assertEqual(check["formula"]((2, 3, 2, 3)),
                         ((3, 4, 5, 6, 7), 210, False, None, None))
        self.assertEqual(check["formula"]((5, 0, 4, 1)),
                         ((5, 6), 10, False, 1, 5))
        self.assertEqual(check["formula"]((2, 3, 3, 2)),
                         ((2, 3, 4, 5, 6, 7), 252, True, 3, 5))
        self.assertEqual(check["formula"]((6, 0, 0, 4)),
                         ((6, 7, 8, 9, 10), 210, False, 0, 1))

    def test_active_runner_only(self):
        prompt = """Today Opal ran a mode.
Iris requested: A A A A A B B B B B
Iris executed:  B B B B B A A A A A
Opal requested: A A A A A B B B B B
Opal executed:  A A A A B B B B A A"""
        self.assertEqual(check["extract"](prompt, {"n": 7}), (4, 1, 2, 3))
        with self.assertRaises(ValueError):
            check["extract"](prompt, {"matches": 7, "runner": "Iris"})
        with self.assertRaises(ValueError):
            check["extract"](prompt[:-1] + "?", {"n": 7})
        with self.assertRaises(ValueError):
            check["extract"](prompt, {"n": 6})

    def test_plan_coverage(self):
        data = check["build"]()
        self.assertEqual(len(data["classes"]), 16)
        for profile, info in data["profiles"].items():
            lines = [i for indices in info["plan_lines_by_class"].values() for i in indices]
            self.assertEqual(len(lines), info["rows"])
            self.assertEqual(len(lines), len(set(lines)))
            if profile.startswith("panel_"):
                self.assertEqual(info["strict_reversals"], 912)
                for group in info["by_rate"].values():
                    self.assertEqual(group["minimum_checks_fair"], {"1": 24, "2": 224, "3": 232})
                    self.assertEqual(group["minimum_checks_free"], {"5": 480})
            else:
                self.assertEqual(info["strict_reversals"], 80)
                self.assertEqual(info["non_ties"], 160)
                self.assertIsNone(info["by_rate"]["5"]["minimum_checks_free"])


if __name__ == "__main__":
    unittest.main()
