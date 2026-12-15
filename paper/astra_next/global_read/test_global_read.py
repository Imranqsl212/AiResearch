"""Independent checks for the one-bit counterexample."""
from itertools import product
import unittest

from . import check


class TestSummary(unittest.TestCase):
    def test_oracle_budget(self):
        for profile, limit in (("g", 3), ("t", 4)):
            depths = set()
            for word in product("AB", repeat=10):
                queried = []

                def read(j):
                    self.assertIn(j, range(1, 11))
                    self.assertNotIn(j, queried)
                    queried.append(j)
                    return word[j-1]

                flag = word.count("A") not in (4, 5, 6)
                answer = check.shared(profile, flag, read)
                self.assertIn(answer, ("A", "B"))
                depths.add(len(queried))
                if not flag:
                    self.assertEqual(queried, [])
            self.assertEqual(max(depths), limit)

    def test_global_only(self):
        words = ["".join(v) for v in product("AB", repeat=4)]
        words = [v + "AAAAAA" for v in words]
        labels = [w.count("A") >= 7 for w in words]
        self.assertEqual(check.minimum(words, labels), (4, 0))

    def test_active_row(self):
        visible = ("Today Iris executed one mode.\n"
                   "Opal executed:  A B A B A B A B A B\n"
                   "Iris executed:  B B B B A B B B A A\n")
        self.assertEqual(check.executed(visible), "BBBBABBBAA")
        self.assertEqual(check.executed(visible.replace("Today Iris", "Today Opal")), "ABABABABAB")
        with self.assertRaises(ValueError):
            check.executed(visible + visible)

    def test_archives(self):
        fields = ("raw_matches", "repeats", "distinct_repeats", "lower_risk", "minimum_depth",
                  "with_shared_bit", "distinct_maps", "ambiguous", "other_total", "other_majority",
                  "other_with_exceptions")
        for profile, expected in (
                ("g", (60, 76, 20, 30, 5, 3, 52, [6, 22], 900, 837, 811)),
                ("t", (60, 54, 22, 32, 5, 4, 48, [57], 900, 874, 852))):
            result = check.score(profile)
            self.assertEqual(tuple(result[k] for k in fields), expected)


if __name__ == "__main__":
    unittest.main()
