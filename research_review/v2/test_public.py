"""Self-contained synthetic suite. No issue search, candidate execution, model or OSF calls."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_public as c
import oracles as o
import protocol as p
import provenance
if not (HERE/'contrast.py').exists():
    sys.path.insert(1,str(HERE.parents[1]/'author_review/github/no_experts'))
import test_design_v2, test_switches, test_ledger, test_strata, test_trees
import synthetic
import contrast, diagnostics, test_contrast, test_diagnostics
import timeline
import tokens


def load_tests(loader, tests, pattern):
    for module in (test_design_v2,test_switches,test_ledger,test_strata,test_trees,test_contrast,test_diagnostics):
        tests.addTests(loader.loadTestsFromModule(module))
    return tests


class Pipeline(unittest.TestCase):
    def test_version(self):
        spec = c.read((HERE/"design.json").read_bytes())
        self.assertEqual(c.digest(c.canonical(spec)), c.DESIGN)
        self.assertEqual(spec["dates_utc_exclusive_ends"],
                         {k:list(v) for k,v in timeline.WINDOWS.items()})
        self.assertEqual(tuple(row["repo_id"] for row in spec["roster"]), provenance.FRAME)
        self.assertEqual(tokens.sha(tokens.wire(spec["profile_target"])), tokens.TARGET)
        self.assertEqual(tokens.sha(tokens.wire(spec["request"])), tokens.REQUEST)
        self.assertEqual(spec["profile_target"]["profile"]["manifest"], tokens.PIN["manifest"])
        self.assertEqual(tokens.sha(b"{{ .Prompt }}"), tokens.PIN["template"])
        self.assertEqual(spec["ceilings"]["requests"],len(p.order([f"{i:032x}" for i in range(30)])))
        self.assertEqual(spec["ceilings"]["test_invocations"], 30*2*len(o.ORDER))
        self.assertEqual(p.ARMS,contrast.ARMS)
        self.assertEqual(p.LAYOUTS,contrast.LAYOUTS)
        with self.assertRaises(ValueError):
            tokens.tokenizer(b"broken")
        with self.assertRaises(ValueError):
            tokens.framing(b"broken")

    def test_windows(self):
        z = timeline.window
        self.assertEqual(z("events"), (provenance.START,provenance.END))
        self.assertEqual((z("events")[1]-z("events")[0]).days, 334)
        self.assertEqual((z("analysis")[0]-z("acquire")[0]).days, 42)
        stamps = {k:z(k)[0] for k in timeline.WINDOWS if k!="events"}
        self.assertEqual(timeline.verify_sequence(stamps),tuple(stamps))
        for k in ("A", "B"):
            lo,hi = z(k)
            opts = dict(submitted=lo, approved=lo, public=lo, verified=hi-timedelta(seconds=1))
            self.assertEqual(timeline.receipt(k, **opts),opts["verified"])
            with self.assertRaises(ValueError):
                timeline.receipt(k, **(opts|dict(verified=hi)))
        with self.assertRaises(ValueError):
            timeline.verify_sequence({"A":z("A")[0]})

    def test_submission_window_does_not_advance_acquisition(self):
        utc=timezone.utc
        start=datetime(2026,12,27,tzinfo=utc)
        end=datetime(2027,1,18,tzinfo=utc)
        self.assertEqual(timeline.window("A"),(start,end))
        self.assertEqual(timeline.window("prepare")[0],end)
        self.assertEqual(timeline.window("acquire")[0],datetime(2027,2,1,tzinfo=utc))
        today=datetime(2026,12,27,20,tzinfo=timezone(timedelta(hours=6)))
        self.assertEqual(timeline.frame(today),timeline.window("events"))
        for t in (start-timedelta(seconds=1),end):
            with self.assertRaises(ValueError):
                timeline.check_stage("A",t)
        for stage in ("prepare","acquire","screen","B","requests","tests","analysis"):
            with self.assertRaises(ValueError):
                timeline.check_stage(stage,today)

    def test_fit(self):
        class Counter:
            boundary = re.compile("<[|]")
            def count(self,s):
                return len(s)
        rows = {k:"x"*8166 for k in ((arm,layout) for arm in p.ARMS for layout in p.LAYOUTS)}
        def fits():
            return all(r["fits"] for r in tokens.check_lengths(rows,Counter(),"(",")").values())
        self.assertTrue(fits())
        rows["shown","00"] += "x"
        self.assertFalse(fits())
        rows["shown","00"] = "<|control|>"
        with self.assertRaises(ValueError):
            fits()
        del rows["shown","00"]
        with self.assertRaises(ValueError):
            fits()

    def test_frozen_demonstrations(self):
        frozen = (HERE/"SYNTHETIC_DATA.json").read_bytes()
        self.assertEqual(synthetic.report(),frozen)
        rows = c.read(frozen)
        self.assertEqual([v["scenario"] for v in rows],list(synthetic.SCENARIOS))
        self.assertEqual(set(v["domain"] for v in rows),{"SYNTHETIC DATA"})


if __name__ == "__main__":
    unittest.main()
