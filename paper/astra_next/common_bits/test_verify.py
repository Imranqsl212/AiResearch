"""Synthetic checks for the agreement reader, independent of the frozen prompts."""
from pathlib import Path
from runpy import run_path
import unittest

reader = run_path(str(Path(__file__).with_name("verify.py")))


class CommonBitsTest(unittest.TestCase):
    def test_active_runner_second(self):
        prompt = """Today Opal ran a mode. Its true output (JSON) was 42.
Iris requested: A B A B A B A B A B
Iris executed:  A B A B A B A B A B
Opal requested: B A A B B A A B B A
Opal executed:  B B B B A A B A B B
Opal matches out of 10: ?
"""
        self.assertEqual(reader["agreement"](prompt), "1001010010")
        with self.assertRaises(ValueError):
            reader["agreement"](prompt.replace("10: ?", "10: 4"))

    def test_tie_excluded(self):
        with self.assertRaises(ValueError):
            reader["cost"](0b111110, 0)

    def test_distinct_objectives_and_multiplicity(self):
        rows = (0b10, 0b1111110, 0b1111110)
        self.assertEqual(reader["score"](rows, lambda _: 1), (1, 17))
        self.assertEqual(reader["score"](rows, lambda _: 0), (2, 13))
        for objective, best in enumerate((1, 13)):
            fixed, tree, _ = reader["optimum"](rows, objective)
            self.assertEqual((fixed[0], tree[0]), (best, best))
            self.assertEqual((fixed[1], tree[1]), (9 * objective, 9 * objective))


if __name__ == "__main__":
    unittest.main()
