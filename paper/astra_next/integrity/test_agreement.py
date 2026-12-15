"""One complete artificial schedule. Never open a live response stream."""
import sys
from unittest import TestCase
from unittest.mock import patch

from .. import panel_score
from ..record import ROOT
from . import agreement as a


class CrossChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(sys, "path", [str(ROOT/"recount_panel")]+sys.path):
            import design
            import receipts
            import counts
            from test_recount import synthetic_events, pack
        h, trials = design.load_plans()["panel_q"]
        events = list(synthetic_events(h,trials,0))
        cls.alt = receipts.verify_events(h,trials,*pack(h,events))
        with patch.object(panel_score, "finished", return_value=(
                h,[(t.row,e) for t,e in zip(trials,events[1::2],strict=True)])):
            cls.rows = panel_score.observations("q")
        cls.original = panel_score.summarize(cls.rows)
        cls.other = counts.summarize(cls.alt)

    def test_maps(self):
        self.assertEqual(a.compare_rows(self.rows,self.alt,"test"),3680)
        self.assertGreater(a.profile(self.original,self.other,"test"),1000)

    def test_swapped_slots(self):
        rev = self.rows[::-1]
        with self.assertRaises(ValueError):
            a.compare_rows(rev,self.alt,"test")

    def test_unequal_boolean(self):
        with self.assertRaises(ValueError):
            a.equal(True,1,"field")

    def test_tie_must_pool(self):
        with self.assertRaises(ValueError):
            a.rates(self.original["controls"]["map"]["tie"]["5"],
                    self.other["controls"]["map"]["tie"]["0"],"tie")

    def test_altered_distance(self):
        import copy
        bad = copy.deepcopy(self.other)
        bad["views"]["code_raw"]["contexts"][3]["nearest_errors"]["adaptive"][2] += 1
        with self.assertRaisesRegex(ValueError,"Disagreement"):
            a.profile(self.original,bad,"test")
