"""Offline checks on the draft, its source bindings and synthetic cases only."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import protocol as p
import verify as v
from design import selection, task_bounds


class Protocol(unittest.TestCase):
    def test_calendar(self):
        for day, expected in ((1, "2027-08-01"), (28, "2027-08-28")):
            approval = datetime(2027, 2, day, 23, 59, 59, tzinfo=timezone.utc)
            start, end = p.frame(approval)
            self.assertTrue(start > approval and start.hour == start.minute == 0)
            self.assertEqual(end - start, timedelta(days=180))
            self.assertEqual(str(end.date()), expected)
        for dt in (datetime(2027, 3, 1, tzinfo=timezone.utc), datetime(2027, 2, 5),
                   datetime(2026, 2, 5, tzinfo=timezone.utc)):
            with self.assertRaises(ValueError):
                p.frame(dt)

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
        for assigned,decisions in (([b],{}), ([a],{b:"excluded"}), ([a,a],{}), ([a]*121,{})):
            with self.assertRaises(ValueError):
                p.screen([7,9], ranks, decisions, issued=assigned)

    def test_review_budget_in_original_order(self):
        ids = tuple(range(30,0,-1))
        ranks = selection([(r,i,f"{10*r+i:040x}") for r in ids for i in range(1,6)])
        excluded = {row[-1]:"excluded" for row in ranks if row[1]<=4}
        issued = [r[-1] for n in range(1,5) for r in reversed(ranks) if r[1]==n]
        visits,chosen,state = p.screen(ids, ranks, excluded, issued=issued)
        self.assertEqual(len(visits), 120)
        self.assertEqual(set(state.values()), {"review_ceiling"})
        self.assertEqual(chosen, {})
        self.assertEqual(visits, [r[-1] for n in range(1,5) for r in reversed(ranks) if r[1]==n])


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


class Draft(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = v.load((HERE/"schema.json").read_bytes())["fields"]
        cls.draft = v.load(v.ANSWERS.read_bytes())
        cls.roster = v.historical()[1]
        cls.ids = v.load((HERE/"identity.json").read_bytes())

    def test_full_receipt(self):
        self.assertTrue(v.verify().startswith(b"UNFILED"))
        self.assertEqual(sum(x["type"]=="file-input" for x in self.schema.values()),6)

    def test_design_precedes_index_form_and_receipts(self):
        m = v.load((HERE/"manifest.json").read_bytes())
        payload = v.design_bytes(m)
        self.assertEqual(v.digest(payload), m["draft_design_sha256"])
        for group in m["required_evidence"].values():
            for field in group:
                group[field] = "synthetic receipt"
        m["draft_material_sha256"]["osf_answers.json"] = "synthetic form"
        self.assertEqual(v.design_bytes(m), payload)
        m["request"]["options"]["seed"] += 1
        self.assertNotEqual(v.design_bytes(m), payload)

    def test_bad_option_id_shape_and_attachment(self):
        for key, new in (("344-32", ["invented"]), ("344-44", ""),
                         ("344-42", ["attachment"]), ("344-17", "descriptive")):
            doc = deepcopy(self.draft)
            doc["registration_responses"][key] = new
            with self.assertRaises(ValueError):
                v.form(doc, self.schema)
        with self.assertRaises(ValueError):
            v.form(dict(self.draft, id="xq6eu"), self.schema)
        with self.assertRaises(ValueError):
            v.load('{"id":1,"id":2}')

    def test_transfer_and_duplicate_detection(self):
        for i,key,x in ((3,"id",123), (0,"id",True), (0,"id",self.ids[1]["id"]),
                        (0,"status","unresolved"), (1,"full_name","other/group")):
            rows = deepcopy(self.ids)
            rows[i][key] = x
            with self.assertRaises(ValueError):
                v.identities(self.roster,rows)

    def test_forbid_activating_this_draft(self):
        original = Path.read_bytes
        for key, value in (("collection_authorized", True), ("public_id", "xq6eu"),
                           ("submission_authorized",0), ("recruitment_authorized",True)):
            def altered(path):
                body = original(path)
                if path.name != "manifest.json":
                    return body
                return json.dumps(dict(json.loads(body), **{key:value})).encode()
            with patch.object(Path, "read_bytes", altered), self.assertRaisesRegex(ValueError,"permissions"):
                v.verify()


if __name__ == "__main__":
    unittest.main()
