"""Offline tests on archived identifiers and synthetic draft mutations only."""
import collections
import copy
import csv
import gzip
import io
import json
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify as v


class DraftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.bindings = v.sources()
        cls.answers = v.load((HERE / "osf_answers.json").read_bytes())
        cls.manifest = v.load((HERE / "manifest.json").read_bytes())
        with ZipFile(v.ARCHIVE) as z:
            cls.rows = [r for r in csv.DictReader(io.StringIO(z.read(v.LEDGER).decode()))
                        if r["profile"] == "rnj"]
            cls.journal = gzip.decompress(z.read(v.PANEL + "rnj.jsonl.gz")).splitlines()
            cls.previous = v.sha(z.read(v.PANEL + "rnj.json").rstrip())

    def check(self, doc=None, manifest=None):
        v.validate(doc or self.answers, self.old, self.bindings, manifest or self.manifest)

    def test_form_and_plain_text(self):
        self.check()
        fields = self.answers["registration_responses"]
        self.assertEqual(len(fields), 29)
        self.assertEqual([k for k, x in fields.items() if not x],
                         ["344-42", "344-49", "344-60", "344-64", "344-68", "344-73"])
        self.assertEqual(v.render(self.answers).encode(), (HERE / "REGISTRATION.txt").read_bytes())

    def test_missing_or_changed_choice(self):
        for key, bad in [("344-4", ""), ("344-32", ["Blind"]), ("344-64", "[]"), ("344-71", "")]:
            doc = copy.deepcopy(self.answers)
            doc["registration_responses"][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.check(doc)
        doc = copy.deepcopy(self.answers)
        del doc["registration_responses"]["344-42"]
        with self.assertRaises(ValueError):
            self.check(doc)

    def test_malformed_json_and_duplicate_key(self):
        for text in ['{"gate":', '{"gate":null,"gate":true}']:
            with self.assertRaises(ValueError):
                v.load(text)

    def test_reuse_of_predecessor_id(self):
        doc = copy.deepcopy(self.answers)
        doc["id"] = self.old["id"]
        with self.assertRaises(ValueError):
            self.check(doc)

    def test_blocked_even_with_invented_evidence(self):
        for group in ("required_before_filing", "required_before_window"):
            for key in self.manifest[group]:
                self.assertIsNone(self.manifest[group][key])
                changed = copy.deepcopy(self.manifest)
                changed[group][key] = "unverified"
                with self.subTest(key=key), self.assertRaises(ValueError):
                    self.check(manifest=changed)
        for bad in (True, 0, 1, "true"):
            with self.assertRaises(ValueError):
                self.check(manifest=dict(self.manifest, collection_authorized=bad))

    def test_bound_settings(self):
        changed = copy.deepcopy(self.manifest)
        changed["proposal"]["interface"]["options"]["seed"] += 1
        with self.assertRaises(ValueError):
            self.check(manifest=changed)
        changed = copy.deepcopy(self.manifest)
        changed["proposal"]["lanes"].reverse()  # time order matters even for repeated loaders
        with self.assertRaises(ValueError):
            self.check(manifest=changed)

    def test_design_does_not_reference_freeze_receipt(self):
        m = copy.deepcopy(self.manifest)
        payload = v.design_bytes(m)
        self.assertEqual(v.sha(payload), m["draft_design_sha256"])
        m["required_before_filing"]["final_freeze_sha256"] = "synthetic receipt"
        m["required_before_window"]["distinct_osf_id"] = "synthetic id"
        self.assertEqual(v.design_bytes(m), payload)
        m["proposal"]["lanes"].reverse()
        self.assertNotEqual(v.design_bytes(m), payload)

    def test_prior_repeat_disclosure(self):
        doc = copy.deepcopy(self.answers)
        fields = doc["registration_responses"]
        fields["344-14"] = fields["344-14"].replace("0/404", "unverified")
        with self.assertRaisesRegex(ValueError, "missing design detail"):
            self.check(doc)

    def test_bad_sha256(self):
        changed = copy.deepcopy(self.manifest)
        changed["bindings"]["historical_model"]["manifest"] = "0" * 64
        with self.assertRaises(ValueError):
            self.check(manifest=changed)
        with self.assertRaisesRegex(ValueError, "unexpected S8 SHA-256"):
            v.sources(HERE / "manifest.json")

    def test_same_and_distinct_outputs(self):
        ids = v.uid_order()
        self.assertEqual(len(set(ids)), 2076)
        arms = collections.Counter(uid.split(".")[1] for uid in ids)
        self.assertEqual(dict(arms), self.manifest["proposal"]["per_lane"])
        for pid in v.PROJECTS:
            tasks = [uid.split(".") for uid in ids if uid.startswith(pid + ".")]
            observed = {x[4] for x in tasks if x[1] == "hidden"}
            self.assertEqual(observed, {"2"} if pid in v.SHARED else {"0", "1"})
            self.assertEqual(len(tasks), 44 if pid in v.SHARED else 72)

    def test_control_denominators(self):
        counts = collections.Counter()
        for uid in v.uid_order():
            _, arm, flip, *_, target = uid.split(".")
            if arm == "copy":
                counts[arm, "letter", int(target)] += 1
            if arm == "named":
                counts[arm, "setting", int(target)] += 1
                counts[arm, "letter", int(target) ^ int(flip)] += 1
        self.assertEqual(sorted(counts.values()), [120] * 6)

    def test_duplicate_uid_or_dropped_position(self):
        bad = list(self.rows)
        bad[1] = dict(self.rows[0], sequence="2")
        for rows in (bad, self.rows[:-1]):
            with self.assertRaises(ValueError):
                v.projection(rows, self.journal, self.previous)

    def test_request_substitution_or_broken_chain(self):
        bad = list(self.rows)
        bad[0] = dict(self.rows[0], request="0" * 64)
        with self.assertRaises(ValueError):
            v.projection(bad, self.journal, self.previous)
        lines = list(self.journal)
        lines[1] = json.dumps(dict(v.load(lines[1]), start="0" * 64)).encode()
        with self.assertRaises(ValueError):
            v.projection(self.rows, lines, self.previous)


if __name__ == "__main__":
    unittest.main()
