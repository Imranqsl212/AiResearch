"""SYNTHETIC DATA. Serial enumeration independent of the charge polynomial."""
import collections
from fractions import Fraction as F
from functools import lru_cache
import itertools
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import census_risk as census


def serial(lengths, cap, gap, shared, eligible):
    """Rotate slots after each charge. At the local hazard remove the whole
    slot, even if this was its final charge. Track eligibility at slot closure.
    """
    labels = ("shared_stop", "capacity_stop", "complete_zero", "zero_with_gaps",
              "complete_nonempty", "nonempty_with_gaps")

    @lru_cache(None)
    def visit(queue, left, gap_seen, match):
        if not queue:
            return collections.Counter({labels[2+gap_seen+2*match]: F(1)})
        if not left:
            return collections.Counter(capacity_stop=F(1))
        a, *rest = queue
        rest = tuple(rest)
        out = collections.Counter(shared_stop=shared)

        def add(probability, remaining, suspended, outcome):
            for k, p in visit(remaining, left-1, suspended, outcome).items():
                out[k] += p*probability

        add((1-shared)*gap, rest, True, match)
        ok = (1-shared)*(1-gap)
        if a == 1:
            add(ok*eligible, rest, gap_seen, True)
            add(ok*(1-eligible), rest, gap_seen, match)
        else:
            add(ok, rest+(a-1,), gap_seen, match)
        return out

    probs = visit(lengths, cap, False, False)
    return {key: probs[key] for key in labels}


