"""Self-contained synthetic suite. No issue search, candidate execution, model or OSF calls."""
from dataclasses import replace
from datetime import timedelta
import json
from pathlib import Path
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_public as c
import contrast
import diagnostics
import oracles as o
import protocol as p
import provenance
import test_contrast, test_diagnostics, test_oracles, test_provenance
import timeline
import tokens

CODE = "a"*32


def synthetic():
    t = test_provenance
    row = t.source()
    for key, tree in row["trees"].items():
        tree["tests/test_old.py"] = t.blob(
            "from fiction.sample import f\ndef test_old():\n    assert f(0) >= 0\n")
        if key != t.BASE:
            tree[t.TEST] = t.blob(
                "from fiction.sample import f\ndef test_new():\n    assert f(1) == 2\n")
    return provenance.validate(row)


class Pipeline(unittest.TestCase):
    def test_version(self):
        spec = c.read((HERE/"manifest.json").read_bytes())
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

    def test_only_issue_changes(self):
        case = replace(synthetic(), body="When calling f @person see https://example.org #15")
        tests, msgs = p.displays(case)
        self.assertEqual(tests["primary"]["name"], "test_new")
        self.assertEqual(tests["secondary"]["name"], "test_old")
        self.assertEqual(len(set(msgs.values())),8)
        for layout in p.LAYOUTS:
            a,b = [json.loads(msgs[arm,layout].removeprefix(p.PROMPT)) for arm in p.ARMS]
            self.assertIsNone(a.pop("issue"))
            self.assertEqual(b.pop("issue")["body"],"When calling f [ref] see [ref] [ref]")
            self.assertEqual(a,b)
            for k,row in enumerate(a["candidates"]):
                label,file = p.positions(layout)[k]
                self.assertEqual(row,dict(label=label,source=(
                    case.before if file=="previous" else case.after).decode()))
                self.assertNotIn("test_new",row["source"])
        for body in ("test_new", "assert f(1) == 2", "diff --git a b", "@user", "<|im_end|>"):
            with self.assertRaises(o.Ineligible):
                p.displays(replace(case,body=body))

    def test_fit(self):
        class Counter:
            boundary = re.compile("<[|]")
            def count(self,s):
                return len(s)
        rows = {k:"x"*8166 for k in p.displays(synthetic())[1]}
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

    def test_rank(self):
        a = synthetic()
        b = replace(a,issue=51,pr=52,merge_sha="e"*40,revisions=("f"*40,),
                    before=a.before+b"\n")
        selected, groups = p.select([a,b], [], [])
        self.assertEqual(selected[a.repo], min((a,b),key=p.rank))
        self.assertEqual((selected,groups),p.select([b,a],[],[]))
        with self.assertRaises(ValueError):
            p.select([a],[],[a.repo])
        with self.assertRaises(ValueError):
            p.select([a,a],[],[])

    def test_projection_to_estimate(self):
        case = synthetic()
        tests, _ = p.displays(case)
        schedule = p.order([CODE])
        records = []
        for uid in schedule:
            _, arm, bits = uid.split(".")
            label = next(x for x,file in p.positions(bits)
                         if (file=="previous") == (arm=="withheld"))
            records.append((uid,"completed",json.dumps(label)))
        actions = p.decode([CODE], records)
        self.assertEqual(actions[CODE]["shown"],["merged"]*4)
        runs = test_oracles.RepeatEvidence()
        runs.test = tests["primary"]
        primary = o.reduce_test(runs.test, runs.runs())
        runs.test = tests["secondary"]
        old = o.reduce_test(runs.test, runs.runs("pass","pass"))
        lock = {CODE:(case.repo,"one")}
        results = {CODE:primary["outcomes"]}
        m = contrast.reduce_panel(lock,results,actions)
        self.assertEqual(m["panel"][contrast.PRIMARY], (1,1))
        d = diagnostics.reduce_panel(lock,results,actions,{CODE:old["outcomes"]},
                                    reasons={CODE:(primary["reasons"],old["reasons"])})
        self.assertEqual(d["switches"]["help"],4)
        self.assertEqual(d["unchanged"]["panel"][contrast.PRIMARY], (0,0))

    def test_stop_or_invalid(self):
        for raw in ('"C"', 'A', '["A"]', '{"x":"B"}', '{}', '"B" "A"', None):
            self.assertEqual(p.category(raw,"00"), "invalid")
        self.assertEqual(p.category(' "B"\n',"11"), "previous")
        ids = p.order([CODE])
        self.assertEqual(len(set(ids)),8)
        good = [(uid,"completed",'"A"') for uid in ids]
        partial = [good[0],(ids[1],"unknown",None)] + [(uid,"unsent",None) for uid in ids[2:]]
        self.assertEqual(sum(r.count(None) for r in p.decode([CODE],partial)[CODE].values()),7)
        for ledger in (good[1:], good+[good[-1]], [good[1]]+good[1:], partial[:2]+good[2:]):
            with self.assertRaises(ValueError):
                p.decode([CODE], ledger)
        for codes in ([CODE,CODE],["1"],[f"{i:032x}" for i in range(31)]):
            with self.assertRaises(ValueError):
                p.order(codes)
        self.assertEqual(p.decode([],[]),{})


def load_tests(loader, tests, pattern):
    for module in (test_provenance, test_oracles, test_contrast, test_diagnostics):
        tests.addTests(loader.loadTestsFromModule(module))
    return tests


if __name__ == "__main__":
    unittest.main()
