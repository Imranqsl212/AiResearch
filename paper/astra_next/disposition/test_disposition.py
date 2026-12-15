"""Synthetic journals only. No model, uncommitted records, or scored results."""
from contextlib import ExitStack
from datetime import datetime
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import audit
from .schedule import Journal, disposition, interrupted
from ..usage import reader
from ..usage.test_usage import fixture, lines, stamp


def instant(t):
    return datetime.fromisoformat(stamp(t))


def wave(name, n, intervals, cap=None):
    h = dict(wave=name, maximum_output_tokens=cap or n*32, frozen_utc=stamp(-1))
    receipts = [reader.Receipt(instant(a), instant(b), 100000, 17, 4, "stop", "3.11.0", 0, 0, 0)
                for a,b in intervals]
    full = len(receipts) == n
    return reader.Wave(h, name[-1], None, [None]*n, receipts or None, "a"*64 if full else None)


class PrefixTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = fixture(self.root, "extra_g", [(1,2), (3,4), (5,6)])
        raw = gzip.decompress((self.path/"events.jsonl.gz").read_bytes())
        self.events = [json.loads(s) for s in raw.splitlines()]

    def empty(self):
        return reader.plan(self.path, {}, {})

    def test_validated_pair_and_uncertainty(self):
        receive = interrupted(self.empty(), lines(self.events[:2]))
        self.assertEqual(receive.counts(), dict(assigned=3, max_output_tokens=96, received=1, unresolved=0,
                         no_record=2, missing=2, input_tokens=20, output_tokens=10, client_us=990000))
        start = self.events[2]
        uncertain = dict(start, status="uncertain", reason="TimeoutError", finished_utc=stamp(4))
        for tail in ([], [uncertain]):
            prefix = interrupted(self.empty(), lines(self.events[:3]+tail))
            self.assertEqual(prefix.terminal_error, bool(tail))
            self.assertEqual(prefix.intervals()[-1], (instant(3),instant(4 if tail else 3)))
            self.assertEqual((prefix.counts()["received"],prefix.counts()["unresolved"],
                              prefix.counts()["no_record"]), (1,1,1))

    def test_no_silent_shortening(self):
        e = self.events
        invalid = dict(e[2], status="uncertain", reason="TestError", finished_utc=stamp(4))
        for raw in (b"", lines(e), lines(e[:2])[:-1], lines(e[:2])+b"{",
                    lines(e[:1]+[dict(e[1],response="tampered")]), lines(e[:3]+[invalid]+e[4:]),
                    lines(e[:2]+[dict(e[2],previous="0"*64)]), lines(e[:3]+[dict(invalid,reason=None)]),
                    lines(e[:3]+[dict(invalid,finished_utc=stamp(1))]),
                    lines([dict(e[0],position=True)]), lines(e[2:4]), lines([e[1]])):
            with self.subTest(raw=raw[:20]), self.assertRaises(ValueError):
                interrupted(self.empty(), raw)

    def test_conflicting_or_partial_archive(self):
        self.assertTrue(audit.sealed(self.path))
        reader.archive(self.path, self.empty())
        (self.path/"events.jsonl").write_bytes(lines(self.events[:2]))
        with self.assertRaises(ValueError):
            audit.sealed(self.path)
        tmp = fixture(self.root, "extra_t", [(1,2)], sealed=False)
        self.assertFalse(audit.sealed(tmp))
        (tmp/"events.jsonl.gz").write_bytes(b"broken")
        with self.assertRaises(ValueError):
            audit.sealed(tmp)

    def test_archive_changed(self):
        (self.path/"events.jsonl.gz").write_bytes(gzip.compress(lines(self.events[:2])))
        with self.assertRaises(ValueError):
            reader.archive(self.path, self.empty())

    def test_no_missing_or_drifting_snapshots(self):
        path = self.root/"store"
        path.mkdir()
        live, snap = path/"events.jsonl", self.root/"extra_g.jsonl"
        raw = lines(self.events[:2])
        live.write_bytes(raw)
        self.assertEqual(audit.journal(path,self.empty(),snap,True).prefix,raw)
        with self.assertRaises(ValueError):
            audit.journal(path,self.empty(),snap,False)
        snap.write_bytes(raw)
        self.assertEqual(audit.journal(path,self.empty(),snap,False).prefix,raw)
        self.assertEqual(audit.journal(self.root,self.empty(),snap,False).prefix,raw)
        live.write_bytes(lines(self.events[:4]))
        for writing in (True, False):
            with self.assertRaises(ValueError):
                audit.journal(path,self.empty(),snap,writing)


