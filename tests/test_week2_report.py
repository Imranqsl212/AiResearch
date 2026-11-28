"""Regression checks for matching, missingness and independent scoring in the weekly comparison."""
from copy import deepcopy
from itertools import product
import unittest

from analysis import week2_report as report


class Week2ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plans, old_rows, cls.grade_cal, cls.caption_cal, sources = report.original_materials(report.ANALYSIS)
        cls.originals = report.expected_assignments(plans, sources, cls.grade_cal)
        cls.first = report.original_index(cls.originals, old_rows)
        cls.plan = report.read(report.DEFAULT / "plan.json")
        cls.same_rows = [{**cls.first[report.key_for(a)], **a} for a in cls.plan["assignments"]]

    def test_unchanged_replies_keep_series_and_missingness_separate(self):
        checked = report.validate(self.plan, {"rows": self.same_rows}, self.originals, self.grade_cal, self.caption_cal)
        summary = report.summarize(self.first, checked)
        table = report.paper_rows(summary)
        self.assertEqual(table[0][1:], ["10/16", "10/16", "16", "0", "0"])
        self.assertEqual(table[1][1:], ["5/9", "5/9", "9", "0", "0"])
        self.assertEqual(table[-1][1:], ["—", "—", "0", "—", "—"])
        self.assertEqual(summary["quix"][0]["first_observed"]["upstream"]["second_only"], 3)
        self.assertEqual(summary["quix"][0]["first_observed"]["alternative"]["first_only"], 3)
        self.assertEqual(summary["quix"][0]["first_unobserved"]["both"]["complete"], 0)

    def test_opposite_discordances_leave_margins_constant(self):
        a = {"id1": report.success([True, True]), "id2": report.success([True, False])}
        b = dict(zip(a, reversed(a.values())))
        tally = report.matched(a, b)
        self.assertEqual((tally["first_only"], tally["second_only"], tally["lower"], tally["upper"]), (1, 1, 0, 0))
        with self.assertRaises(ValueError):
            report.matched(a, {"id1": a["id1"]})

    def test_bounds_match_all_completions_of_partial_pairs(self):
        for a, b, c, d in product((True, False, None), repeat=4):
            first, second = [a, b], [c, d]
            tally = report.matched({"id": report.success(first)}, {"id": report.success(second)})
            possibilities = [r for r in product((True,False), repeat=4)
                             if all(v is None or v == r[i] for i,v in enumerate(first+second))]
            effects = [int(all(r[2:])) - int(all(r[:2])) for r in possibilities]
            self.assertEqual((tally["lower"], tally["upper"]), (min(effects), max(effects)))
            self.assertEqual(tally["complete"], None not in first+second)

    def test_bindings_and_regrading_reject_changed_results(self):
        report.check_hashes(self.plan, report.ANALYSIS.parent)
        sample = deepcopy(self.same_rows)
        r = next(r for r in sample if r["study"] == report.QUIX)
        r["passed_counts"] = {}
        with self.assertRaisesRegex(ValueError, "held-out grades"):
            report.validate(self.plan, {"rows": sample}, self.originals, self.grade_cal, self.caption_cal)
        sample = deepcopy(self.same_rows)
        r = next(r for r in sample if r["study"] == report.CAPTION)
        r["prompt_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "frozen factors"):
            report.validate(self.plan, {"rows": sample}, self.originals, self.grade_cal, self.caption_cal)
        sample = deepcopy(self.same_rows)
        r = next(r for r in sample if r["study"] == report.CAPTION)
        r["status"] = "UNSTARTED"
        with self.assertRaisesRegex(ValueError, "Missing caption"):
            report.validate(self.plan, {"rows": sample}, self.originals, self.grade_cal, self.caption_cal)
        sample = self.same_rows[:-1] + self.same_rows[:1]
        with self.assertRaisesRegex(ValueError, "result rows"):
            report.validate(self.plan, {"rows": sample}, self.originals, self.grade_cal, self.caption_cal)


    def test_separate_window_and_native_identity(self):
        receipt = report.read(report.DEFAULT / "freeze.json")
        first = report.read(report.ANALYSIS / "feedback_resource_ledger_20261128/collection_status.json")
        t = receipt["frozen_at_utc"]
        usage = {field: 0 for field in report.feedback_resources.COUNTERS}
        usage.update(input_tokens=100, cached_input_tokens=50, output_tokens=9)
        entry = {"index": 1, "status": "OK", "dispatch_utc": t, "finished_utc": t,
                 "elapsed_seconds": 0.0, "native_response_sha256": "a"*64, "usage": usage}
        closure = {"reason": "SCHEDULE_COMPLETED", "closing": {**receipt["opening"], "utc": t}}
        outcomes = {k: receipt[k] for k in ("frozen_at_utc", "auth_mode", "cli_version", "plan_sha256")}
        outcomes.update(eligible_for_main_analysis=False, collection=closure, rows=[entry])
        def check(other=()):
            return report.check_collection(self.plan, outcomes, receipt, first, set(other))

        self.assertEqual(check()["tokens"]["input_tokens"], 100)
        with self.assertRaisesRegex(ValueError, "reused"):
            check([entry["native_response_sha256"]])
        entry["usage"]["cached_input_tokens"] = 101
        with self.assertRaisesRegex(ValueError, "exceeds"):
            check()
        entry["usage"]["cached_input_tokens"] = 50
        entry["dispatch_utc"] = "2000-01-01T00:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "precedes"):
            check()
        entry["dispatch_utc"] = t
        receipt["opening"]["weekly_reset_epoch"] += 1
        with self.assertRaisesRegex(ValueError, "weekly window"):
            check()


if __name__ == "__main__":
    unittest.main()
