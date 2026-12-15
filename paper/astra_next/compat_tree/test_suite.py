"""Portable receipt and splice tests. No checkout, subprocess or model required."""
import copy
import json
import unittest
from unittest.mock import patch

from . import source, suite


class CompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.rows = json.loads(suite.REFERENCES.read_bytes())

    def test_totals(self):
        result = suite.verify()
        self.assertEqual(result["counts"], dict(nodes=42, called=38, different=9, both_called_passed=29))
        self.assertEqual([v["different"] for v in result["by_revision"].values()],
                         [0, 1, 0, 2, 1, 1, 3, 1])

    def test_label_matches_independent_sets(self):
        # All single-node removals from the passing set, as well as each
        # upstream body, must agree with direct inclusion in both directions.
        for name, pair in self.rows.items():
            uid, index = name.split("-")
            candidates = list(pair)
            for node in pair[int(index)]["tests"]:
                edited = copy.deepcopy(pair[int(index)])
                edited["tests"][node]["result"] = "failed"
                candidates.append(edited)

            def passing(r):
                return {node for node, event in r["tests"].items() if event["result"] == "passed"}

            for result in candidates:
                expected = [passing(ref) <= passing(result) for ref in pair]
                self.assertEqual(suite.label(uid, int(index), result), expected)

    def test_bad_receipts(self):
        pair = self.rows["M03-0"]
        for mutation in ("missing", "extra", "timeout", "skipped", "bad-trace"):
            row = copy.deepcopy(pair[0])
            tests = row["tests"]
            node = next(iter(tests))
            if mutation == "missing":
                tests.pop(node)
            if mutation == "extra":
                tests["extra"] = tests[node]
            if mutation == "timeout":
                row["status"] = "timeout"
            if mutation == "skipped":
                tests[node]["result"] = "skipped"
            if mutation == "bad-trace":
                tests[node]["called"] = 1
            self.assertEqual(suite.label("M03", 0, row), [False, False])

    def test_target_call_required_in_references(self):
        for row in self.rows["M03-1"]:
            row["tests"]["tests/test_markup.py::test_escape"]["called"] = False
        with self.assertRaises(ValueError):
            suite.summarize(self.rows)

    def test_docstrings_belong_to_the_installation(self):
        for index, count in enumerate((7, 5)):
            for row in self.rows[f"M04-{index}"]:
                docs = {n for n in row["tests"] if n.startswith("tabulate.py::")}
                self.assertEqual(docs, {f"tabulate.py::_isnumber::{n + 1}" for n in range(count)})
        self.assertEqual(self.rows["M04-0"][1]["tests"]["tabulate.py::_isnumber::7"]["result"],
                         "failed")

    def test_tampered_pin(self):
        with patch.object(suite, "dependencies", return_value={}):
            with self.assertRaises(ValueError):
                suite.verified.__wrapped__()


class InsertionTests(unittest.TestCase):
    def test_preserve_installed_context(self):
        for uid in source.UIDS:
            before = b"before = 1\n" + (b"@keep_lazy_text\n" if uid == "M01" else b"")
            after = b"\nafter = 1\n"
            for start in (0, 1):
                module = before + source.original(uid, start) + after
                node = source.function(module, source.records()[uid]["entry"])
                for side in (0, 1):
                    body = source.original(uid, side)
                    self.assertEqual(source.insert((before, node, after), body), before + body + after)

    def test_reject_extra_context_and_changed_call_shape(self):
        body = source.original("M01", 0)
        parts = b"", source.function(body, "slugify"), b""
        for invalid in (b"import os\n" + body, body + b"other = 1\n", b"@decorator\n" + body,
                        body.replace(b"slugify", b"other"), body.replace(b"value,", b"x,"),
                        body.rstrip(), body + b"# trailing comment\n", source.original("M02", 0)):
            with self.assertRaises(ValueError):
                source.insert(parts, invalid)


if __name__ == "__main__":
    unittest.main()
