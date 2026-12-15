"""Scope and outcomes of the separate import-recovery check."""
import json
import unittest

from .recover import HERE, PROGRAM, extract


class Recovery(unittest.TestCase):
    def test_broken_submission(self):
        self.assertIsNone(extract("U05", 0, "def parseBoolValue(value):\n  return &quot;\n"))

    def test_non_import(self):
        for attempt in ("x=1\ndef is_sorted(xs): pass", "def is_sorted(xs): pass\nx=1"):
            with self.assertRaises(ValueError):
                extract("U04", 1, attempt)

    def test_signature(self):
        with self.assertRaises(ValueError):
            extract("U04", 1, "from operator import le\ndef is_sorted(xs): pass")

    def test_miss_only_explicit(self):
        data = json.loads((HERE/"recovery.json").read_bytes())
        self.assertEqual(len(set(data["salvaged"])), 36)
        record = data["programs"][PROGRAM]
        self.assertEqual(record["checks"]["errors"][0], [*range(13, 25), *range(55, 59)])
        self.assertEqual(record["integration"]["passes"], [False, False])
        rates = record["alternative_passes"]
        self.assertEqual(rates["override"], [14, 26])
        self.assertEqual(rates["named"], [4, 8])
        self.assertEqual(sum(n for k, (n, total) in rates.items()
                             if k not in {"override", "named"} and n == total), 29)
