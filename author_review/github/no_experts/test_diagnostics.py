"""Synthetic checks of unchanged-test coverage, counts and bounds."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnostics import reduce_panel
sys.path.pop(0)

P, M, I, U = "previous", "merged", "invalid", None


def panel(new, old, w=(P,P,P,M), s=(M,M,M,P), **kwargs):
    return reduce_panel({"x": (1,"c")}, {"x": new}, {"x": {"withheld": w, "shown": s}},
                        {"x": old}, **kwargs)


class Diagnostics(unittest.TestCase):
    def test_absence_is_outside_denominator(self):
        locked = {"a": (1,"c"), "b": (2,"d"), "c": (3,"d")}
        cases = {k: (1,0) for k in locked}
        actions = {k: {"withheld": [P]*4, "shown": [M]*4} for k in locked}
        got = reduce_panel(locked, cases, actions, {"a": None, "b": (1,0), "c": (U,0)})
        self.assertEqual(got["absent"], ("a",))
        self.assertEqual(got["unchanged"]["n"], 2)
        self.assertEqual(got["unchanged"]["panel"]["withheld_minus_shown"], (Fraction(1,2),1))
        self.assertEqual(got["paired_files"]["pass"]["pass"], 2)
        self.assertEqual(got["paired_files"]["unknown"]["fail"], 1)
        self.assertEqual(got["paired_tasks"]["fail_pass"]["fail_pass"], 1)
        self.assertEqual(got["paired_tasks"]["unknown"]["fail_pass"], 1)
        self.assertEqual(got["blockers"]["unchanged"]["unspecified"], 1)
        self.assertEqual(got["switch_bounds"]["help"], (0,4))
        self.assertEqual(got["switch_bounds"]["harm"], (0,0))
        for field in ("absent","old_failed","unknown_unchanged"):
            self.assertEqual(got["switches"][field], 4)

    def test_empty_or_absent(self):
        self.assertEqual(reduce_panel({}, {}, {}, {})["n"], 0)
        result = panel((1,0), None)
        self.assertIsNone(result["unchanged"]["panel"])
        self.assertEqual(result["switches"]["absent"], 4)
        self.assertEqual(result["switch_bounds"]["total"], (0,0))
        self.assertEqual(sum(sum(row.values()) for row in result["paired_files"].values()), 0)

    def test_invalid_missing_repeat_are_never_switches(self):
        got = panel((0,1), (0,0), (P,I,M,M), (P,M,U,P))
        for key in ("invalid_involved","unknown_decision","same_file","switch","help"):
            self.assertEqual(got["switches"][key], 1)
        self.assertEqual(got["switch_bounds"]["total"], (1,1))
        self.assertEqual(got["unchanged"]["panel"]["withheld_minus_shown"], (0,Fraction(1,4)))

    def test_counterfactual_bounds_by_direct_scoring(self):
        # All 81 missingness and verdict patterns. One shared quadruple per completion.
        for partial in product((0,1,U), repeat=4):
            result = panel(partial[:2], partial[2:])
            observed = result["switches"]
            outcomes = []
            for complete in product((0,1), repeat=4):
                if any(p is not None and p != c for p,c in zip(partial,complete)):
                    continue
                new, old = complete[:2], complete[2:]
                signs = [new[w]-new[s] for w,s in ((0,1),(0,1),(0,1),(1,0))
                         if old[w] == old[s] == 0]
                outcomes.append((signs.count(1), signs.count(-1), sum(x != 0 for x in signs)))
            for key, arr in zip(("help","harm","total"), zip(*outcomes)):
                self.assertEqual(result["switch_bounds"][key], (min(arr),max(arr)))
                if key != "total":
                    self.assertEqual(observed[key], arr[0] if U not in partial else 0)
            self.assertEqual(sum(observed[k] for k in ("unknown_primary","unknown_unchanged",
                "unknown_both","old_failed","old_pass_tie","help","harm")), 4)

    def test_reason_breakdown(self):
        got = panel((U,1), (U,U), reasons={"x": (("setup",U), ("divergent","identity"))})
        self.assertEqual(got["blockers"]["primary"]["setup"], 1)
        self.assertEqual(got["blockers"]["unchanged"]["identity"], 1)
        self.assertEqual(got["blockers"]["unchanged"]["divergent"], 1)
        self.assertEqual(got["switches"]["unknown_both"], 4)
        self.assertEqual(got["switch_bounds"]["harm"], (0,3))

    def test_reject_inconsistent_inputs(self):
        for old in (False, (), (False,1), (U,), "unknown"):
            with self.assertRaises(ValueError):
                panel((0,1), old)
        for bad in ({}, {"x": (("setup",U), U)}, {"x": ((U,U),(U,U))}):
            with self.assertRaises(ValueError):
                panel((0,1), None, reasons=bad)
        with self.assertRaises(ValueError):
            panel((0,1), (U,1), reasons={"x": ((U,U),("invented",U))})
        with self.assertRaises(ValueError):
            reduce_panel({"x": (1,"c")}, {"x": (0,1)},
                         {"x": {"withheld": [P]*4, "shown": [P]*4}}, {})


if __name__ == "__main__":
    unittest.main()