class TimingTests(TestCase):
    def run_pair(self,g,t,as_of=12,prior=0,unknown=None,terminal=False):
        a,b = [Journal(wave(k,2,v), b"prefix" if len(v)==1 else b"") for k,v in (("g",g),("t",t))]
        a.unresolved = unknown
        a.terminal_error = terminal
        return disposition("synthetic", [("g",0,1),("t",0,1),("g",1,2),("t",1,2)],
                           dict(g=a,t=b),stamp(3),stamp(10), None if prior is None else instant(prior),
                           instant(as_of))

    def test_all_prefixes(self):
        for n,status in enumerate(("absent","partial","partial","partial","complete")):
            data = [(1,2),(3,4),(5,6),(9,11)][:n]
            info = self.run_pair(data[::2],data[1::2])
            self.assertEqual((info["status"],info["totals"]["received"],info["totals"]["missing"]),
                             (status,n,4-n))
            # A final reply after the cutoff is valid when the last start was in time.
            self.assertEqual(info["totals"]["output_tokens"], 4*n)

    def test_deadlines_prerequisites_and_contiguity(self):
        cases = [
            ([],[],2,0), ([(1,2)],[],9,0), ([(3,4)],[],12,0), ([(1,2)],[(10,11)],12,0),
            ([(1,2)],[],12,2), ([(1,2)],[],12,None), ([],[(3,4)],12,0),
            ([(1,5)],[(4,6)],12,0), ([(1,2),(3,4)],[],12,0), ([(1,2)],[(9,13)],12,0),
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                self.run_pair(*case)
        self.assertEqual(self.run_pair([],[],3,3)["reason"],"predecessor too late")
        self.assertEqual(self.run_pair([],[],2,None)["reason"],"incomplete predecessor")
        self.assertEqual(self.run_pair([(1,2)],[],10)["status"],"partial")

    def test_uncertain_never_followed(self):
        x = (instant(1),instant(2))
        self.assertEqual(self.run_pair([],[],2,unknown=x,terminal=True)["reason"],"unresolved send")
        self.assertEqual(self.run_pair([],[],10,unknown=x)["reason"],"unresolved send")
        with self.assertRaises(ValueError):
            self.run_pair([],[],2,unknown=x)
        with self.assertRaises(ValueError):
            self.run_pair([],[(3,4)],unknown=x)


class ReleaseTests(TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(TemporaryDirectory()))
        self.here = self.root/"disposition"
        self.here.mkdir()
        self.final = self.here/"final.json"
        self.original = stack.enter_context(patch.object(audit,"audit_original"))
        self.extras = stack.enter_context(patch.object(audit,"outside"))
        stack.enter_context(patch.multiple(audit,ROOT=self.root,HERE=self.here,FINAL=self.final))
        stack.enter_context(patch.object(audit.record,"utc",return_value=stamp(60000)))

    def construct(self, mode):
        schedules = {k:[] for k in audit.EXTRA}
        draw = {"order":"ggtt"}
        at = 5
        for group,(keys,n,_) in audit.integrity.COUNTS.items():
            for k in keys:
                runs = schedules[group+"_"+k] = []
                if group != "modules":
                    runs.extend((i,i+1) for i in range(at,at+n))
                    at += n
        for _,k,a,b in audit.reissue.schedule(draw):
            schedules["reissue_"+k].extend((i,i+1) for i in range(at,at+b-a))
            at += b-a
        if mode in ("complete","partial"):
            boundaries = audit.modules.BOUNDARIES
            for i,k in audit.modules.schedule():
                n = boundaries[i+1]-boundaries[i]
                schedules[k].extend((j,j+1) for j in range(at,at+n))
                at += n
        if mode == "complete":
            for _,k in audit.bridge.schedule():
                schedules[k].extend((j,j+1) for j in range(at,at+audit.bridge.N))
                at += audit.bridge.N
        outside = {k:wave(k,1824 if k.startswith("bridge") else audit.reissue.size(k[-1]),schedules[k])
                   for k in audit.EXTRA}
        self.extras.return_value = outside, draw
        original = {name+"_"+k:wave(name+"_"+k,n,schedules[name+"_"+k],cap)
                    for name,(keys,n,cap) in audit.integrity.COUNTS.items() for k in keys}
        if mode == "partial":
            last = audit.modules.schedule()[-1][1]
            path = fixture(self.root,last,schedules[last],
                           header_change=lambda h:h.update(maximum_output_tokens=97824))
            raw = gzip.decompress((path/"events.jsonl.gz").read_bytes())
            (path/"events.jsonl").write_bytes(b"".join(raw.splitlines(keepends=True)[:-2]))
            header = json.loads((path/"freeze.json").read_bytes())
            plan = gzip.decompress((path/"plan.jsonl.gz").read_bytes())
            rows = [reader.assignment(json.loads(r),header,"g",i) for i,r in enumerate(plan.splitlines(),1)]
            original[last] = reader.Wave(header, last[-1], None, rows)

        def replay():
            # The reader returns new objects on each invocation.
            return {k:reader.Wave(w.header,w.profile,w.study,w.rows,w.receipts,w.events_sha256)
                    for k,w in original.items()}, "complete" if mode=="complete" else "partial"
        self.original.side_effect = replay
        for name, files in audit.PRODUCTS.items():
            if mode == "complete" or name == "reissue":
                for key in files:
                    (self.root/key).parent.mkdir(parents=True,exist_ok=True)
                    (self.root/key).write_text("fixture")

    def test_31_seals_and_exclusive_creation(self):
        self.construct("complete")
        states, members = audit._check(True)
        self.assertEqual(set(states.values()), {"complete"})
        self.assertEqual(len([p for p in members if p.endswith("seal.json")]),31)
        self.assertEqual(json.loads(self.final.read_bytes())["combined"]["received"],34726)
        self.assertEqual(audit.verify(),states)
        with self.assertRaises(ValueError):
            audit._check(True)

    def test_25_original_seals_and_changed_status(self):
        self.construct("absent")
        states, members = audit._check(True)
        self.assertEqual(states, dict(modules="absent",bridge="absent",reissue="complete"))
        self.assertNotIn("runs/modules_g/seal.json",members)
        self.assertIn("runs/modules_g/plan.jsonl.gz",members)
        self.assertIn("usage/partial.md",members)
        self.assertEqual(audit.required(),members)
        self.final.write_bytes(self.final.read_bytes().replace(b'"absent"',b'"complete"'))
        with self.assertRaises(ValueError):
            audit.verify()

    def test_one_sealed_module_and_one_snapshot(self):
        self.construct("partial")
        states, members = audit._check(True)
        last = audit.modules.schedule()[-1][1]
        self.assertEqual(states,dict(modules="partial",bridge="absent",reissue="complete"))
        self.assertIn("disposition/"+last+".jsonl",members)
        self.assertNotIn("runs/"+last+"/seal.json",members)
        self.assertEqual(len([p for p in members if p.endswith("seal.json")]),28)
        self.assertEqual(json.loads(self.final.read_bytes())["original"]["received"],30947)
        self.assertEqual(audit.verify(),states)
        self.assertIn("usage/partial.json",members)

    def test_stale_inference(self):
        self.construct("absent")
        (self.root/"bridge").mkdir()
        (self.root/"bridge/results.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            audit._check(True)
        self.assertFalse(self.final.exists())

    def test_interrupted_bridge_returns_ranges_only(self):
        rows = [dict(meta=dict(task="synthetic",history=i,start="A",producer="B",arm=arm,cell=c),
                     trial_id=str((i,arm,c))) for i in range(76) for arm in audit.bridge.ARMS
                for c in audit.bridge.CELLS]
        journal = Journal(wave("bridge_g",1824,[(1,2)]),lines([{},dict(finish="stop",response="KEEP")]))
        with patch.object(audit.record,"frozen",return_value=({},rows)):
            result = audit.bounds({"bridge_g":journal})["bridge_g"]
        arm = result["KS_literal"]
        self.assertEqual(set(arm),{"absent","invalid","valid","quartets","bounds"})
        self.assertEqual((arm["absent"],arm["valid"],arm["invalid"]),(303,1,0))
        self.assertEqual(arm["bounds"]["current"],[-75,76])
        self.assertEqual(arm["bounds"]["other"],[-76,76])
        self.assertEqual(arm["bounds"]["contrast"],[-151,152])


class OriginalTests(TestCase):
    """Exercise the real usage audit and record reader on miniature 27-wave archives."""

    def archive(self, missing):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(TemporaryDirectory()))
        for file in ("record.py","collect.py"):
            (self.root/file).write_bytes(b"fixture")
        study = reader.Study("new-study", "g", 2048, (("text",32,1),))
        expected = {}
        names = ["core_"+str(n) for n in range(25)]+["modules_g","modules_t"]
        for i,name in enumerate(names):
            fixture(self.root,name,[(i,i+1)],sealed=name not in missing)
            expected[name] = study,"g"
        load = reader.load
        finished = audit.record.finished
        stack.enter_context(patch.object(audit,"ROOT",self.root))
        stack.enter_context(patch.object(audit.integrity,"rosters",return_value=expected))
        self.check = stack.enter_context(patch.object(audit.integrity,"verify"))
        stack.enter_context(patch.object(reader,"load",side_effect=lambda p,m: load(p,m,expected)))
        self.closed = stack.enter_context(patch.object(audit.record,"finished",side_effect=lambda p:finished(p,self.root)))
        mode = "partial" if missing else "complete"
        files = audit.outputs(audit.report(load(self.root,mode,expected),mode))
        (self.root/"usage").mkdir()
        for name,data in files.items():
            (self.root/"usage"/name).write_bytes(data)

    def test_partial_seal_and_usage_replay(self):
        self.archive({"modules_t"})
        self.assertEqual(audit.audit_original()[1],"partial")
        self.check.assert_called_once_with(False)
        self.assertEqual(self.closed.call_count,26)
        (self.root/"usage/partial.json").write_bytes(b"{}")
        with self.assertRaises(ValueError):
            audit.audit_original()

    def test_no_weakening_with_all_seals(self):
        self.archive(set())
        self.assertEqual(audit.audit_original()[1],"complete")
        self.check.assert_called_once_with(True)
        (self.root/"runs/modules_g/seal.json").write_bytes(b"{}")
        with self.assertRaises((ValueError,KeyError)):
            audit.audit_original()

    def test_no_missing_core(self):
        self.archive({"core_9"})
        with self.assertRaisesRegex(ValueError,"missing mandatory waves"):
            audit.audit_original()
