"""SYNTHETIC DATA. Never open external records, a model service or real code."""
from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import response_lab as r


class ReceiptTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.slots, cls.bundle = r.prepare("label")
        cls.full = r.fabricate(cls.slots, "label")
        cls.first = cls.slots[0]
        cls.body = r.envelope(cls.first)

    def project(self, rows, seal=None):
        if seal is None:
            seal = r.receipt(self.source, rows)
        return r.reconcile(self.source, self.slots, rows, seal)

    def test_scope(self):
        self.assertEqual(r.TAG, "SYNTHETIC DATA")
        self.assertEqual(r.digest(r.configuration()), r.PIN)
        with self.assertRaises(ValueError):
            r.prepare("ARCHIVAL STUDY")
        for s in self.slots:
            request = json.loads(s.body)
            self.assertEqual(set(request), {"options", "messages", "model", "stream",
                                            "format", "keep_alive"})
            self.assertIs(request["stream"], False)
            m, = request["messages"]
            self.assertEqual(m["role"], "user")
            self.assertEqual(self.bundle[2][s.uid], r.sha(s.body))

    def test_each_changed_raw_event_or_truncation_breaks_the_seal(self):
        seal = r.receipt(self.source, self.full)
        for i, e in enumerate(self.full):
            rows = self.full[:i]+(replace(e, raw=e.raw+b" "),)+self.full[i+1:]
            for variant in (rows, self.full[:i]):
                with self.assertRaisesRegex(ValueError, "broken raw receipt"):
                    self.project(variant, seal)

    def test_a_new_checksum_cannot_repair_structural_errors(self):
        for i, changes in (
                (0, dict(domain="ARCHIVAL STUDY")), (0, dict(phase="send")),
                (0, dict(raw=b"")), (1, dict(uid=self.slots[1].uid)),
                (1, dict(profile=r.ZERO)), (1, dict(request=r.ZERO)),
                (1, dict(raw=self.slots[1].body)), (1, dict(code=200)),
                (1, dict(ms=0, utc=r.timestamp(0))), (1, dict(ms=True)),
                (1, dict(utc=r.timestamp(2))),
                (2, dict(ms=60001, utc=r.timestamp(60001))),
                (3, dict(ms=14400000, utc=r.timestamp(14400000)))):
            with self.subTest(i=i, fields=list(changes)), self.assertRaises(ValueError):
                bad = replace(self.full[i], **changes)
                self.project(self.full[:i]+(bad,)+self.full[i+1:])

    def test_all_raw_row_deletions_swaps_and_duplicates(self):
        for i, event in enumerate(self.full):
            a, b = self.full[:i], self.full[i+1:]
            with self.assertRaises(ValueError):
                self.project(a+b)
            with self.assertRaises(ValueError):
                self.project(a+(event, event)+b)
            if b:
                with self.assertRaises(ValueError):
                    self.project(a+(b[0], event)+b[1:])

    def test_changed_frozen_slots(self):
        seal = r.receipt(self.source, self.full)
        for kwargs in (dict(count=410), dict(body=b"missing"), dict(model="other"),
                       dict(uid=self.slots[1].uid), dict(profile=r.ZERO)):
            altered = (replace(self.first, **kwargs),)+self.slots[1:]
            with self.assertRaisesRegex(ValueError, "changed synthetic plan"):
                r.reconcile(self.source, altered, self.full, seal)

    def test_malformed_response_is_unknown_even_under_status_200(self):
        for raw in (b"", self.body[:-1], self.body + self.body,
                    b'{"model":"duplicate",'+self.body[1:], b'{"error":"no"}',
                    b'{"done":NaN}', b"null", b"[]", b"\xff", b'{"other":1}',
                    self.body.replace(b'"role":', b'"role":"user","role":'),
                    self.body.replace(b'"content":"', b'"content":"\\ud800')):
            with self.subTest(raw=raw):
                content, why = r.interpret(self.first, 200, raw)
                self.assertIsNone(content)
                self.assertNotEqual(why, "terminal")
        for code in (None, 404, 503, True, 200.0):
            self.assertEqual(r.interpret(self.first, code, self.body), (None, "transport"))

    def test_unfinished_or_other_nonterminals(self):
        body = json.loads(self.body)
        for k, vs in dict(model=["unlocked"], done=[0, 1, False, "true"],
                          done_reason=["", "length", None, "other"],
                          eval_count=[None, True, 25, 0, 3.5],
                          prompt_eval_count=[401, 0, 400.0, True],
                          context=[[1]], error=["outage"],
                          message=[None, {}, [], dict(role="user", content='"A"'),
                                   dict(body["message"], thinking="extra"),
                                   dict(body["message"], tool_calls=[{}]),
                                   dict(body["message"], content=None)]).items():
            for value in vs:
                x = r.wire({**body, k: value})
                with self.subTest(k=k, value=value):
                    self.assertIsNone(r.interpret(self.first, 200, x)[0])

    def test_valid_envelope_invalid_inner_content_continues(self):
        for value in ("", "A", '"a"', '["A"]', 'null', "true", "bad JSON", '"A" "B"', '"X"'):
            raw = r.envelope(self.first, value, limit=True)
            rows = self.full[:2]+(replace(self.full[2], raw=raw),)+self.full[3:]
            proj, why = self.project(rows)
            self.assertIsNone(why)
            self.assertEqual(proj[0]["state"], "completed")
            self.assertEqual(r.category(proj[0]["content"], self.first.uid[-2:]), "invalid")
            self.assertEqual(proj[1]["state"], "completed")

    def test_json_whitespace_and_escapes_are_decoded_exactly_once(self):
        for val in (' "A" \n', '"\\u0041"', '"B"', '"\\u0042"'):
            label, why = r.interpret(self.first, 200, r.envelope(self.first, val, limit=True))
            self.assertEqual(why, "terminal")
            self.assertEqual(r.category(label, "00"),
                             "previous" if json.loads(val) == "A" else "merged")

    def test_all_five_stops_at_every_slot(self):
        for kind in ("interrupted", "ambiguous", "budget", "mismatch", "broken"):
            for i in range(len(self.slots)):
                events = r.fabricate(self.slots, "label", stop=i, cause=kind)
                answers, reason = self.project(events)
                self.assertTrue(reason)
                state = {"interrupted": "interrupted", "budget": "unsent"}.get(kind, "unknown")
                self.assertEqual([a["state"] for a in answers],
                                 ["completed"]*i+[state]+["unsent"]*(15-i))
                self.assertTrue(all(a["content"] is None for a in answers[i:]))
                # Any next send, including another attempt at the stopped UID, must fail.
                for extra in (self.full[3*i:3*i+3], self.full[3*i+3:]):
                    if extra:
                        with self.assertRaisesRegex(ValueError, "after stop"):
                            self.project(events+extra)

    def test_terminal_ambiguity_propagates_to_gain_and_provenance(self):
        clean = r.outcome()
        valid = r.outcome(stop=15, cause="valid_limit")
        self.assertEqual(clean["gain"], ["0", "0"])
        self.assertEqual(clean["projection_root"], valid["projection_root"])
        self.assertNotEqual(clean["raw_root"], valid["raw_root"])
        self.assertEqual(r.outcome(stop=15, cause="invalid")["gain"], ["-1/8", "-1/8"])
        self.assertEqual(r.outcome(stop=0, cause="invalid")["gain"], ["1/8", "1/8"])
        ambiguous = r.outcome(stop=15, cause="ambiguous")
        broken = r.outcome(stop=15, cause="broken")
        self.assertEqual(ambiguous["projection_root"], broken["projection_root"])
        self.assertNotEqual(ambiguous["raw_root"], broken["raw_root"])
        self.assertEqual((ambiguous["send_records"], ambiguous["charges"]), (15, 16))
        for key in ("interrupted", "ambiguous", "budget", "mismatch", "broken"):
            self.assertEqual(r.outcome(stop=15, cause=key)["gain"], ["-1/8", "0"])

    def test_mixed_projection_against_all_draft_uids_and_permutations(self):
        exact = r.outcome("mixed")
        self.assertEqual(exact["states"], dict(previous=120, merged=120))
        rows = r.order_check()["order_comparison"]
        self.assertEqual(rows["selection"]["projection_root"], exact["projection_root"])
        self.assertEqual(len({v["projection_root"] for v in rows.values()}), 4)
        for key, n in dict(selection=0, roster=12, canonical_keys=16, first_message=16).items():
            self.assertEqual(rows[key]["repositories"], n)
            self.assertEqual(rows[key]["replies"], 8*n)
            self.assertEqual(rows[key]["gain"], ["0", "0"])

    def test_both_receipt_tables_against_replay(self):
        doc = Path(__file__).with_name("DESIGN_HARDENING.md").read_text()
        section = doc.split("## Which response can be scored?\n",1)[1].split("\n## ",1)[0]
        tables = [b.splitlines()[2:] for b in section.split("\n\n") if b.startswith("| ")]
        self.assertEqual(len(tables),2)

        def gain(row):
            a,b = [f"{float(Fraction(x)*100):g}".replace("-","−") for x in row["gain"]]
            return a if a == b else f"{a} to {b}"

        self.assertTrue(self.slots[-1].uid.endswith(".shown.10"))
        expected = []
        for cause,desc in ((None,'Complete, content is the JSON string `"A"`'),
                           ("valid_limit","Same content at the 24-token output cap"),
                           ("invalid","Complete at the cap, content is the bare letter `A`"),
                           ("broken","Envelope itself lacks its closing byte"),
                           ("mismatch","Prompt count differs by one"),
                           ("ambiguous","Intent without a known send, with a recorded ambiguity"),
                           ("interrupted","Recorded interruption after send"),
                           ("budget","Explicit stop before intent")):
            result = r.outcome(stop=15,cause=cause) if cause else r.outcome()
            states = result["states"].copy()
            self.assertEqual(states.pop("previous"),8)
            states["merged"] -= 7
            last, = (k for k,n in states.items() if n)
            label = {"merged":"Selected merged", "invalid":"Invalid, unit loss"}.get(
                last,last.capitalize())
            if cause == "ambiguous":
                label += ", no retry"
            expected.append(f"| {desc} | {label} | {gain(result)} |")
        self.assertEqual(tables[0],expected)
        rows = r.order_check()["order_comparison"]
        labels = {"selection":"Selection rank","roster":"Roster",
                  "first_message":"First message per task","canonical_keys":"Sorted JSON keys"}
        self.assertEqual(tables[1],[
            f"| {labels[k]} | {row['repositories']} | {row['replies']} | {gain(row)} |"
            for k,row in rows.items()])


if __name__ == "__main__":
    unittest.main()
