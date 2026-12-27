"""Synthetic state-machine and table tests only. No participant forms or ratings."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger as l
import protocol as p
import estimands
import paired


class TerminalAccounting(unittest.TestCase):
    def setUp(self):
        self.tasks = ["0"*32, "1"*32]
        states = ["valid", "invalid", "invalid", "valid", "interrupted"] + ["unsent"]*3
        values = ['"A"', None, '???', '"B"'] + [None]*4
        self.rows = list(zip(p.order(self.tasks), states, values, strict=True))

    def test_operator_receives_handles_without_layout(self):
        private = {uid: f"{i+20:032x}" for i, uid in enumerate(p.order(self.tasks))}
        self.assertEqual(l.operator_handles(self.tasks, private), tuple(private.values()))
        uid = next(iter(private))
        for bad in (uid, "0"*32, "z"*32, list(private.values())[1], None):
            with self.assertRaises(ValueError):
                l.operator_handles(self.tasks, private | {uid: bad})
        with self.assertRaises(ValueError):
            l.operator_handles(self.tasks, {})

    def test_terminal_null_is_not_an_unknown(self):
        choices, counts = l.dispositions(self.tasks, self.rows)
        self.assertEqual(sum(x is None for x in choices.values()), 4)
        self.assertEqual(sum(x == p.I for x in choices.values()), 2)
        self.assertEqual(counts["invalid"], 2)
        self.assertEqual(counts["valid"], 2)
        self.assertEqual(l.dispositions([], [])[0], {})

    def test_reject_wrong_completion_duplicate_and_missing(self):
        for rows in (self.rows[:-1], self.rows + self.rows[-1:], self.rows[::-1],
                     self.rows[:1]+self.rows[:1]+self.rows[2:]):
            with self.assertRaises(ValueError):
                l.dispositions(self.tasks, rows)
        for state, content in (("valid", None), ("invalid", '"A"'), ("sent", None),
                               ("unresolved", '"B"')):
            with self.assertRaises(ValueError):
                l.dispositions(self.tasks, [(self.rows[0][0], state, content)]+self.rows[1:])

    def test_global_stop_and_local_skips(self):
        for state in ("unresolved", "launched", "interrupted", "unsent"):
            rows = self.rows.copy()
            rows[4] = (rows[4][0], state, None)
            self.assertEqual(l.dispositions(self.tasks, rows)[1][state], 4 if state == "unsent" else 1)
            rows[7] = (rows[7][0], "valid", '"A"')
            with self.assertRaises(ValueError):
                l.dispositions(self.tasks, rows)
        for unavailable in (self.tasks, ["f"*32], self.tasks*2):
            with self.assertRaises(ValueError):
                l.dispositions(self.tasks, self.rows, unavailable=unavailable)


class LinkedPanel(unittest.TestCase):
    def test_component_transitivity_and_unknown(self):
        repos = {str(k)*32: k for k in (4, 2, 3, 1)}
        edges = {(1, 2): 0, (1, 3): 1, (1, 4): 0, (2, 3): 1, (2, 4): None, (3, 4): 0}
        partitions = l.component_partitions(repos, edges)
        for code, i in repos.items():
            self.assertEqual(partitions["known"][code], (i, "4" if i == 4 else "1"))
            self.assertEqual(partitions["with_unknown"][code], (i, "1"))
        for invalid in ({}, edges | {(1, 2): True}, edges | {(2, 1): 0}):
            with self.assertRaises(ValueError):
                l.component_partitions(repos, invalid)
        with self.assertRaises(ValueError):
            l.component_partitions({"0"*32: 1, "1"*32: 1}, {})
        self.assertEqual(l.component_partitions({}, {})["known"], {})

    def test_balanced_constant_letter_and_unavailable_task(self):
        live, skipped = "a"*32, "b"*32
        lock = l.component_partitions({live: 2, skipped: 9}, {(2, 9): None})["known"]
        rows = [(u, "valid", '"A"') if u.startswith(live) else (u, "unsent", None)
                for u in p.order(lock)]
        choices, counts = l.dispositions(lock, rows, unavailable=[skipped])
        outcomes = {live: (1, 0), skipped: (None, None)}
        result = estimands.reduce_panel(lock, outcomes, choices)
        self.assertEqual(counts["unsent"], 4)
        self.assertEqual(result["tasks"][live]["gain"][p.P], (Fraction(1, 2),)*2)
        self.assertEqual(result["tasks"][live]["gain"]["uniform"], (0, 0))
        self.assertEqual(result["panel"]["gain"][p.P], (Fraction(-1, 4), Fraction(3, 4)))
        summary = paired.summarize(lock, outcomes, choices, {live: ("x","y"), skipped: (None,None)},
                                   {live: (0,0), skipped: None})
        self.assertEqual(len(summary["pairs"]), 8)
        self.assertEqual(summary["upstream"]["selected"]["missing"], 4)
        self.assertEqual(summary["upstream"]["physical"]["rate"], Fraction(1, 2))


class CategoricalCounts(unittest.TestCase):
    def test_exhaustive_cartesian_census(self):
        for field, options in l.CODES.items():
            units, rows = {}, []
            for j, pair in enumerate(product(options + l.ABSENT, repeat=2)):
                k = str(j)
                units[k] = [None if x=="unassigned" else str(i) for i,x in enumerate(pair)]
                rows.extend((k, str(i), x) for i, x in enumerate(pair)
                            if x not in ("missing", "unassigned"))
            out = l.agreement(field, list(units), units, rows)
            self.assertEqual(set(out["cells"].values()), {1})
            self.assertEqual(out["paired"], len(options)**2)
            self.assertEqual(out["agreement"], Fraction(1,len(options)))
            self.assertEqual(set(out["incomplete_slots"].values()), {2*(len(options)+3)})

    def test_undefined_coverage_and_invalid_inputs(self):
        self.assertIsNone(l.agreement("eligibility", [], {}, [])["agreement"])
        for ids, rows in ((("a","a"), []), (("a","b"), [("0","c","abstain")]),
                          (("a","b"), [("0","a","abstain")]*2),
                          (("a",None), [("0","a","missing")])):
            with self.assertRaises(ValueError):
                l.agreement("comparison", ["0"], {"0":ids}, rows)
        with self.assertRaises(ValueError):
            l.agreement("comparison", ["0"], {}, [])


if __name__ == "__main__":
    unittest.main()
