"""Portable cross-checks using only public references, input data and the new receipts."""
import ast
import gzip
import json
from unittest import TestCase
from unittest.mock import patch

from . import audit
from .extract import UIDS, arguments, equivalence, literal


class Examples(TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.object(audit.sandbox, "execute", side_effect=AssertionError("offline only")):
            cls.data = audit.verify()

    def test_all_prompts_accounted_for(self):
        # Count literal prompt lines without using the doctest extractor.
        cases = json.loads((audit.HERE.parent / "upstream/cases.json").read_bytes())
        cases = {c["id"]: c for c in cases}
        self.assertEqual(tuple(self.data["projects"]), UIDS)
        for uid, item in self.data["projects"].items():
            self.assertTrue(item["source"].startswith("https://github.com/"))
            self.assertTrue((audit.HERE / item["notice"]).is_file())
            for text, row in zip(cases[uid]["files"], item["starts"], strict=True):
                lines = text.splitlines()
                prompts = [(n, s.strip()[4:]) for n, s in enumerate(lines, 1) if s.strip().startswith(">>> ")]
                self.assertEqual([(e["excerpt_line"], e["source"]) for e in row["examples"]], prompts)
                for ex in row["examples"]:
                    if ex["kind"] == "setup":
                        self.assertEqual((uid, ex["source"]), ("U08", "from colour import rgb2hex"))
                    else:
                        self.assertEqual(lines[ex["excerpt_line"]].strip(), repr(ex["installed_output"]))

    def test_exact_changed_values(self):
        # Each tuple identifies the project, ordinal in its installed docstring,
        # installed value and value after a switch with the recursion preserved.
        expected = [
            ("U03", 1, "DeviceType", "deviceType"),
            ("U03", 3, "IoError", "ioError"),
            ("U04", 3, True, False),
            ("U08", 2, "#0f0", "#00ff00"),
            ("U08", 3, "#0ff", "#00ffff"),
            ("U10", 2, [2, 3], [[2, 2], [3, 3, 3]]),
            ("U10", 4, ["Hi"], [["hi", "Hi", "HI"]]),
        ]
        for side in (0, 1):
            actual = []
            for uid, item in self.data["projects"].items():
                for ex in item["starts"][side]["examples"]:
                    if ex["kind"] == "setup":
                        continue
                    if repr(ex["installed_output"]) != repr(ex["opposite_output"]):
                        self.assertFalse(ex["option_explicit"])
                        actual.append((uid, ex["number"], ex["installed_output"], ex["opposite_output"]))
            self.assertEqual(repr(actual), repr(expected if side == 0 else []))

    def test_recursive_exception_including_explicit_false(self):
        for uid in UIDS:
            for side in (0, 1):
                self.assertTrue(equivalence(uid, side, True))
                self.assertEqual(equivalence(uid, side, False), (uid, side) != ("U03", 0))
        for i, ex in enumerate(self.data["projects"]["U03"]["starts"][0]["examples"]):
            self.assertEqual(ex["literal"], "recursive_cycle")
            self.assertEqual(ex["option_explicit"], i == 1)
            self.assertEqual(ex["preserve_recursive_argument"] == "matches", i == 1)

    def test_claims_and_missing_examples(self):
        projects = self.data["projects"]
        for side in (0, 1):
            claims = {u for u, p in projects.items() if p["starts"][side]["stale_default_statement"]}
            no_examples = {u for u, p in projects.items() if not p["starts"][side]["examples"]}
            self.assertEqual(claims, {"U03", "U06", "U10"})
            self.assertEqual(no_examples, {"U05", "U06", "U07", "U09"})

    def test_counts_and_sensitivity(self):
        summary = self.data["summary"]
        self.assertEqual(self.data["receipt_count"], 46)
        self.assertEqual(summary["all"]["coverage"], dict(directions=16, with_calls=8, setup=2,
                         calls=32, resolved_inputs=2, option_explicit=17, stale_default_statements=6,
                         no_calls_or_default_claim=6))
        for policy, failures in zip(audit.POLICIES, [8, 7], strict=True):
            forward, reverse = (summary[k][policy] for k in ("upstream", "counterfactual"))
            self.assertEqual((forward["failing_calls"], forward["failing_direct_calls"]),
                             (failures, failures - 1))
            self.assertEqual((reverse["matching"], reverse["failing_calls"]), (16, 0))
            self.assertEqual((forward["directions_flagged"], reverse["directions_flagged"]), (5, 3))

    def test_closed_adapters(self):
        samples = [
            ("U03", 'camelize(underscore("other"))'),
            ("U03", 'camelize("device_type", 0)'),
            ("U03", 'camelize("device_type", False, uppercase_first_letter=True)'),
            ("U04", "is_sorted([1], key=other)"),
            ("U04", "is_sorted([1], key=int())"),
            ("U08", "rgb2hex([0.0, 1.0, 0.0])"),
            ("U10", "redundant([1], key=str.upper)"),
            ("U10", "redundant(values)"),
            ("U10", "redundant([1], **options)"),
            ("U10", "redundant([i for i in values])"),
        ]
        for uid, text in samples:
            with self.subTest(text=text), self.assertRaises(ValueError):
                arguments(uid, text)
        with self.assertRaises(ValueError):
            literal(ast.parse("1 + 2", mode="eval").body)

    def test_incomplete_and_extra_receipts(self):
        for remove in (True, False):
            bank = audit.sandbox.ReceiptBank(audit.RECEIPTS)
            if remove:
                bank.entries.popitem()
            else:
                bank.entries["extra"] = dict(status="ok", output=True)
            with self.assertRaises(ValueError):
                audit.derive(bank)
        original = json.loads(gzip.decompress(audit.RECEIPTS.read_bytes()))
        self.assertEqual(len(original["results"]), 46)
