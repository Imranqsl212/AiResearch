"""Synthetic binary outcomes only. No credentials, task sources or execution."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimands import reduce_panel


P, M, I = "previous", "merged", "invalid"
LAYOUTS = ("00", "01", "10", "11")
CODES = tuple(f"{k:032x}" for k in range(1, 32))


def fixture(*records):
    """Records give a component, a verdict pair and four decoded choices."""
    locked, outcomes, choices = {}, {}, {}
    for i, (group, pair, displays) in enumerate(records):
        code = CODES[i]
        locked[code] = (i+1, group)
        outcomes[code] = pair
        for layout, value in zip(LAYOUTS, displays, strict=True):
            choices[code+"."+layout] = value
    return locked, outcomes, choices


def possible(pair, displays):
    # Independent finite reference. Resolve each file once, then assign
    # decisions independently. Raw losses and gains share this assignment.
    files = [(0, 1) if v is None else (v,) for v in pair]
    decisions = [(P, M, I) if v is None else (v,) for v in displays]
    for p, m in product(*files):
        costs = {P: p, M: m, I: 1}
        for selection in product(*decisions):
            loss = F(sum(costs[v] for v in selection), 4)
            yield (F(p), F(m), F(p+m, 2), loss)


def reference(scenarios, weights):
    """Enumerate the Cartesian product for small panels without interval arithmetic."""
    rows, counts = [], set()
    for panel in product(*scenarios):
        values = [sum(w*v for w, v in zip(weights, column, strict=True))
                  for column in zip(*panel)]
        rows.append(values+[v-values[3] for v in values[:3]])
        d = [p-loss for p, _, _, loss in panel]
        counts.add((sum(x > 0 for x in d), d.count(0), sum(x < 0 for x in d)))
    return [(min(c), max(c)) for c in zip(*rows)], counts


class Estimands(unittest.TestCase):
    def compare(self, result, scenarios, weights):
        bounds, counts = reference(scenarios, weights)
        got = [result["loss"][key] for key in (P, M, "uniform", "decision")]
        got.extend(result["gain"][key] for key in (P, M, "uniform"))
        self.assertEqual(got, bounds)
        self.assertTrue(all(isinstance(x, F) for pair in got for x in pair))
        self.assertEqual(set(result["wtl"]), counts)
        self.assertEqual(len(result["wtl"]), len(counts))

    def test_each_decision_multiset_and_test_pair(self):
        # These estimands are invariant under display permutation once the
        # physical choices are decoded. Check every multiset including repeats.
        n = 0
        for pair in product((0, 1, None), repeat=2):
            for displays in combinations_with_replacement((P, M, I, None), 4):
                sample = fixture(("x", pair, displays))
                row = reduce_panel(*sample)["tasks"][CODES[0]]
                self.compare(row, [possible(pair, displays)], [F(1)])
                self.assertEqual(row["choices"], displays)
                n += 1
        self.assertEqual(n, 315)

    def test_zero_inside_interval_without_a_tie(self):
        # A merged success plus an invalid answer forces a nonbinary mean.
        # Depending on P the task either wins or loses. It never ties.
        sample = fixture(("x", (None, 0), (M, I, P, P)))
        panel = reduce_panel(*sample)["panel"]
        self.assertEqual(panel["gain"][P], (-F(1, 4), F(1, 4)))
        self.assertEqual(panel["wtl"], ((0, 0, 1), (1, 0, 0)))

    def test_multitask_bounds_counts_and_omissions_by_full_enumeration(self):
        records = [("a", (None, 0), (M, I, None, P)),
                   ("a", (None, None), (P, P, M, M)),
                   ("b", (1, 0), (M, M, None, None))]
        result = reduce_panel(*fixture(*records))
        cases = [tuple(possible(pair, choices)) for _, pair, choices in records]
        self.compare(result["panel"], cases, [F(1, 3)]*3)
        self.compare(result["equal_components"], cases, [F(1, 4), F(1, 4), F(1, 2)])
        self.assertEqual(result["equal_components"]["weights"], {1: F(1, 4), 2: F(1, 4), 3: F(1, 2)})
        self.assertEqual(result["panel"]["candidate_pairs"],
                         {"00": 0, "01": 0, "10": 1, "11": 0, "unresolved": 2})
        for i in range(3):
            summary = result["omit_repository"][i+1]
            self.assertEqual(summary["n"], 2)
            self.assertNotIn(i+1, summary["repositories"])
            self.compare(summary, cases[:i]+cases[i+1:], [F(1, 2)]*2)
        self.compare(result["omit_component"]["a"], cases[2:], [F(1)])
        self.assertEqual(result["omit_component"]["b"], result["omit_repository"][3])

    def test_candidate_pairs_and_failure_causes(self):
        sample = fixture(("a", (0, 0), (P, M, I, None)),
                         ("a", (0, 1), (P, P, M, M)),
                         ("a", (1, 0), (I, P, M, None)),
                         ("a", (1, 1), (P, P, I, M)),
                         ("a", (None, 1), (None, M, P, P)))
        summary = reduce_panel(*sample)["panel"]
        self.assertEqual(summary["candidate_pairs"],
                         {"00": 1, "01": 1, "10": 1, "11": 1, "unresolved": 1})
        self.assertEqual(summary["decisions"], {P: 8, M: 6, I: 3, "unknown": 3})
        self.assertEqual(summary["status"], {
            "pass": 5, "both_fail": 3, "alternative_passes": 3, "alternative_unknown": 1,
            "selected_unknown": 2, "invalid": 3, "unknown_decision": 3})
        self.assertEqual(sum(summary["status"].values()), 4*summary["n"])

    def test_unknown_edge_changes_only_sensitivity(self):
        sample = fixture(("a", (1, 0), (M,)*4), ("a", (1, 0), (M,)*4),
                         ("b", (0, 1), (M,)*4))
        split = reduce_panel(*sample)
        sample[0][CODES[2]] = (3, "a")
        joined = reduce_panel(*sample)
        self.assertEqual(joined["panel"], split["panel"])
        self.assertEqual(split["equal_components"]["gain"][P], (0, 0))
        self.assertEqual(joined["panel"]["gain"][P], (F(1, 3), F(1, 3)))
        self.assertEqual(joined["equal_components"], joined["panel"])
        self.assertEqual(joined["omit_component"], {"a": None})

    def test_unknown_file_reused_with_different_multiplicities(self):
        result = reduce_panel(*fixture(("a", (None, 1), (P, P, P, M))))["panel"]
        self.assertEqual(result["loss"]["decision"], (F(1, 4), 1))
        self.assertEqual(result["gain"][P], (-F(1, 4), 0))
        self.assertEqual(result["gain"][M], (0, F(3, 4)))
        self.assertEqual(result["gain"]["uniform"], (0, F(1, 4)))

    def test_empty_and_singleton_omissions(self):
        self.assertEqual(reduce_panel({}, {}, {}), dict(
            tasks={}, panel=None, equal_components=None, omit_component={}, omit_repository={}))
        singleton = reduce_panel(*fixture(("x", (None, None), (None,)*4)))
        self.assertEqual(singleton["omit_repository"], {1: None})
        self.assertEqual(singleton["omit_component"], {"x": None})
        self.assertEqual(singleton["panel"]["n"], 1)
        self.assertEqual(singleton["panel"]["gain"][P], (-1, 1))
        self.assertEqual(singleton["panel"]["status"]["unknown_decision"], 4)

    def test_full_capacity_and_no_implicit_imputation(self):
        sample = fixture(*[(str(k % 3), (None, None), (None,)*4) for k in range(30)])
        panel = reduce_panel(*sample)["panel"]
        self.assertEqual(panel["n"], 30)
        self.assertEqual(panel["decisions"]["unknown"], 120)
        self.assertEqual(len(panel["wtl"]), 496)
        self.assertTrue(all(sum(t) == 30 for t in panel["wtl"]))
        with self.assertRaises(ValueError):
            reduce_panel(*fixture(*[("x", (0, 0), (P,)*4)]*31))

    def test_input_order_independence_and_no_mutation(self):
        sample = fixture(("z", (0, 1), (M, I, None, P)), ("x", (None, 0), (P, P, P, P)))
        before = deepcopy(sample)
        result = reduce_panel(*sample)
        reversed_input = [dict(reversed(list(d.items()))) for d in sample]
        self.assertEqual(result, reduce_panel(*reversed_input))
        self.assertEqual(sample, before)
        self.assertEqual(result["tasks"][CODES[0]]["choices"], (M, I, None, P))


class Mutations(unittest.TestCase):
    def setUp(self):
        self.sample = fixture(("a", (1, None), (P, M, I, None)), ("b", (None, None), (P,)*4))

    def reject(self, index, key, value):
        sample = deepcopy(self.sample)
        sample[index][key] = value
        with self.assertRaises(ValueError):
            reduce_panel(*sample)

    def test_missing_extra_and_misplaced_keys(self):
        task = CODES[0]
        for index, key in ((0, task), (1, task), (2, task+".11")):
            for replace in (False, True):
                sample = deepcopy(self.sample)
                value = sample[index].pop(key)
                if replace:
                    sample[index][key+"0"] = value
                with self.assertRaises(ValueError):
                    reduce_panel(*sample)
        self.reject(1, CODES[2], (None, None))
        self.reject(2, CODES[1]+".20", None)
        with self.assertRaises(ValueError):
            reduce_panel({}, {}, {task+".00": None})

    def test_identity_collision_and_invalid_lock(self):
        for bad in ((2, "a"), (True, "a"), (0, "a"), (3.0, "x"),
                    (1, None), (1, " "), (1,), "1a"):
            self.reject(0, CODES[0], bad)
        task = "A"*32
        with self.assertRaises(ValueError):
            reduce_panel({task: (1, "x")}, {task: (0, 1)}, {task+"."+k: P for k in LAYOUTS})

    def test_binary_verdicts_and_decoded_choices_only(self):
        for bad in ((True, 0), (0, False), (1.0, 0), ("0", 1), (0,), (None, 2), "01", None):
            self.reject(1, CODES[0], bad)
        for bad in (True, "A", '"B"', "unknown", "", 0, []):
            self.reject(2, CODES[0]+".11", bad)


if __name__ == "__main__":
    unittest.main()
