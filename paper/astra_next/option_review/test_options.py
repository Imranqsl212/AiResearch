"""Structural checks on blank forms and reference controls. No reader responses."""
from collections import Counter
import json
from unittest import TestCase, main
from unittest.mock import patch

from . import review
from .review import base
from ..transfer.checks import checks


def fields(raw):
    head, *rows = base.rows(raw)
    return [dict(zip(head, row, strict=True)) for row in rows]


class OptionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original, cls.files = review.build()
        cls.mapping = list(review.mapping(cls.original))

    def test_replay_blank_bound_forms(self):
        self.assertEqual(review.build(), (self.original, self.files))
        base.check_archive(review.ARCHIVE, self.files)
        self.assertEqual(set(self.files), {"manifest.json", "audit/r1/r1-options.csv",
                         "audit/r2/r2-options.csv", "audit/r1/README.md", "audit/r2/README.md"})
        manifest = json.loads(self.files["manifest.json"])
        self.assertEqual(manifest["status"], "pending")
        self.assertEqual(manifest["override_call_splits"], {
            "different_defaults": 116, "same_defaults": 92, "visible": 16, "hidden": 192})
        self.assertEqual(manifest["override_labels_per_reader"], 416)
        self.assertEqual(manifest["verified_reference_receipts"], 1156)
        self.assertEqual(manifest["combined_calls_per_reader"], 578)
        for name, sha in manifest["files_sha256"].items():
            self.assertEqual(base.sha(self.files[name]), sha)

    def test_mismatched_control_and_runner_fail(self):
        cases, records, _, extra = base.read_data(review.HERE.parent)
        original = review.read_inputs(review.HERE.parent)
        target = cases[2]
        args = [target["examples"][0]["input"]]
        opt = records[target["id"]]["option"]
        kwargs = {opt["name"]: opt["values"][0]}
        key = review.reference_key(target, 1, args, kwargs)
        for bad in (dict(original, extra={}), {**original, key:{"status":"ok","output":0}},
                    {**original, key:{"status":"error"}}):
            with self.assertRaises(ValueError):
                review.audit(cases, records, extra, bad)
        with patch.dict(review.PINS, {"sandbox.py": "0"*64}):
            with self.assertRaisesRegex(ValueError, "changed input"):
                review.read_inputs(review.HERE.parent)

    def test_match_grading_universe_and_local_order(self):
        expected = {}
        for uid in base.CONTEXT:
            expected[uid] = {base.encode(inp): base.encode(pair)
                             for _, inp, pair in checks(uid)}
        self.assertEqual(sum(map(len, expected.values())), 578)
        for r in base.READERS:
            basecalls = fields(self.original[f"audit/{r}/{r}-calls.csv"])
            optioncalls = fields(self.files[f"audit/{r}/{r}-options.csv"])
            key = [k for k in fields(self.original["key.csv"]) if k["reader"] == r]
            chosen = [k for k in key if k["task"] in review.OPTIONS]
            self.assertEqual([*dict.fromkeys(o["item"] for o in optioncalls)],
                             [k["item"] for k in chosen])
            for k in key:
                item = k["item"]
                uid = k["task"]
                basic = [b for b in basecalls if b["item"]==item]
                opts = [o for o in optioncalls if o["item"]==item]
                self.assertEqual(len(opts), 26 if uid in review.OPTIONS else 0)
                got = {}
                for row in basic + opts:
                    self.assertFalse(row["x_ok"] or row["y_ok"] or row["note"])
                    pair = [None, None]
                    for side in "xy":
                        pair[int(k[side])] = json.loads(row["expected_"+side].split("=", 1)[1])
                    inp = base.encode([json.loads(row[s].split("=", 1)[1]) for s in ("args","kwargs")])
                    self.assertNotIn(inp, got)
                    got[inp] = base.encode(pair)
                self.assertEqual(got, expected[uid])
                for j, opt in enumerate(opts):
                    label = "xy"[j%2]
                    original = basic[j//2]
                    self.assertEqual(opt["args"], original["args"])
                    self.assertEqual(opt["family"], original["probe"] + "-" + label.upper())
                    self.assertEqual(opt["probe"],f"O{j+1:02}")
                    self.assertEqual(opt["expected_x"][2:], opt["expected_y"][2:])
                    self.assertEqual(opt["expected_x"][2:], original["expected_"+label][2:])

    def test_unchanged_blind_and_empty_returns_cannot_close(self):
        with self.assertRaisesRegex(ValueError, "unexposed"):
            with patch.object(type(review.ARCHIVE), "read_bytes",
                              return_value=self.original["blind/r1/r1.csv"]):
                review.sealed(self.original, self.files, review.ARCHIVE, seal=True)
        for r in base.READERS:
            name = f"audit/{r}/{r}-options.csv"
            with self.assertRaisesRegex(ValueError, "x_ok"):
                base.validate(fields(self.files[name])[0], base.CALLS, name)
        with patch.object(review, "merge") as merger:
            with self.assertRaises(FileNotFoundError):
                review.sealed(self.original, self.files, review.ARCHIVE)
            merger.assert_not_called()

    def test_improper_inputs_and_moved_rows(self):
        name = "audit/r1/r1-options.csv"
        raw = self.files[name]
        header, first, second, *rest = base.rows(raw)
        changed = first.copy()
        changed[4] = "kwargs={}"
        for rows in ([changed, second, *rest], [first, first, *rest],
                     [second, first, *rest], [first, *rest]):
            with self.assertRaises(ValueError):
                list(base.read_form(base.sheet(header,rows),raw,7,name))

    def test_side_and_setting_reversal_with_nonvote_markers(self):
        # These markers cannot pass form validation. Only exercise the index projection.
        records = {}
        for reader, item, uid, x, y in self.mapping:
            index = records.setdefault(uid, {}).setdefault(reader, {})
            calls = fields(self.files[f"audit/{reader}/{reader}-options.csv"])
            for row in calls:
                if row["item"] != item:
                    continue
                source, setting = row["family"].split("-")
                value = {"X":x,"Y":y}[setting]
                markers = dict(row, x_ok=f"marker-{x}", y_ok=f"marker-{y}")
                result = review.restore(markers, x, y)
                self.assertEqual(result, {f"O.{source}.{value}.{j}":f"marker-{j}" for j in range(2)})
                self.assertTrue(result.keys().isdisjoint(index))
                index.update(result)
        self.assertEqual(Counter(len(x) for pair in records.values() for x in pair.values()), {52:16})
        self.assertEqual(review.option_calls(records), {"pairs":208, "exact_agreement":208,"both_pass":0})
        issues, stats, _ = base.compare(records)
        self.assertEqual(stats["O"], {"pairs":416, "exact_agreement":416, "both_pass":0})
        self.assertEqual(len(fields(issues)),416)
        self.assertEqual({x["blocking"] for x in fields(issues)}, {"yes"})

    def test_changed_option_lock_rejected_before_comparison(self):
        # Invalid digests only. No answers, private receipts or timestamps are created.
        invalid = base.report({"phase":"options", "previous_sha256":"wrong",
                               "closed_utc":"2000-01-01T00:00:00+00:00"})
        with patch.object(base,"sealed",return_value=({}, "previous")), \
             patch.object(review,"merge",return_value={}), \
             patch.object(type(review.ARCHIVE),"read_bytes",return_value=invalid):
            with self.assertRaisesRegex(ValueError, "receipt or form changed"):
                review.sealed(self.original, self.files, review.ARCHIVE)


if __name__ == "__main__":
    main()
