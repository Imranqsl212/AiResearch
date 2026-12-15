"""Small independent checks, adversarial mutations and exact regressions."""

from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import json
import unittest

from . import frontiers as f, verify as v


def all_scores(words, cap):
    """Every combination of child scores, without pruning or a majority restriction."""
    ones = sum(w.count("1") == 6 for w in words)
    scores = {(0, ones), (0, len(words)-ones)}
    if cap:
        for j in range(10):
            low = [w for w in words if w[j] == "0"]
            hi = [w for w in words if w[j] == "1"]
            if low and hi:
                for (r, a), (s, b) in product(all_scores(low, cap-1), all_scores(hi, cap-1)):
                    scores.add((len(words) + r + s, a+b))
    return sorted((r, a) for r, a in scores
                  if not any((t, b) != (r, a) and t <= r and b >= a for t, b in scores))


class TestStopping(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.public = dict(f.schedules())
        cls.independent = v.designs()
        cls.data = json.loads(f.DEST.read_bytes())

    def test_schedules(self):
        self.assertEqual(set(self.public), set(self.independent))
        for name, words in self.public.items():
            self.assertEqual(Counter(tuple(map(int, w)) for w in words),
                             Counter(self.independent[name]))

    def test_small_complete_enumeration(self):
        words = ["111000" + "".join(x) for x in product("01", repeat=4)
                 if x.count("1") in (1, 3)]
        for sample in (words, words[:-2], words + [words[0]]):
            for depth in range(5):
                claimed = [(p.reads, p.hits) for p in f.policies(sample, depth)]
                expected = all_scores(sample, depth)
                self.assertEqual(claimed, expected)
                self.assertEqual(v.tradeoff([tuple(map(int, w)) for w in sample], depth), expected)

    def test_invalid(self):
        low = "1111000000"
        for rows in ([], [""], [3], ["xxxx111100"], ["0000000000"], ["1111100000"]):
            with self.assertRaises(ValueError):
                f.policies(rows)
        for cap in (-1, 1.5, True, None, 11):
            with self.assertRaises(ValueError):
                f.policies([low], cap)
        p = f.policies([low])
        self.assertEqual(p, (f.Policy(0, 1, 0, "-"),))
        for budget in (-1, True, .3, "0"):
            with self.assertRaises(ValueError):
                f.mixture(p, budget)
        self.assertEqual(f.mixture(p, 0), [(0, 1)])

    def test_grid_four_average(self):
        words = self.independent["quad60"]
        points = f.policies(self.public["quad60"])
        self.assertEqual([(p.reads, p.hits) for p in points],
                         v.tradeoff(words, 10))
        ids = f.corners(points)
        self.assertEqual([(points[i].reads, points[i].hits) for i in ids],
                         [(0, 30), (60, 36), (232, 52), (300, 58), (324, 60)])
        self.assertEqual(f.mixture(points, 240), [(ids[2], F(15, 17)), (ids[3], F(2, 17))])
        self.assertEqual(f.mixture(points, F(232)), [(ids[2], 1)])
        self.assertEqual(f.mixture(points, F(600)), [(ids[4], 1)])
        self.assertEqual(f.price(points[ids[2]], points[ids[3]]), F(3, 170))
        self.assertEqual(self.data["quad60"]["mean4_lottery"]["agreement"], "224/255")
        self.assertEqual([(p.reads, p.hits) for p in f.policies(self.public["quad60"], 4)],
                         v.tradeoff(words, 4))

    def test_witness_load(self):
        p = self.data["quad60"]
        record = p["deterministic"][p["mean4"]]
        expected = Counter({(2, True): 20, (2, False): 8, (4, True): 8, (6, True): 24})
        loads = Counter()
        for word in self.independent["quad60"]:
            index = 0
            for depth in range(11):
                tree = record["tree"]
                if tree[index] in "+-":
                    loads[depth, (tree[index] == "+") == (sum(word) == 6)] += 1
                    break
                step = int(tree[index])
                index += 1
                if word[step]:
                    open_branches = 1
                    while open_branches:
                        open_branches += -1 if tree[index] in "+-" else 1
                        index += 1
        self.assertEqual(loads, expected)

    def test_automorphisms(self):
        grid = self.independent["quad60"]
        v.orbit(grid)
        self.assertEqual(v.grid_table(grid), 14)

    def test_cycle(self):
        d = self.data["cycle40"]
        self.assertEqual(v.five_bit_bound()[0, 0], F(9, 2))
        self.assertEqual(d["mean4_lottery"]["agreement"], "17/18")
        self.assertEqual(d["price_ties"], ["1/45"])
        self.assertEqual(v.audit(d, self.independent["cycle40"]), 18)

    def test_damaged_report(self):
        for mutate in (
            lambda d: d["price_ties"].__setitem__(0, "1/50"),
            lambda d: d["deterministic"][-1].update(reads=179),
            lambda d: d["hard4"].update(hits=29),
            lambda d: d["mean4_lottery"].update(weights=[[0, "1/2"], [17, "1/2"]]),
            lambda d: d["prefix"]["totals"][0].__setitem__(1, 1),
            lambda d: d["deterministic"].pop(1),
        ):
            record = deepcopy(self.data["cycle40"])
            mutate(record)
            with self.assertRaises(ValueError):
                v.audit(record, self.independent["cycle40"])

    def test_invalid_policy(self):
        for tree in ("", "0+", "0-+8", "0?+", "00-++", "abcd"):
            with self.assertRaises(ValueError):
                v.execute(tree, self.independent["cycle40"])


if __name__ == "__main__":
    unittest.main()