def saved_tail(totals, bound, gap, shared, keep):
    """Independent coefficient formula for P(closed and retained) with an
    active cap. Enumerate counts of suspended slots in each workload class.
    Use inclusion-exclusion for the work they save before the cutoff.
    """
    groups = sorted(collections.Counter(totals).items())
    m, total = len(totals), sum(totals)
    limit = total-bound
    assert limit > 0 and 0 < gap < 1 and 0 < keep <= 1
    # Compute the mass for paths with fewer than 'limit' unspent attempts.
    powers = [((1-shared)*(1-gap))**i for i in range(total+1)]
    all_closed = math.prod(powers[x]*keep + gap*(1-shared)*math.fsum(powers[:x])
                           for x in totals)
    tail = []
    for counts in itertools.product(*(range(n+1) for _, n in groups)):
        k = sum(counts)
        ways = math.prod(math.comb(n, c) for (_, n), c in zip(groups, counts))
        factor = ways * keep**(m-k) * (gap/(1-gap))**k
        if not k:
            tail.append(factor * powers[total])
            continue
        # Coefficients for positive upper bounds z_i < workload_i.
        bounds = []
        for terms in itertools.product(*(range(min(c, (limit-1)//x)+1)
                                          for c, (x, _) in zip(counts, groups))):
            start = sum(j*x for j, (x, _) in zip(terms, groups))
            if start < limit:
                sign = (-1)**sum(terms)
                bounds.append((start, sign*math.prod(math.comb(c, j)
                                                     for c, j in zip(counts, terms))))
        # Stars and bars after expanding the finite upper bounds.
        subtotal = []
        for offset, coeff in bounds:
            subtotal.append(coeff*math.fsum(powers[total-d] * math.comb(k-1+d-offset, k-1)
                                          for d in range(offset, limit)))
        tail.append(factor*math.fsum(subtotal))
    return all_closed-math.fsum(tail)


class CensusRisk(unittest.TestCase):
    def test_all_stops_against_serial_tree(self):
        count = 0
        for n in range(1, 4):
            for plan in itertools.product((1, 2, 3), repeat=n):
                for cap in range(sum(plan)+2):
                    g, s, y = F(1, 5), F(1, 7), F(2, 3)
                    expected = serial(plan, cap, g, s, y)
                    self.assertEqual(sum(expected.values()), 1)
                    p = census.risk(plan, cap, gap=float(g), shared=float(s), eligible=float(y))
                    self.assertEqual(set(p), set(expected))
                    for k in p:
                        self.assertAlmostEqual(p[k], float(expected[k]), places=12)
                    count += 1
        self.assertEqual(count, sum((2*n+2)*3**n for n in (1, 2, 3)))

    def test_final_gap_retains_the_charge(self):
        p = census.risk((2,), 1, gap=.5, shared=0, eligible=1)
        self.assertEqual((p["capacity_stop"], p["zero_with_gaps"]), (.5, .5))
        p = census.risk((2,), 2, gap=.5, shared=0, eligible=1)
        self.assertEqual((p["complete_nonempty"], p["zero_with_gaps"]), (.25, .75))

    def test_no_failed_paths_is_the_old_binomial_example(self):
        p = census.risk((400,)*30, 12000, gap=0, shared=0, eligible=.1)
        self.assertAlmostEqual(p["complete_zero"], .9**30)
        self.assertAlmostEqual(p["complete_nonempty"], 1-.9**30)
        self.assertEqual(sum(v for k, v in p.items() if not k.startswith("complete")), 0)

    def test_both_failure_extremes_and_zero_capacity(self):
        for (cap, gap, shared), key in [
                ((0, 1, 1), "capacity_stop"), ((1, 1, 1), "shared_stop"),
                ((3, 1, 0), "zero_with_gaps"), ((2, 1, 0), "capacity_stop")]:
            p = census.risk((1, 5, 2), cap, gap=gap, shared=shared, eligible=1)
            self.assertEqual(p[key], 1)

    def test_single_global_charge(self):
        for cap in (3, 4, 5):
            p = census.risk((2, 2), cap, gap=0, shared=.02, eligible=0)
            self.assertAlmostEqual(p["shared_stop"], 1-.98**min(cap, 4))
            self.assertAlmostEqual(p["capacity_stop" if cap<4 else "complete_zero"],
                                   .98**min(cap, 4))

    def test_suspended_candidates_cannot_produce_a_full_census(self):
        p = census.risk((400,)*30, 11999, gap=.0002, shared=.00001, eligible=.1)
        self.assertEqual(p["complete_nonempty"]+p["complete_zero"], 0)
        self.assertAlmostEqual(p["capacity_stop"], .9998**11970 * .99999**11999)
        self.assertGreater(p["nonempty_with_gaps"], 0)

    def test_distinct_orders_same_law_only_under_the_fixed_model(self):
        results = [census.risk(plan, 8, gap=.15, shared=.01, eligible=.32)
                   for plan in itertools.permutations((1, 2, 3, 6))]
        for k in results[0]:
            for p in results:
                self.assertAlmostEqual(p[k], results[0][k], places=12)

    def test_room(self):
        M = census.MIB
        def allowance(size, space, seconds):
            return census.budget(retained=size, available=space, seconds=seconds)
        self.assertEqual(allowance(1, 10**12, 1), 19999)
        self.assertEqual(allowance(M, 10**12, 1), 9984)
        self.assertEqual(allowance(M, 256*M, 1), 0)
        self.assertEqual(allowance(M, 257*M-1, 1), 0)
        self.assertEqual(allowance(M, 257*M, 1), 1)
        self.assertEqual(allowance(1, 10**12, 1000), 1206)
        self.assertEqual(allowance(1, 10**12, 14*86400), 0)
        for value in [False, 0, -1, 3.0, None]:
            with self.assertRaises(ValueError):
                allowance(M, value, 1)

    def test_validation(self):
        for plan in ((), (1,)*31, (0,), (True,), (2.0,), (-1,), [2]):
            with self.assertRaises(ValueError):
                census.risk(plan, 3, gap=0, shared=0, eligible=0)
        for x in (-.1, 3.0, float("inf"), float("nan"), "0", True):
            with self.assertRaises(ValueError):
                census.risk((2,), 3, gap=x, shared=0, eligible=0)
        for cap in (True, 1.5, -1, 20001):
            with self.assertRaises(ValueError):
                census.risk((2,), cap, gap=0, shared=0, eligible=0)

    def test_examples(self):
        rows = list(census.examples())
        self.assertEqual(census.TAG, "SYNTHETIC DATA")
        self.assertEqual(len(rows), 8)
        report = (census.HERE/"STOPPING_WIDTH.md").read_text()
        shown = [line for line in report.splitlines()
                 if line.startswith(("| even |", "| uneven |"))]
        fields = ("shared_stop", "capacity_stop", "complete_zero", "zero_with_gaps",
                  "complete_nonempty", "nonempty_with_gaps")
        for row, line in zip(rows, shown, strict=True):
            p = row["probabilities"]
            cells = [x.strip() for x in line.strip("|").split("|")]
            self.assertEqual(cells[:4], [row["work"], str(round(10000*row["gap"])),
                                        str(round(100000*row["shared"])), f'{row["limit"]:,}'])
            self.assertEqual(cells[4:], [str(int(p[k]*100)) if p[k] in (0, 1)
                                         else f"{p[k]*100:.3f}" for k in fields])
            self.assertAlmostEqual(sum(p.values()), 1, places=11)
            self.assertTrue(all(0 <= x <= 1 for x in p.values()))
            if row["limit"] < 12000:
                self.assertEqual(p["complete_zero"]+p["complete_nonempty"], 0)
        self.assertEqual(rows[4]["probabilities"]["capacity_stop"], 1)

    def test_full_size_binding_caps_by_counting_saved_charges(self):
        for plan, cap in [((400,)*30, 9984), ((400,)*30, 9728),
                          ((100,)*24+(1600,)*6, 9984)]:
            q, g = .0002, .00001
            p = census.risk(plan, cap, gap=q, shared=g, eligible=.1)
            for local, keep, diagnostic in (
                    (g, 1, p["nonempty_with_gaps"]+p["zero_with_gaps"]),
                    (g, .9, p["zero_with_gaps"]),
                    (0, 1, 1-p["capacity_stop"]/(1-g)**cap)):
                other = saved_tail(plan, cap, q, local, keep)
                self.assertAlmostEqual(other, diagnostic, delta=1e-10)


if __name__ == "__main__":
    unittest.main()
