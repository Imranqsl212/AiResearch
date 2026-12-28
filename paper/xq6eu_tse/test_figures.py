"""Offline consistency tests for the exploratory figure inputs, without ReportLab."""
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plotdata


class FigureInputs(unittest.TestCase):
    def test_equal_risk_excludes_kept_files(self):
        improved, worse, equal, total = plotdata.design()
        self.assertEqual((equal["switches"], equal["changed"], equal["calls_on_switch"]), (10,50,80))
        self.assertEqual((total["kept"], total["switches"], total["changed"]), (1210,158,840))
        self.assertEqual(F(equal["contribution_pp"]), 0)
        self.assertEqual(F(improved["contribution_pp"]) + F(worse["contribution_pp"]), F(-3,4))

    def test_project_margins(self):
        items = list(plotdata.contributions())
        values = [F(r["contribution_pp"]) for r in items]
        self.assertEqual(sum(F(r["weight"]) for r in items), 1)
        self.assertEqual((sum(v>0 for v in values), sum(v<0 for v in values), values.count(0)), (7,14,9))
        self.assertEqual(sum(values), F(-3,4))

    def test_layout_counts_use_different_units(self):
        data = list(plotdata.layout())
        self.assertEqual(len(data), 10)
        r, = [r for r in data if r["axis"] == "first"]
        self.assertEqual((r["files"], r["pairs"], r["changed_calls"], r["calls"]), (271,1368,1467,10944))
        r, = [r for r in data if r["axis"] == "label_only" and r["arm"] == "stated"]
        self.assertEqual((r["letters"], r["files"]), (298,386))

    def test_minimum_from_behavior_masks(self):
        policies = {r["policy"]: r for r in plotdata.policies()}
        masks = list(plotdata.projects())
        expected = sum(F(p["mask"].count("1"),8) * (50 if p["shared"] else 10)
                       for p in masks)/len(masks)
        self.assertEqual(expected, F(policies["rate_rule"]["stated_pct"]))
        available = F(policies["rate_rule"]["reduction_pp"])
        for p in policies.values():
            self.assertEqual(F(p["gap_pp"]) + F(p["reduction_pp"]), available)
        self.assertEqual(sum(F(policies[p]["reduction_pp"]) for p in ("olmo","rnj","gemma"))/3,
                         F(policies["panel"]["reduction_pp"]))

    def test_reject_duplicate_or_wrong_denominator(self):
        original = plotdata.rows
        table = original("presentation_transitions")
        row = next(r for r in table if r["profile"] == "panel" and r["project"] == "all")
        with patch.object(plotdata, "rows", lambda k: table if k == "presentation_transitions" else original(k)):
            table.append(row)
            with self.assertRaisesRegex(ValueError, "duplicate"):
                list(plotdata.layout())
            table.pop()
            row["checked"] = row["n"]
            with self.assertRaisesRegex(ValueError, "layout denominators"):
                list(plotdata.layout())


if __name__ == "__main__":
    unittest.main()
