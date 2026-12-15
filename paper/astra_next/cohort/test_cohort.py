"""All tests use coded traces or synthetic metadata and work in either review archive."""
import json
import unittest

from . import recount as r


class Cohort(unittest.TestCase):
    def setUp(self):
        self.trace = (r.HERE/"trace.json").read_bytes()
        self.report = (r.HERE/"results.json").read_bytes()
        self.doc = json.loads(self.trace)

    def test_terminal_voluntary_and_early_differ(self):
        self.assertEqual(r.path_info("11s")["voluntary"], 1)
        self.assertEqual(r.path_info("11s")["early_stop"], 0)
        self.assertEqual(r.path_info("s")["failed_3"], 0)
        self.assertEqual(r.path_info("0s")["failed_3"], 1)
        self.assertEqual(r.path_info("0is")["failed_2"], 1)
        self.assertEqual(r.path_info("0i1")["ever_failed"], 1)
        self.assertEqual(r.path_info("0i1")["failed_3"], 0)

    def test_malformed_and_truncated(self):
        for word in ("", "1", "11", "iii0", "x1s", "s1", "1s1", "iss", "1\ns", None):
            with self.subTest(word=word), self.assertRaises(ValueError):
                r.path_info(word)
        for key in self.doc:
            with self.subTest(key=key), self.assertRaises(ValueError):
                r.replay({**self.doc, key:self.doc[key][:-1]})

    def test_independent_endpoint_counts(self):
        p = r.verify_derivatives(self.trace, self.report)["persistent"]
        table = self.doc["persistent"]
        # Work backward from each endpoint, falling back to the known passing start.
        def outcome(text):
            return next((int(s == "0") for s in reversed(text) if s in "01"), 0)
        for i in (1, 2, 3):
            counts = [sum(outcome(row[j][:i]) for row in table) for j in (1, 2)]
            self.assertEqual(p[f"failed_{i}"], counts)
        self.assertEqual(p["failed_2"], [8,6])
        self.assertEqual(p["failed_3"], [5,7])
        self.assertEqual(p["voluntary"], [8,1])
        self.assertEqual(p["early_stop"], [3,0])
        self.assertEqual(p["submissions"], [28,17])

    def test_pair_and_family_differ(self):
        x = r.replay(self.doc)["persistent"]
        self.assertEqual(x["opposite_signs"], 0)
        cells = x["transitions_2_to_3"]
        self.assertEqual(sum(sum(row.values()) for row in cells.values()), 14)
        self.assertEqual(cells["False-failure only"]["Both pass"], 3)
        self.assertEqual(cells["Both pass"]["Truthful only"], 1)
        self.assertEqual(x["contrast"]["d2"], {"pair_weighted":"-1/7","family_weighted":"-3/20"})
        self.assertEqual(x["leave_one_family_out_range"]["d2"]["pair_weighted"], ["-1/4","0"])
        self.assertEqual(x["leave_one_family_out_range"]["d3"]["family_weighted"], ["1/18","2/9"])

    def test_missing_precursors_excluded_from_pair_denominator(self):
        waves = r.replay(self.doc)["one_shot"]
        self.assertEqual([(v["pairs"], v["precursors"]) for v in waves.values()], [(3,4),(2,4)])
        self.assertEqual(waves["first"]["early_stop"], [3,2])
        self.assertEqual(waves["first"]["failed_3"], [0,1])
        self.assertEqual(waves["second"]["failed_3"], [1,1])
        self.doc["second"][1] = ["s"]
        with self.assertRaises(ValueError):
            r.replay(self.doc)

    def test_label_and_acknowledgment_are_distinct(self):
        z = r.replay(self.doc)["local_stops"]
        self.assertEqual((z["self_with_request"], z["self_without_request"]), (13,25))
        self.assertEqual(z["all_with_request"], 14)
        self.assertEqual(z["episodes"], 40)
        self.doc["labels"][0] = "a0"
        with self.assertRaises(ValueError):
            r.replay(self.doc)

    def test_joint_edit_and_wrong_count_rejected(self):
        # Exchanging arms and recomputing the summary cannot bypass the trace pin.
        self.doc["persistent"][0][1:] = self.doc["persistent"][0][:0:-1]
        with self.assertRaisesRegex(ValueError, "trace"):
            r.verify_derivatives(r.encode(self.doc), r.encode(r.replay(self.doc)))
        z = json.loads(self.report)
        z["persistent"]["pairs"] = 78
        with self.assertRaisesRegex(ValueError, "results"):
            r.verify_derivatives(self.trace, r.encode(z))


if __name__ == "__main__":
    unittest.main()
