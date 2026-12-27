"""Small exhaustive checks for the retrospective XQ6EU component calculation."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_dependence as dep
import check_xq6eu_dependence as alt


def brute(pairs):
    return Counter(F(sum(x for x,d in draw), dep.UNIT*sum(d for x,d in draw))
                   for draw in product(pairs, repeat=len(pairs)))


def partitions(n):
    """Insert the next item into an earlier group or a new last group."""
    def rec(i, groups):
        if i == n:
            yield groups
        else:
            for k, group in enumerate(groups):
                yield from rec(i+1, groups[:k]+(group+(i,),)+groups[k+1:])
            yield from rec(i+1, groups+((i,),))
    yield from rec(0, ())


class Dependence(unittest.TestCase):
    def test_tail_and_variable_denominator(self):
        for m in range(1, 6):
            for terms in product((-2, 0, 1), repeat=m):
                # Repeated atoms represent different selectable components.
                self.assertEqual(dep.tail(terms), sum(sum(r) >= 0 for r in product(terms, repeat=m)))
                self.assertEqual(dep.tail(terms), alt.tail_frequency(terms))
                positive = sum(sum(r)>0 for r in product(terms, repeat=m))
                self.assertEqual(dep.tail(terms, strict=True), positive)
                self.assertEqual(alt.tail_frequency(terms, strict=True), positive)
                if m > 4:
                    continue
                atoms = tuple((x,i+1) for i,x in enumerate(terms))
                d = brute(atoms)
                self.assertEqual(dep.law(atoms), d)
                self.assertEqual(alt.distribution(atoms), d)
                full = sorted(d.elements())
                summary = dep.interval(atoms)
                n = len(full)
                self.assertEqual(summary["low"], full[(n-1)//40])
                self.assertEqual(summary["high"], full[(39*n-1)//40])
                self.assertEqual(summary["nonnegative"], sum(x >= 0 for x in full))

    def test_zero_draws_must_count_toward_the_tail(self):
        values = (-1, 0)
        self.assertEqual(dep.tail(values), 1)
        result = dep.interval(((-1, 3), (0, 2)))
        self.assertEqual((result["zero"], result["positive"], result["high"]), (1, 0, 0))

    def test_different_denominators_need_a_separate_witness(self):
        a, b = dep.interval(((-3, 1), (2, 4))), dep.interval(((-3, 4), (2, 1)))
        self.assertEqual(a["nonnegative"], b["nonnegative"])
        self.assertNotEqual(a["low"], b["low"])
        self.assertNotEqual(a["high"], b["high"])

    def test_quantile_of_zero_is_distinct_from_positive(self):
        pairs = [(("a",),("b",))]
        for b, expected in ((-1, (0,0)), (0, (1,0)), (1, (1,1))):
            result = dep.sweep({"a":-2, "b":b}, pairs)
            self.assertEqual((result["reaching"], result["above"]), expected)

    def test_integer_arithmetic_crosses_machine_word_boundaries(self):
        # For minus one and plus one with multiplicities h,k, sum the
        # corresponding binomial counts independently of the implementation.
        from math import comb
        for n in (8, 17, 25, 30):
            for h in range(1, n):
                k = n-h
                ways = sum(comb(n,i)*k**i*h**(n-i) for i in range((n+1)//2, n+1))
                self.assertEqual(dep.tail((-1,)*h+(1,)*k), ways)

    def test_partitions_have_unit_multiplicity(self):
        for n in range(1,9):
            all_groups = list(partitions(n))
            weights = tuple((2*i)%5-2 for i in range(n))
            for d in range(min(n,4)):
                by_insertion = {tuple(sorted(p)) for p in all_groups if len(p)==n-d}
                joined = Counter(tuple(sorted(p)) for p in dep.joins(tuple((j,) for j in range(n)), d))
                self.assertEqual(set(joined), by_insertion)
                self.assertEqual(set(joined.values()), {1})
                self.assertEqual(len(joined), dep.stirling(n, n-d))
                wanted = {tuple(sorted(sum(weights[i] for i in g) for g in p)) for p in joined}
                self.assertEqual(dep.reachable(weights,d), wanted)
                histories = {key: dict(value) for key,value in alt.histories(weights,d).items()}
                actual = Counter()
                for key, by_shape in histories.items():
                    for shape,num in by_shape.items():
                        actual[key,shape] = num
                expected = Counter((tuple(sorted(sum(weights[i] for i in g) for g in part)),
                                    tuple(sorted(len(g) for g in part if len(g)>1)))
                                   for part in by_insertion)
                self.assertEqual(actual, expected)

    def test_weak_links_include_each_transitive_closure_only_once(self):
        triangle = ((0,1),(0,2),(1,2))
        found = dep.weak_panels(range(4), triangle)
        self.assertEqual(len(found), 5)
        self.assertIn(((0,1,2),(3,)), found)
        self.assertIn(((0,), (1,), (2,), (3,)), found)
        self.assertEqual(dep.weak_panels(range(4), triangle[::-1]), found)

    def test_sweep_reweighted_by_ordered_draw_count(self):
        scores = {0:-7, 1:4, 2:-1, 3:4, 4:-1}
        options = list(partitions(len(scores)))
        probabilities = []
        for p in options:
            terms = [sum(scores[i] for i in g) for g in p]
            n = len(terms)
            probabilities.append(F(sum(sum(row)>=0 for row in product(terms, repeat=n)), n**n))
        summary = dep.sweep(scores, options)
        self.assertEqual(summary["minimum"], min(probabilities))
        self.assertEqual(summary["maximum"], max(probabilities))
        self.assertEqual(summary["reaching"], sum(p>F(1,40) for p in probabilities))

    def test_empty_or_incomplete(self):
        for v in ((), (True,), (F(1,3),), (1,)*31, (-1, 10000000)):
            with self.assertRaises(ValueError):
                dep.tail(v)
        with self.assertRaises(ValueError):
            dep.groups((1,2), ((1,3),))
        for v in (((1,),), ((1,2),(1,)), ((1,2),())):
            with self.assertRaises(ValueError):
                dep.atom({1:0,2:1}, v)
        with self.assertRaises(ValueError):
            dep.law(((1,0),))

    def test_existing_project_and_support_extremes(self):
        values, links, ops = dep.source()
        recovered, edges = alt.read()
        self.assertEqual(recovered, values)
        self.assertEqual(edges, set(links))
        self.assertEqual(F(sum(values.values()), len(values)*480), F(-3,400))
        self.assertEqual(len(links), 8)
        self.assertEqual(len(dep.weak_panels(values,links)), 60)
        self.assertEqual(len(dep.groups(values,ops)), 5)
        for edges, size in ((links,25), ((),30)):
            parts = dep.groups(values,edges)
            self.assertEqual(len(parts),size)
            scores = [x for x,d in dep.atom(values,parts)]
            self.assertLess(dep.tail(scores)*40, size**size)

    def test_operation_resamples_exhaustive(self):
        values, links, ops = dep.source()
        for edges, n in ((ops, 5), (links+ops, 3)):
            blocks = dep.groups(values,edges)
            self.assertEqual(len(blocks), n)
            pairs = dep.atom(values,blocks)
            expected = brute(pairs)
            self.assertEqual(alt.distribution(pairs), expected)
            self.assertEqual(dep.law(pairs), expected)
            self.assertGreater(dep.tail([x for x,d in pairs])*40, n**n)

    def test_alternative_draw_count_checks_a_changed_endpoint(self):
        scores, _ = alt.read()
        part = tuple(tuple(sorted(f"P{i:02}" for i in g)) for g in alt.FAMILIES)
        report = dep.describe(scores, part)
        alt.witness(scores, part, report)
        with self.assertRaisesRegex(ValueError, "rank"):
            alt.witness(scores, part, dict(report, high=-1))

    def test_operation_paths_need_not_be_cliques(self):
        # A links to B by compute, B to C by normalize and C to D by encode.
        linked = (("P01",), ("P12", "P09"), ("P10","P03"), ("P04",))
        other = (("P01",), ("P12", "P09"), ("P10","P03"), ("P02",))
        self.assertEqual(alt.operations_only(linked, (1,1,1,1), {(4,)})["4"], (1,1))
        self.assertEqual(alt.operations_only(other, (1,1,1,1), {(4,)})["4"], (0,0))


if __name__ == "__main__":
    unittest.main()
