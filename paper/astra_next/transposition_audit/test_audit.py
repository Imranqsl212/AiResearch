"""Artificial graphs, public design text and synthetic choices only."""
from collections import Counter
from itertools import product, combinations
from types import SimpleNamespace
from unittest import TestCase

from . import verify as v


class Audit(TestCase):
    def test_grams(self):
        rows = {}
        for word in range(1024):
            s = format(word, "010b")
            tag = (s[0], s[-1], word.bit_count(), v.transitions(word))
            grams = Counter(zip(s, s[1:]))
            self.assertEqual(rows.setdefault(tag, grams), grams)

    def test_all_three_by_three_graphs(self):
        all_edges = list(product(range(3), range(3, 6)))
        for m in range(512):
            g = [e for j, e in enumerate(all_edges) if m >> j & 1]
            for n in range(3, -1, -1):
                found = {a for a in combinations(g, n) if len(set().union(*map(set, a))) == 2*n}
                if found:
                    break
            self.assertEqual(set(v.largest(g)), found)

    def test_sorted_stars(self):
        selected, options = v.bind({"adjacent": [(2, 5), (1, 5), (3, 6), (3, 4)]})
        self.assertEqual(selected["disjoint"], ((1, 5), (3, 4)))
        self.assertEqual(len(options), 4)
        self.assertEqual(v.net_range(options), 2)
        with self.assertRaises(ValueError):
            v.bind({"adjacent": [(1, 3), (1, 4), (2, 3), (2, 4)]})

    def test_ceilings(self):
        def truth(w):
            return (w >> (1 if w & 4 else 0)) & 1
        groups = [[i for i in range(8) if truth(i) == x] for x in (0, 1)]
        arcs = tuple(zip(*groups))
        self.assertEqual(v.best(arcs, False, 3, 2),
                         dict(fixed=[0, 2, 2], adaptive=[0, 2, 4]))
        hist = v.best(arcs, True, 3, 2)
        self.assertEqual(hist["adaptive"][-1], 4)
        for budget in range(3):
            def score(ix):
                d = Counter()
                for u, w in arcs:
                    for sign, p in ((-1, u), (1, w)):
                        d[p.bit_count(), tuple(p >> i & 1 for i in ix)] += sign
                return sum(x for x in d.values() if x > 0)
            self.assertEqual(hist["fixed"][budget], max(map(score, combinations(range(3), budget))))

    def test_sharp_imputations(self):
        g = [(0, 3), (0, 4), (1, 4), (1, 5), (2, 3)]
        for labels in product((0, 1, None), repeat=6):
            choices = dict(enumerate(labels))
            summary = v.summary(g, choices)
            free = [k for k, val in choices.items() if val is None]
            values = []
            for z in product((0, 1), repeat=len(free)):
                r = choices | dict(zip(free, z))
                values.append(sum(r[w]-r[u] for u, w in g))
            self.assertEqual((summary["lower"], summary["upper"]), (min(values), max(values)))

    def test_synthetic_choices(self):
        graph, options, answers = {}, {}, []
        expected = {}
        for a in (0, 1):
            k = ("C", 0, a)
            graph[k] = {tag: [(1, 2)] for tag in v.NAMES}
            options[k] = [graph[k]["disjoint"]]
            expected[v.name(k)] = dict(n=1, unique_endpoints=2, gain=1, loss=0, follow_twice=0,
                                        invert_twice=0, incomplete=0, net=1, lower=1, upper=1)
            c = SimpleNamespace(identity=k, producer=a, labels="BA")
            for i, kind in product(range(1, 61), ("map", "both")):
                t = SimpleNamespace(context=c, slot=(kind, "raw", i))
                answers.append(SimpleNamespace(trial=t, choice=c.labels[a if i % 2 == 0 else 1-a]))
        total = {k: 2 * x for k, x in expected["C-0-0"].items()}
        scores = {tag: {"all": total, "contexts": expected} for tag in v.NAMES}
        scores["swap"].update(by_action={"retain": expected["C-0-0"], "edit": expected["C-0-1"]},
                              by_task={"C": total})
        record = {"q": {"map": scores, "both": scores}}
        got = v.verify_scores(graph, options, {"panel_q": answers}, record)
        self.assertEqual(got["q"]["map"], dict(selected=2, denominator=2, minimum=2, maximum=2))
        total["lower"] -= 1
        with self.assertRaises(ValueError):
            v.verify_scores(graph, options, {"panel_q": answers}, record)

    def test_public_graph(self):
        design, _ = v.readers()
        frozen = design.strict_json((v.REPORTS / "design.json").read_bytes())
        _, _, r = v.verify_design(design.load_plans(), frozen)
        self.assertEqual(r["counts"]["disjoint"], 152)
        self.assertEqual(r["all_joint_matchings"], 331776)
        self.assertEqual(r["largest_valid_net_difference"], 16)
