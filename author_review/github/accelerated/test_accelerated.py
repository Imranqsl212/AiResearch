"""Offline checks on the draft, its source bindings and synthetic cases only."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import importlib
from hashlib import sha256
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent/"registration")]
import timeline as t
import chronology, ledger, estimands, coverage_flow
import protocol as p
import verify as v
from design import selection, task_bounds


class Protocol(unittest.TestCase):
    def test_schedule_ceiling_and_permutation(self):
        tasks = [f"{i:032x}" for i in range(1, 31)]
        ids = p.order(tasks)
        self.assertEqual(len(set(ids)), 120)
        self.assertEqual(ids, p.order(reversed(tasks)))
        self.assertEqual({uid[-2:] for uid in ids}, set(p.LAYOUTS))
        for cases in ([], tasks+[tasks[-1]], [tasks[0]]*2, ["not-a-code"], tasks+["f"*32]):
            with self.assertRaises(ValueError):
                p.order(cases)

    def test_layout_holds_one_factor_fixed(self):
        files = lambda k: tuple(q for _, q in p.positions(k))
        for x, y in (("00","11"), ("01","10")):
            self.assertEqual(files(x), files(y))
            self.assertNotEqual(p.category('"A"', x, completed=True), p.category('"A"', y, completed=True))
        for x, y in (("00","01"), ("10","11")):
            self.assertNotEqual(files(x), files(y))
            self.assertEqual(p.category('"A"', x, completed=True), p.category('"A"', y, completed=True))

    def test_exact_contents_and_no_truncation(self):
        texts = ["opaque input", "API", "value = 'π'\n", "value = '\\t'\r\n"]
        for layout in p.LAYOUTS:
            rendered = p.render(*texts, layout)
            data = json.loads(rendered.removeprefix(p.PROMPT))
            self.assertEqual(set(data), {"requirement", "api", "candidates"})
            self.assertEqual([data["requirement"], data["api"]], texts[:2])
            for entry in data["candidates"]:
                selected = p.category(json.dumps(entry["label"]), layout, completed=True)
                self.assertEqual(entry["source"], {p.P:texts[2],p.M:texts[3]}[selected])
        for bad in ("", " ", None, "x\0", texts[-1]):
            with self.assertRaises(ValueError):
                p.render("s","a",bad,texts[-1],"11")

    def test_decoding(self):
        self.assertIsNone(p.category(None, "00", completed=False))
        self.assertIsNone(p.category('"A"', "00", completed=False))
        with self.assertRaises(ValueError):
            p.category(None, "00", completed="false")
        for bad in ('', "A", '" A "', '"b"', '"A" extra', '["A"]', '{}', '"', 'null', 0, None):
            self.assertEqual(p.category(bad, "00", completed=True), p.I)
        self.assertEqual(p.category(' "B"\n', "11", completed=True), p.P)

    def test_null_content_changes_loss_only_on_completion(self):
        # Both files pass. A verified null reply must still incur unit interface loss.
        def bounds(done):
            choices = [p.P]*3 + [p.category(None, "11", completed=done)]
            return p.gain_bounds(0,0,choices)[p.P]
        self.assertEqual(bounds(True), (F(-1,4), F(-1,4)))
        self.assertEqual(bounds(False), (F(-1,4), 0))

    def test_every_outcome_and_decision_pattern(self):
        n = 0
        for old, new in product((0,1,None), repeat=2):
            for choices in product((p.P,p.M,p.I,None), repeat=4):
                out = p.gain_bounds(old, new, choices)
                self.assertEqual(out[p.P], task_bounds(old,new,choices))
                swap = tuple({p.P:p.M,p.M:p.P,p.I:p.I,None:None}[c] for c in choices)
                self.assertEqual(out[p.M], task_bounds(new,old,swap))
                self.assertTrue(-1 <= out["balanced"][0] <= out["balanced"][1] <= F(1,2))
                n += 1
        self.assertEqual(n, 2304)

    def test_constant_policies(self):
        choices = lambda c: [p.category(json.dumps(c), k, completed=True) for k in p.LAYOUTS]
        first = [p.positions(k)[0][1] for k in p.LAYOUTS]
        second = [p.positions(k)[1][1] for k in p.LAYOUTS]
        for strategy in (choices("A"), choices("B"), first, second):
            for old, new in product((0,1,None), repeat=2):
                self.assertEqual(p.gain_bounds(old,new,strategy)["balanced"], (0,0))
        self.assertEqual(p.gain_bounds(None,None,[p.P]*4)[p.P], (0,0))
        self.assertEqual(p.gain_bounds(1,0,[p.M]*3+[p.I])[p.P], (F(3,4), F(3,4)))


class Routing(unittest.TestCase):
    def test_unresolved_rank_blocks_lower_rank(self):
        ranks = selection([(7, i, f"{i:040x}") for i in range(1, 4)])
        a,b,c = [r[-1] for r in ranks]
        visits,chosen,state = p.screen([7,9], ranks, {a:"excluded", b:"unresolved"}, issued=[a,b])
        self.assertEqual(visits, [a,b])
        self.assertEqual(chosen, {})
        self.assertEqual(state, {7:"unresolved",9:"no_ranked_input"})
        with self.assertRaises(ValueError):
            p.screen([7], ranks, {a:"eligible",c:"eligible"}, issued=[a,c])
        self.assertEqual(p.screen([7], ranks, {a:"excluded",b:"eligible"}, issued=[a,b])[1], {7:b})
        with self.assertRaises(ValueError):
            p.screen([7], ranks[::-1], {}, issued=[])

    def test_early_stop_distinguishes_no_assignment_and_no_reply(self):
        ranks = selection([(i, 1, f"{i:040x}") for i in (7,9)])
        a,b = [r[-1] for r in ranks]
        self.assertEqual(p.screen([7,9], ranks, {}, issued=[a]),
                         ([a], {}, {7:"unresolved", 9:"unassigned_at_stop"}))
        for assigned,decisions in (([b],{}), ([a],{b:"excluded"}), ([a,a],{}), ([a]*61,{})):
            with self.assertRaises(ValueError):
                p.screen([7,9], ranks, decisions, issued=assigned)

    def test_review_budget_in_original_order(self):
        ids = tuple(range(30,0,-1))
        ranks = selection([(r,i,f"{10*r+i:040x}") for r in ids for i in range(1,6)])
        excluded = {row[-1]:"excluded" for row in ranks if row[1]<=2}
        issued = [r[-1] for n in range(1,3) for r in reversed(ranks) if r[1]==n]
        visits,chosen,state = p.screen(ids, ranks, excluded, issued=issued)
        self.assertEqual(len(visits), 60)
        self.assertEqual(set(state.values()), {"review_ceiling"})
        self.assertEqual(chosen, {})
        self.assertEqual(visits, [r[-1] for n in range(1,3) for r in reversed(ranks) if r[1]==n])


class Portable(unittest.TestCase):
    def test_unfiled_packet_and_tampering(self):
        spec = v.load((HERE/"manifest.json").read_bytes())
        with patch.object(v,"historical",side_effect=AssertionError("requires historical data")):
            v.verify_packet(spec)
            for key in ("public_id","collection_authorized","recruitment_authorized","submission_authorized"):
                with self.assertRaises(ValueError):
                    v.verify_packet(spec | {key: "active"})
            altered = deepcopy(spec)
            altered["request"]["options"]["temperature"] = 1
            altered["draft_design_sha256"] = v.digest(v.design_bytes(altered))
            with self.assertRaises(ValueError):
                v.verify_packet(altered)
            with self.assertRaises(ValueError):
                v.verify_packet(spec | {"draft_material_sha256":{}})
            with self.assertRaises(ValueError):
                v.verify_packet(spec | {"required_evidence":{}})


class Calendar(unittest.TestCase):
    def test_archival_vs_future_clocks(self):
        d = timedelta(days=1)
        for approval in (datetime(2027,1,1,tzinfo=t.UTC), datetime(2027,1,17,23,59,tzinfo=t.UTC)):
            start, end = p.frame(approval)
            self.assertEqual(end-start, 334*d)
            self.assertLess(end, approval)
        self.assertEqual(t.window('analysis')[0]-t.window('acquire')[0], 70*d)
        self.assertEqual(t.window('analysis')[1]-t.window('acquire')[0], 77*d)
        self.assertEqual(datetime(2028,5,1,tzinfo=t.UTC)-t.window('analysis')[0], 385*d)
        self.assertEqual(datetime(2028,3,1,tzinfo=t.UTC)-t.window('requests')[0], 345*d)
        for day in (datetime(2027,1,18,tzinfo=t.UTC), datetime(2027,1,10),
                    datetime(2027,2,1,tzinfo=t.UTC), None):
            with self.assertRaises(ValueError):
                p.frame(day)

    def test_pending_or_late_approval_cannot_backdate(self):
        for stage in ('A','B'):
            lo, hi = t.window(stage)
            point = hi-timedelta(microseconds=1)
            local = timezone(timedelta(hours=6))
            args = dict(submitted=lo, approved=lo, public=point, verified=point.astimezone(local))
            self.assertEqual(t.receipt(stage,**args), point)
            for change in (dict(approved=None),dict(verified=hi),dict(approved=hi),
                           dict(verified=lo),dict(public=lo-timedelta(seconds=1))):
                with self.assertRaises(ValueError):
                    t.receipt(stage, **(args | change))

    def test_no_gaps_or_late_opening(self):
        events = {s:t.window(s)[0] for s in t.WINDOWS if s!='events'}
        sequence = t.verify_sequence(events)
        for earlier, later in zip(sequence, sequence[1:]):
            self.assertEqual(t.window(earlier)[1], t.window(later)[0])
        for stage in sequence:
            with self.assertRaises(ValueError):
                t.verify_sequence(events | {stage:t.window(stage)[1]})
            with self.assertRaises(ValueError):
                t.verify_sequence({k:v for k,v in events.items() if k!=stage})

    def test_clock_order_across_closed_history(self):
        start, end = t.window('events')
        sec = timedelta(seconds=1)
        args = dict(approved=t.window('A')[0], issue=start, pr=start+5*sec,
                    merge=end-sec,closure=end-sec, authority=start-sec,statement=start,
                    paragraph=start,api=start, revisions={'v':(start+sec,start+2*sec,())},
                    unique_closing=True,no_reopening=True,full_history=True)
        self.assertEqual(chronology.validate(**args), (start+sec, ('v',)))
        for changes in (dict(no_reopening=False),dict(unique_closing=False),dict(closure=end),
                        dict(issue=start-sec),dict(statement=start+sec),dict(full_history=False),
                        dict(revisions={'v':(start+sec,start+2*sec,(start,))})):
            with self.assertRaises(ValueError):
                chronology.validate(**(args | changes))

    def test_coverage_cutoff_and_cursor(self):
        from dataclasses import replace
        c = coverage_flow
        a = t.window('A')[0]
        first, last = t.window('acquire')
        start, end = t.window('events')
        page = c.Page(1,None,"b",first,"a"*64,((7,end),(6,start)))
        tail = c.Page(1,"b",None,first,"c"*64,((5,start),))
        def read(*pages):
            return c.listing(a,1,pages,verified=True)
        self.assertEqual(read(page,tail),((1,6),(1,5)))
        self.assertIsNone(read(page))
        for bad in (dict(cursor="c"),dict(following="b"),dict(retrieved=last),
                    dict(rows=((6,start),)),dict(sha256="x")):
            with self.assertRaises(ValueError):
                read(page,replace(tail,**bad))

    def test_drift_cannot_create_an_empty_or_reordered_sample(self):
        from dataclasses import replace
        c = coverage_flow
        start, end = t.window("events")
        first, last = t.window("acquire")
        page = c.Page(1, None, None, first,"a"*64,((7,end),(3,start),(4,start)))
        again = replace(page, retrieved=first+timedelta(hours=2), rows=((4,start),(3,start)))
        def compare(other):
            return c.stable_listing(t.window("A")[0],1,[page],other,verified=True)
        self.assertEqual(compare([again]), ((1,4),(1,3)))
        self.assertIsNone(compare([]))
        self.assertIsNone(compare([replace(again,rows=())]))
        self.assertIsNone(compare([replace(again,rows=((4,start+timedelta(seconds=1)),(3,start)))]))
        self.assertIsNone(compare([replace(again,rows=((4,start),))]))

    def test_local_vs_global_gaps(self):
        ids=range(1,31)
        listings={i:() for i in ids} | {1: ((1,8),(1,7)),2:((2,3),)}
        decisions={i:{} for i in ids} | {1:{(1,8):"pass",(1,7):"gap"},2:{(2,3):"pass"}}
        flow=coverage_flow.frame_flow(ids,listings,decisions,global_stop=False)
        self.assertEqual(flow["unavailable"],[1])
        self.assertEqual(flow["structural"],((2,3),))
        del decisions[30]
        self.assertIsNone(coverage_flow.frame_flow(ids,listings,decisions,global_stop=True)["structural"])
        with self.assertRaises(ValueError):
            coverage_flow.frame_flow(ids,listings,decisions,global_stop=False)

    def test_kit_binding(self):
        for module in (chronology.protocol,ledger.p,estimands.protocol,coverage_flow.p):
            self.assertIs(module, p)
        self.assertEqual(Path(p.__file__).resolve(), HERE/'protocol.py')
        codes = [f'{j:032x}' for j in range(5)]
        order = p.order(codes)
        key = lambda u: (sha256(('gh-archive-2027-v1|'+u).encode('ascii')).digest(),u)
        self.assertEqual(order, sorted(order,key=key))

    def test_workload_limits(self):
        caps = v.load((HERE/'manifest.json').read_bytes())['ceilings']
        self.assertEqual(caps['selected']*4, caps['requests'])
        self.assertEqual(caps['requests']*caps['seconds_per_request'],caps['accelerator_hours']*3600)
        self.assertEqual(caps['selected']*4*2*2,caps['test_invocations'])
        self.assertEqual(caps['test_invocations']*caps['seconds_per_test'],caps['test_hours']*3600)
        self.assertEqual(sum(caps['phase_hours'].values()),caps['participant_hours'])
        self.assertEqual(caps['individual_hours']*20, caps['participant_hours'])


class Gain(unittest.TestCase):
    def test_partition_sums_against_exhaustive_loss_enumeration(self):
        seen = 0
        for old, new in product((0,1,None),repeat=2):
            for choices in product((p.P,p.M,p.I,None), repeat=4):
                rows = list(p.contributions(old,new,choices))
                expected = p.gain_bounds(old,new,choices)
                for i, key in enumerate((p.P,'balanced')):
                    values = [sum(r[i] for r in row.values()) for row in rows]
                    self.assertEqual((min(values),max(values)),expected[key])
                seen += 1
        self.assertEqual(seen,2304)

    def test_unknown_task_width(self):
        self.assertIsNone(t.unobserved_envelope(0,0,0))
        for n in range(1,31):
            for m in range(n+1):
                lo,hi=t.unobserved_envelope(n,m,0)
                self.assertEqual((hi-lo)*100, F(200*m,n))
        self.assertEqual(t.unobserved_envelope(5,1,F(1,2)),(F(-1,10),F(3,10)))
        for data in ((True,0,0),(0,1,0),(30,30,1),(31,2,0)):
            with self.assertRaises(ValueError):
                t.unobserved_envelope(*data)


def load_tests(loader, suite, pattern):
    # The three modules with version-specific imports have already bound locally.
    for name in ('design','duplicates','revision','estimands','ledger','paired','verdicts'):
        suite.addTests(loader.loadTestsFromModule(importlib.import_module('test_'+name)))
    return suite


if __name__ == "__main__":
    unittest.main()
