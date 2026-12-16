"""Offline tests. Import only this directory's standalone recount."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest

spec = spec_from_file_location("mech_recount", Path(__file__).with_name("audit.py"))
audit = module_from_spec(spec)
spec.loader.exec_module(audit)


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = audit.Study()
        cls.controls = cls.study.reconstruct()
        cls.rows = {(r["uid"], r["start"]): r for r in cls.controls["rows"]}

    def test_reconstructed_outputs(self):
        self.assertTrue(audit.equal(self.controls, audit.read("mechanical/controls.json")))
        self.assertEqual(self.controls["executions"], dict(distinct_insertions=23,
                         new_file_input_pairs=1071, new_tree_runs=17, reference_pairs_used=644))
        self.assertEqual(self.study.tests, dict(selected=1749, called=132, failed=24))
        self.assertEqual(self.study.detection, dict(matches_one_joint_target=16,
                         excluded_by_both=1, excluded_by_behavior_only=4, excluded_by_selected_tests_only=2))

    def test_literal_recursion(self):
        row = self.rows["U03", 0]
        self.assertEqual(dict(self.study.recursion), {"omitted": 29, "false": 17, "true": 17})
        self.assertEqual(row["literal"]["statuses"], {"exception": 46, "ok": 17})
        self.assertEqual(row["literal"]["tree"]["failed_tests"], 6)
        self.assertIsNone(row["literal"]["joint"])
        preserved = row["alternatives"]["uppercase_first_letter"]
        self.assertEqual((preserved["pinned"], preserved["joint"]), (1, 1))
        self.assertEqual(self.rows["U03", 1]["literal"]["joint"], 0)

    def test_ambiguities(self):
        cases = {(u, s, p) for (u, s), row in self.rows.items()
                 for p, act in row["display"].items() if len(act["eligible"]) > 1}
        self.assertEqual(cases, {("U04", 0, "0"), ("U04", 0, "1")})
        self.assertEqual(self.study.ambiguous, {"U04-0-producer0": 12, "U04-0-producer1": 12,
                                               "U09-1-producer0": 3, "U09-1-producer1": 13})
        self.assertEqual(self.study.value_ties, dict(same_candidate_output=30, different_unobserved_outputs=10))
        for p in ("0", "1"):
            row = self.rows["U04", 0]["display"][p]
            self.assertEqual(row["eligible"], ["reverse", "strict"])
            self.assertIsNone(row["choices"]["one"])

    def test_unchanged_display_cannot_identify_third_values(self):
        choices = {"same": dict(status="ok", output="one ox"), "a": dict(status="ok", output="one"),
                   "b": dict(status="ok", output="one el"), "error": dict(status="exception")}
        self.assertEqual(audit.eligible("one ox", "one ox", choices), ["a", "b"])
        self.assertEqual(audit.eligible("one ox", "one el", choices), ["b"])
        self.assertFalse(audit.equal(False, 0))

    def test_controls_by_view(self):
        expected = audit.read("mechanical/policies.json")["public_rule"]
        for p in "gt":
            replay = audit.policies(self.study, self.controls, p)
            self.assertTrue(audit.equal(replay, expected))
            self.assertEqual([replay[k]["all"]["data"]["raw"]["success"] for k in audit.METHODS],
                             [.645, .66, .645, .66, .65])
            for method in audit.METHODS:
                self.assertEqual(replay[method]["all"]["data"]["masked"]["success"], .5)

    def test_patchable_parameters(self):
        text = "def f(x, supplied=True, zero=0, flag=False, base=16):\n    return x\n"
        patches = list(audit.patches(text, 2, True))
        self.assertEqual([x[:3] for x in patches], [("flag", False, True), ("base", 16, 10)])
        starred = "def f(x, flag=True):\n    return f(*x)\n"
        with self.assertRaises(ValueError):
            list(audit.patches(starred, 1, True))

    def test_missing_node(self):
        pair = self.study.suites["U04-0"]
        with self.assertRaises(ValueError):
            audit.tree_labels(pair, dict(status="ok", tests={}))

    def test_direction_units(self):
        witness = audit.documentation(self.study)
        self.assertEqual(len(witness["affected_forward"]) + len(witness["affected_reverse"]), 8)
        self.assertEqual(len(witness["changed_docstrings"]), 5)
        self.assertEqual(witness["no_examples_or_default_claim"], ["U05", "U07", "U09"])


if __name__ == "__main__":
    unittest.main()
