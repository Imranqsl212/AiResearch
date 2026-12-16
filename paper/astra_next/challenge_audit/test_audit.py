"""Independent integer search, exhaustive tiny tests, and certificate checks."""
from fractions import Fraction as F
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
from math import comb
from pathlib import Path
import unittest


spec = spec_from_file_location("horizon_audit", Path(__file__).with_name("audit.py"))
a = module_from_spec(spec)
spec.loader.exec_module(a)


def integer_search(p, n, bits=0, symmetric=False):
    """Feasibility for iid endpoints, without the fractional boundary formulas."""
    d = 2 ** bits
    u, w = p.numerator, p.denominator
    layers = []
    for j in range(n + 1):
        m = comb(n, j)
        block = m if symmetric else 1
        cost = block * u ** (n - j) * (w - u) ** j
        gain = block * 19 ** (n - j)
        layers.append((cost, gain, d * m // block))

    def search(j, remaining, need):
        cost, gain, limit = layers[j]
        top = min(limit, remaining // cost)
        if top * gain >= need:
            return True
        if j == n:
            return False
        later_cost, later_gain, _ = layers[j + 1]
        for units in range(top, -1, -1):
            budget = remaining - units * cost
            target = need - units * gain
            # Any later choice has a lower gain per cost. Smaller units only hurt this bound.
            if budget * later_gain < target * later_cost:
                break
            if search(j + 1, budget, target):
                return True
        return False

    return search(0, d * w ** n // 40, (4 * d * 20 ** n + 4) // 5)


class Certificates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {p: a.solve(p) for p in a.NULLS}

    def test_horizons_and_witnesses(self):
        expected = [(11, (11, 1, 3), (12, 1)), (14, (15, 1, 0), (15, 1)),
                    (23, (24, 2, 3), (25, 2)), (57, (57, 4, 4), (59, 4))]
        for (p, row), (rand, det, count) in zip(self.rows.items(), expected, strict=True):
            random = row["randomized"]
            self.assertEqual(random["rule"]["n"], rand)
            self.assertEqual(random["size"], F(1, 40))
            self.assertEqual(a.Rule(**row["deterministic"]["rule"]), a.Rule(*det))
            self.assertEqual(a.Rule(**row["count"]["rule"]), a.Rule(*count))
            for method in ("randomized", "deterministic", "count"):
                r = row[method]
                self.assertLessEqual(r["size"], F(1, 40))
                self.assertGreaterEqual(r["power"], F(4, 5))
                self.assertLess(r.get("earlier_max", r.get("earlier_upper")), F(4, 5))
            for n in range(det[0] + 1):
                self.assertEqual(integer_search(p, n), n == det[0], (p, n))

    def test_knife_edges(self):
        for p, n, bound in [(F(2, 3), 14, 797291), (F(31, 42), 23, 799553)]:
            cut = a.frontier(p, n)
            self.assertGreater(cut.relaxed, F(4, 5))
            self.assertTrue(bound < cut.discrete_bound(p) * 10**6 < bound + 1)
        self.assertTrue(800041 < a.frontier(F(31, 42), 23).relaxed * 10**6 < 800042)

    def test_finite_bits(self):
        expected = [(0, 8, 2, F(3, 4)), (1, F(25, 2), 3, F(7, 8)),
                    (3, F(1133, 8), 12, F(2293, 4096)), (0, 315558, 2, F(3, 4))]
        for (p, row), (b, mass, s, coin) in zip(self.rows.items(), expected, strict=True):
            rule = a.Rule(**row["randomized"]["rule"])
            for symmetric, bits in [(False, b), (True, s)]:
                key = ("symmetric_" if symmetric else "") + "bits_at_randomized_minimum"
                self.assertEqual(row[key]["bits"], bits)
                target = coin * comb(rule.n, rule.k) if symmetric else mass
                self.assertEqual(row[key]["boundary_strings"], target)
                self.assertTrue(integer_search(p, rule.n, bits, symmetric))
                if bits:
                    self.assertFalse(integer_search(p, rule.n, bits - 1, symmetric))
                    self.assertLess(row[key]["upper_with_one_fewer_bit"], F(4, 5))


class TinyProblems(unittest.TestCase):
    def test_adaptive_extrema_and_early_decisions(self):
        # For a monotone rule the all-zero and all-one suffixes bracket every completion.
        n = 4
        p = F(31, 42)
        for k, s in product(range(n + 1), repeat=2):
            rule = a.Rule(n, k, s, F(3, 4))
            self.assertEqual(a.adaptive(p, rule), (rule.risk(p), rule.risk(a.ALT)))

            def probability(x):
                return rule.terminal(x.count(0), 0 in x[:s])

            for x in product((0, 1), repeat=n):
                for i in range(n + 1):
                    low = probability(x[:i] + (0,) * (n - i))
                    high = probability(x[:i] + (1,) * (n - i))
                    self.assertLessEqual(low, probability(x))
                    self.assertLessEqual(probability(x), high)
                    if low == high:
                        self.assertEqual(low, probability(x))
                        break

    def test_every_symmetric_deterministic_rejection_set(self):
        for n in range(7):
            for p in a.NULLS:
                for flags in product((0, 1), repeat=n + 1):
                    probs = list(map(F, flags))
                    while len(probs) > 1:
                        probs = [max(y, p * x + (1 - p) * y)
                                 for x, y in zip(probs, probs[1:])]
                    k = max((j for j, yes in enumerate(flags) if yes), default=-1)
                    threshold = sum(comb(n, j) * p ** (n - j) * (1 - p) ** j
                                    for j in range(k + 1))
                    self.assertEqual(probs[0], threshold)

    def test_enumerate_all_one_bit_tests_on_three_scores(self):
        for symmetric in [False, True]:
            errors = list(range(4)) if symmetric else [i.bit_count() for i in range(8)]
            weights = [comb(3, j) if symmetric else 1 for j in errors]
            cases = []
            for decisions in product((0, 1, 2), repeat=len(errors)):
                cost = power = 0
                for t, j, w in zip(decisions, errors, weights, strict=True):
                    cost += t * w * 3 ** (3 - j) * 2 ** j
                    power += t * w * 19 ** (3 - j)
                cases.append((cost, power))
            for cap in (0, 8, 54, 55, 110, 175, 249):
                p = F(3, 5)
                cut = a.frontier(p, 3, F(cap, 250))
                best = F(max(power for cost, power in cases if cost <= cap), 2 * 20 ** 3)
                upper = cut.discrete_bound(p, 1, symmetric)
                self.assertLessEqual(best, upper)
                self.assertLessEqual(upper, cut.relaxed)


if __name__ == "__main__":
    unittest.main()
