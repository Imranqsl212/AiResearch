"""Small counterexamples for site pairing and receiver comparisons."""
from pathlib import Path
import sys
import unittest

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from applications import distinct_pair, paired, typed_digest


class ApplicationChecks(unittest.TestCase):
    def test_same_payload_two_forms(self):
        self.assertFalse(distinct_pair([("v", 2), ("v", 1)]))
        self.assertFalse(distinct_pair([("v", 2), ("z", 0)]))
        self.assertTrue(distinct_pair([("v", 2), ("z", 1)]))

    def test_cross_file(self):
        data = {"A001-u": ("v", 2), "A001-y": ("y", 1)}
        sites = {("A001-u", "p", "a"), ("A001-y", "q", "b")}
        sizes = {"A001-u": 0, "A001-y": 3}
        a = paired(data, sites, sizes, True, False)
        self.assertEqual((1, 1, 0, 1), (a["projects"], a["paired"], a["same_path"], a["empty_both"]))
        self.assertEqual(paired(data, sites, sizes, True, True)["projects"], 0)
        sites.add(("A001-y", "p", "a"))
        self.assertEqual(paired(data, sites, sizes, True, False)["same_path"], 1)

    def test_same_file_in_multiple_projects(self):
        data = {"A001-u": ("v", 2), "A001-y": ("y", 1), "A002-u": ("v", 2)}
        sites = {("A001-u", "p", "a"), ("A001-y", "q", "b"), ("A002-u", "r", "a")}
        sizes = dict.fromkeys(data, 1)
        self.assertEqual(paired(data, sites, sizes, False, True)["paired"], 1)
        self.assertEqual(paired(data, sites, sizes, True, True)["paired"], 0)
        sites.add(("A001-u", "q", "b"))
        self.assertEqual(paired(data, sites, sizes, True, True)["same_path"], 1)

    def test_typed_hashes(self):
        self.assertNotEqual(typed_digest(["str", "xyz"]), typed_digest(["bytes", "78797a"]))
        self.assertNotEqual(typed_digest(["int", 1]), typed_digest(["bool", True]))
        self.assertNotEqual(typed_digest(["error", "A"]), typed_digest(["error", "B"]))
        self.assertNotEqual(typed_digest(["str", "True"]), typed_digest(["bool", True]))


if __name__ == "__main__":
    unittest.main()
