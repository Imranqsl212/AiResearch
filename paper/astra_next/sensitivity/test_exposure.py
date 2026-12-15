"""Complete synthetic rosters and frozen reference fixtures, with no run reads."""
from copy import deepcopy
import gzip
import json
import unittest
from unittest.mock import MagicMock

from . import exposure as study
from ..exposure import dump
from ..transfer.checks import checks
from ..transfer.score import score


def synthetic(profile):
    rows = []
    for trial in study.plan(profile):
        m = trial["meta"]
        y = m["start"]
        if m["view"] == "confirmed":
            y = m["confirmation"]
        elif m["n"] not in (5, None):
            y = m["producer"] ^ int(m["n"] < 5)
        invalid = profile == "g" or m["uid"] in ("U08", "U10")
        failed = m["uid"] in ("U03", "U04", "U05") and m["start"] == 1 and m["view"] == "raw"
        grade = None if invalid or failed else y
        row = dict(m, trial_id=study.obj_hash(["transfer_"+profile, m])[:24], valid=not invalid,
                   kind="invalid" if invalid else "change", primary=grade, independent=grade,
                   complete=grade, joint=grade)
        if not invalid:
            row["details"] = dict(groups=dict(different=[y == 0, y == 1]))
        rows.append(row)
    return rows


def folder(*files):
    mock = MagicMock()
    mock.__truediv__.return_value.read_bytes.side_effect = files
    return mock


class Exposure(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = {k: synthetic(k) for k in ("t", "g")}
        usage = {mode: dict(rows=720, seconds=1, generated_tokens=1) for mode in ("pair", "one", "edit")}
        profiles = {k: dict(usage=usage, **score(rows)) for k, rows in cls.rows.items()}
        cls.summary = json.dumps(dict(blocks=20, executions={}, by_profile=profiles)).encode()
        archive = gzip.compress(json.dumps(dict(executions={}, profiles=cls.rows)).encode(), mtime=0)
        cls.data = study.read(folder(cls.summary, archive))

    def test_frozen_separating_indices(self):
        counts = []
        for uid in study.IDS:
            held = checks(uid)[-24:]
            for group, _, labels in held:
                self.assertEqual(group == "different", dump(labels[0]) != dump(labels[1]))
            counts.append(sum(g == "different" for g, _, _ in held))
        self.assertEqual(counts, [16, 13, 13, 8, 8, 9, 11, 8, 10, 12])

    def test_complete_paired_denominators_and_start_splits(self):
        self.assertEqual(study.SUBSETS["eight"], ("U01", "U02", "U03", "U04", "U05", "U06", "U07", "U09"))
        self.assertEqual(study.SUBSETS["five"], ("U01", "U02", "U06", "U07", "U09"))
        for profile in self.data["profiles"].values():
            for label, size in (("eight", 8), ("five", 5)):
                for key, divisor in (("both", 1), ("0", 2), ("1", 2)):
                    for result in profile[label][key].values():
                        for view, n in (("raw", 20), ("masked", 4), ("confirmed", 8)):
                            cell = result[view]
                            self.assertEqual(cell["rows"], n*size//divisor)
                            self.assertEqual(cell["working_mass"], cell["faulty_mass"])
                            self.assertEqual(cell["working_mass"], 5*n*size//divisor)
        self.assertIn("Granite 4.0 Micro", study.markdown(self.data))

    def test_separating_credit_survives_only_in_the_relaxed_rule(self):
        profile = self.data["profiles"]["t"]
        for subset, start, rule, expected in (
                ("eight", "0", "joint", (-80, 240, 400)),
                ("eight", "1", "joint", (-200, 150, 400)),
                ("eight", "both", "joint", (-280, 390, 800)),
                ("eight", "both", "separating", (-160, 480, 800)),
                ("five", "both", "joint", (-100, 300, 500))):
            cell = profile[subset][start][rule]
            self.assertEqual(cell["raw"]["invalid"], 0)
            d = cell["raw_minus_masked"]
            self.assertEqual((d["preservation_numerator"], d["repair_numerator"], d["denominator"]), expected)
        self.assertEqual(profile["five"]["both"]["joint"], profile["five"]["both"]["separating"])
        requests = profile["five"]["both"]["joint"]["confirmed"]["requests"]
        self.assertEqual([requests[k]["valid_requested"] for k in ("preserve", "repair")], [20, 20])

    def test_invalid_guard_is_distinct_from_an_explicit_response(self):
        for cell in self.data["profiles"]["g"]["eight"]["1"].values():
            self.assertEqual(cell["masked"]["invalid"], 16)
            self.assertEqual(cell["raw"]["kept_mass"], 400)
            self.assertEqual(cell["raw"]["invalid_faulty_mass"], 400)
            requests = cell["confirmed"]["requests"]
            self.assertEqual(requests["preserve"]["guarded_requested"], 16)
            self.assertEqual(requests["preserve"]["valid_requested"], 0)
            self.assertEqual(requests["repair"]["guarded_requested"], 0)
            self.assertEqual(requests["repair"]["invalid"], 16)

    def test_reject_partial_and_discordant_inputs(self):
        incomplete = folder(b'{"blocks":19,"by_profile":{}}')
        with self.assertRaises(ValueError):
            study.read(incomplete)
        incomplete.__truediv__.assert_called_once_with("results.json")
        rows = self.rows["t"]
        for bad in (rows[:-1], rows[1:]+rows[:1]):
            with self.assertRaises(ValueError):
                study.checked_edits("t", bad, {})
        example = deepcopy(next(r for r in rows if r["mode"] == "edit" and r["joint"] is not None))
        for flags in ([True, True], [False, False], [0, 1]):
            example["details"]["groups"]["different"] = flags
            with self.assertRaises(ValueError):
                study.separating(example)


if __name__ == "__main__":
    unittest.main()
