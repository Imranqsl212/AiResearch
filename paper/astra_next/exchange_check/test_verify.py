"""Exact checks on small synthetic assignments. No experimental responses are needed."""
from collections import Counter
from itertools import permutations, product
from random import Random
from unittest import TestCase

from ..recount_other import decode, design
from ..recount_other.archive import AuditError
from .assignment import Graph
from .verify import compare, construction, contrasts, observations, profile


class AssignmentTests(TestCase):
    def test_cycle(self):
        low, high, graph = construction()
        self.assertEqual((len(low), len(high), graph.count), (20, 20, 16829))
        edges = {(i, j) for i, a in enumerate(low) for j, b in enumerate(high)
                 if sum(x != y for x, y in zip(a, b)) == 2}
        self.assertEqual(set(graph.multiplicity), edges)
        self.assertEqual(sum(graph.multiplicity.values()), 20*16829)

    def test_random_signed_weights_against_permutations(self):
        rng = Random(814)
        for n in range(1, 7):
            for _ in range(8):
                rows = [[j for j in range(n) if i == j or rng.randrange(2)] for i in range(n)]
                graph = Graph(rows)
                edges = [(i, j) for i in range(n) for j in rows[i]]
                weight = {e: rng.randint(-32, 32) for e in edges}
                totals, counts = [], Counter()
                for order in permutations(range(n)):
                    matching = list(enumerate(order))
                    if all(e in weight for e in matching):
                        totals.append(sum(weight[e] for e in matching))
                        counts.update(matching)
                self.assertEqual(graph.count, len(totals))
                self.assertEqual(graph.multiplicity, {e: counts[e] for e in edges})
                self.assertEqual(graph.interval(weight), [min(totals), max(totals), sum(totals)])

    def test_infeasible_or_wrong_weights(self):
        for bad in ([[0], [0]], [[1]], [[0, 0]], [], [[0], []]):
            with self.assertRaises(AuditError):
                Graph(bad)
        for bad in ({}, {(0, 0): False}, {(0, 0): 1, (0, 1): 1}):
            with self.assertRaises(AuditError):
                Graph([[0]]).interval(bad)

    def test_common_match_across_contexts(self):
        graph = Graph([[0, 1], [0, 1]])
        matches = [[True, True], [False, False]]
        # Each individual context can score one gain, but never on the same matching.
        x, _ = profile(graph, matches, [[True, False], [False, True]])
        self.assertEqual(x, dict(gain=[1, 1, 2], loss=[1, 1, 2], same=[2, 2, 4],
                                 missing=[0, 0, 0], net=[0, 0, 0], net_bounds=[0, 0], primary=4, n=4))

    def test_common_match_across_profiles(self):
        graph = Graph([[0, 1], [0, 1]])
        a = [[True], [False]]
        s, v = profile(graph, a, a)
        _, w = profile(graph, a, a[::-1])
        self.assertEqual(s["gain"][:2], [0, 1])
        self.assertEqual(contrasts(graph, dict(q=v, g=v, t=w)),
                         {"q-g": [0, 0, 0], "q-t": [-1, 1, 0], "g-t": [-1, 1, 0]})

    def test_direction_from_synthetic_receipts(self):
        # Low is inverse, high follows. Vary code order and producer across contexts.
        req = decode.CY_REQUEST
        low, high = (["ABABBBAABA"], ["BABAAABBAB"])
        xs, ends = [], []
        for word in high + low:
            bits = "".join(str(int(a == b)) for a, b in zip(word, req))
            deck = decode.Deck("Iris", req, word, bits)
            for task, start, producer in reversed(design.CONTEXTS):
                labels = "BA" if start else "AB"
                x = decode.Problem(task, start, producer, labels, 0, "Iris", "Iris", (deck,), "balanced")
                xs.append(x)
                choice = labels[producer if word in high else 1-producer]
                ends.append(dict(finish="stop", response='{"answer":"'+choice+'"}', input_tokens=1))
        grid = design.Design(xs, {}, {})
        self.assertEqual(observations(grid, ends, low, high), ([[True]*16], [[True]*16]))
        ends[0]["finish"] = "length"
        ends[-1]["response"] = "bad"
        self.assertEqual(observations(grid, ends, low, high), ([[None]+[True]*15], [[True]*15+[None]]))
        with self.assertRaisesRegex(AuditError, "duplicate cell"):
            observations(design.Design(xs+[xs[0]], {}, {}), ends+[ends[0]], low, high)

    def test_invalid_entries(self):
        graph = Graph([[0, 1], [0, 1]])
        for data in product((True, False, None), repeat=4):
            summary, _ = profile(graph, [[v] for v in data[:2]], [[v] for v in data[2:]])
            actual, feasible = [], []
            for order in ((2, 3), (3, 2)):
                valid = [(data[i], data[j]) for i, j in enumerate(order)
                         if None not in (data[i], data[j])]
                actual.append(sum(int(x)+int(y)-1 for x, y in valid))
                for repl in product((False, True), repeat=data.count(None)):
                    source = iter(repl)
                    filled = [v if v is not None else next(source) for v in data]
                    feasible.append(sum(filled[i]+filled[j]-1 for i, j in enumerate(order)))
            self.assertEqual(summary["net"], [min(actual), max(actual), sum(actual)])
            self.assertEqual(summary["net_bounds"], [min(feasible), max(feasible)])
            self.assertEqual(summary["primary"], data.count(True))

    def test_product_mismatch(self):
        compare({"x": 1}, b'{"x":1}')
        for payload in (b'{"x":0}', b'{"x":1.0}', b'{"x":true}', b'{"x":0,"x":1}', b'{}'):
            with self.assertRaises(AuditError):
                compare({"x": 1}, payload)
