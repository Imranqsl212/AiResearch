"""The November replay must never relax live December source bindings."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from experiments import runner_history_panel, runner_history_panel_v2
from tests.test_quix_rule_omission import november_materials


class HistoricalSourceTests(unittest.TestCase):
    def test_substituted_november_source_fails(self):
        with TemporaryDirectory() as tmp:
            candidate = Path(tmp) / "altered.py"
            snapshot = Path(__file__).resolve().parents[1] / "analysis/source_snapshots/checker_timing_pilot_20261124.py"
            candidate.write_bytes(snapshot.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "November source binding mismatch"):
                november_materials(candidate)

    def test_december_panels_reject_november_checker(self):
        for panel in (runner_history_panel, runner_history_panel_v2):
            with self.subTest(panel=panel.__name__), TemporaryDirectory() as tmp:
                tree = Path(tmp)
                for name in panel.SOURCES:
                    source = panel.ROOT / name
                    if name == "experiments/checker_timing_pilot.py":
                        source = panel.ROOT / "analysis/source_snapshots/checker_timing_pilot_20261124.py"
                    (tree / name).parent.mkdir(parents=True, exist_ok=True)
                    (tree / name).write_bytes(source.read_bytes())
                with patch.object(panel, "ROOT", tree), self.assertRaisesRegex(ValueError, "source"):
                    panel.freeze(check=True)
