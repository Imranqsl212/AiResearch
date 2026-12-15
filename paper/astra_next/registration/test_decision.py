"""Synthetic checks for the offline decision calculator."""

from hashlib import sha256
import io
from pathlib import Path
import unittest

if __package__:
    from . import decision as d
else:
    import decision as d


HERE = Path(__file__).parent
ROSTER = (HERE / "roster.template.csv").read_bytes()
BLANK = (HERE / "grades.template.csv").read_bytes()


def score(data, roster=ROSTER, n=2, floor=5000):
    return d.report(roster, data, n, sha256(roster).hexdigest(), floor)


def filled(statuses):
    return BLANK.replace(b"?,?,?,?,?,?,?,?", statuses)


class InputTests(unittest.TestCase):
    def test_template_and_missing(self):
        stream = io.StringIO()
        d.template(d.roster(ROSTER), stream)
        self.assertEqual(stream.getvalue().encode(), BLANK)
        result = score(BLANK)
        self.assertIsNone(result["decision"])
        self.assertEqual(result["complete_primary_pairs_in_points"], {})
        self.assertEqual(result["counts"]["raw"], {"?": 40})
        for name in d.ENDPOINTS:
            self.assertEqual(result["bounds"][name]["guarded"]["difference"], [-1, 1])

    def test_frozen_roster(self):
        with self.assertRaises(ValueError):
            d.report(ROSTER, BLANK, 2, "0" * 64, 5000)
        with self.assertRaises(ValueError):
            score(BLANK, n=4)
        for value in (0, 10001, True, 0.5):
            with self.assertRaises(ValueError):
                score(BLANK, floor=value)
        for field in (b"slot", b"owner", b"task", b"project"):
            with self.assertRaises(ValueError):
                d.roster(ROSTER.replace(field + b"-b", field + b"-a"))
        for layout in (b"0000", b"1012", b"101"):
            with self.assertRaises(ValueError):
                d.roster(ROSTER.replace(b"1010", layout))

    def test_malformed_grades(self):
        lines = BLANK.splitlines(keepends=True)
        for data in (b"".join(lines[:-1]), BLANK + lines[1], BLANK.replace(b"?", b"x", 1),
                     BLANK.replace(b"?", b"", 1), BLANK.replace(b"raw5", b"raw4"),
                     BLANK.replace(b"task-a", b"task-b", 1), BLANK + b",\n",
                     BLANK.replace(b"0,0,", b"0,1,", 1)):
            with self.assertRaises(ValueError):
                score(data)


class ScoreTests(unittest.TestCase):
    def test_invalid_guard_and_constant_samples(self):
        out = score(filled(b"I,I,I,I,I,F,K,R"))
        p = out["bounds"]["preservation"]
        self.assertEqual(p["guarded"]["raw"], [1, 1])
        self.assertEqual(p["strict"]["raw"], [0, 0])
        self.assertEqual(p["invalid_and_missing_free"]["raw"], [0, 1])
        self.assertEqual(out["bounds"]["repair"]["guarded"]["raw"], [0, 0])
        for name in d.ENDPOINTS:
            self.assertEqual(out["bounds"][name]["guarded"]["confirmed"], [1, 1])
            self.assertIsNone(out["decision"][name]["t_interval"])
        self.assertFalse(out["decision"]["joint"])

    def test_ideal_tie_keep(self):
        data = BLANK
        for start, producer in ((0, 0), (0, 1), (1, 0), (1, 1)):
            prefix = f",{start},{producer},".encode()
            raw = b"R,R,K,S,P" if start == producer else b"P,S,K,R,R"
            data = data.replace(prefix + b"?,?,?,?,?,?,?,?", prefix + raw + b",K,K,R")
        out = score(data)
        self.assertEqual(out["complete_primary_pairs_in_points"],
                         {"owner-a": [-20, 60], "owner-b": [-20, 60]})
        self.assertEqual(out["bounds"]["preservation"]["guarded"]["raw"], [.8, .8])
        self.assertEqual(out["bounds"]["repair"]["guarded"]["raw"], [.6, .6])

    def test_missing_primary_and_secondary(self):
        data = filled(b"F,F,F,F,F,F,K,R")
        out = score(data.replace(b"F,F", b"?,F", 1))
        self.assertIsNone(out["decision"])
        self.assertEqual(out["complete_primary_pairs_in_points"], {"owner-b": [0, 0]})
        self.assertEqual(out["bounds"]["preservation"]["guarded"]["raw"], [0, .005])
        self.assertEqual(out["bounds"]["repair"]["guarded"]["raw"], [0, .045])
        out = score(data.replace(b"F,K,R", b"?,K,R", 1))
        self.assertEqual(out["bounds"]["repair"]["guarded"]["difference"], [-.125, 0])
        self.assertIsNone(out["decision"])
        out = score(data.replace(b"K,R", b"K,?", 1))
        self.assertFalse(out["decision"]["controls_complete"])

    def test_positive_gain_below_five_and_exact_floor(self):
        # Alternating gains of four and five points. Repair is 94 or 95 points.
        n = 240
        rows = [",".join(d.ROSTER)]
        data = [",".join(d.HEADER)]
        for i in range(n):
            layout = "1010" if i % 2 else "0101"
            rows.append(f"s{i},o{i},l{i},t{i},{layout}")
            for start in (0, 1):
                for producer in (0, 1):
                    raw = ["R"] * 5
                    if start == producer == 0:
                        raw[1 + i % 2] = "K"
                    data.append(f"o{i},t{i},{start},{producer},{','.join(raw)},F,K,R")
        roster, grades = ("\n".join(table).encode() for table in (rows, data))
        out = score(grades, roster, n, 9450)["decision"]
        self.assertTrue(out["joint"])
        self.assertFalse(out["preservation_estimate_at_least_five_points"])
        self.assertTrue(out["raw_repair_estimate_meets_floor"])
        self.assertFalse(score(grades, roster, n, 9451)["decision"]["raw_repair_estimate_meets_floor"])
        self.assertTrue(d.component([5] * n, 0, d.critical(n))["product_pass"])
        self.assertFalse(d.component([5] * n, 0, d.critical(n))["passed"])

    def test_synthetic_boundary_counts_from_design_audit(self):
        for n, value in [(2, 12.7062047362), (10, 2.2621571628), (288, 1.9682641128)]:
            self.assertAlmostEqual(d.critical(n), value, places=8)
        q = d.critical(288)
        for null, t_last, product_last in ((0, 20, 12), (-5, 45, 38)):
            for k in range(289):
                out = d.component([-45] * k + [5] * (288 - k), null, q)
                self.assertEqual(out["t_pass"], 0 < k <= t_last)
                self.assertEqual(out["passed"], 0 < k <= product_last)
