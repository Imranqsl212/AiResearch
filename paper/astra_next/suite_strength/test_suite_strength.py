"""Offline checks on the fixed fault panel, supplementary fixtures and receipt."""

from collections import Counter
from copy import deepcopy
import json
import unittest

from .audit import CONTROLS, REPORT, SUPPLEMENT, audit, probes
from .edits import edits
from .fixtures import canonical, fixtures
from .integration import RECEIPT, acceptance
from ..transfer.checks import checks, wrapped
from ..transfer.grade import narrow


class StrengthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, cls.records, cls.holdout, cls.pool, cls.refs = fixtures()
        cls.summary = audit()
        cls.faults = [r for r in cls.summary["rows"] if r["name"] not in CONTROLS]

    def test_replay(self):
        self.assertEqual(canonical(self.summary), canonical(json.loads(REPORT.read_bytes())))
        self.assertNotEqual(canonical([False, None]), canonical([0, None]))
        self.assertNotEqual(canonical(0), canonical(0.0))
        self.assertNotEqual(canonical(None), canonical(False))
        self.assertEqual(self.summary["tree_runs"], 168)
        self.assertEqual(sum(len(r[0]["tests"]) for r in self.refs.values()), 680)
        self.assertEqual(len({r["file"] for r in self.summary["rows"]}), 140)

    def test_frozen_calls_and_admission(self):
        count = 0
        for uid, case in self.cases.items():
            record = self.records[uid]
            calls, n = probes(case, record, self.holdout[uid], self.pool[uid])
            frozen = [(p.group, [p.args, p.kwargs], p.labels) for p in calls[:n]]
            self.assertEqual(canonical(frozen), canonical(checks(uid)))
            count += n
            for target in (0, 1):
                for source in edits(case, record, target).values():
                    self.assertTrue(narrow(source))
                    self.assertLessEqual(len(wrapped(uid, source).encode()), 8192)
        self.assertEqual(count, 578)

    def test_controls_and_layers(self):
        controls = self.summary["controls"]
        self.assertEqual(controls["constant_shown"]["shown"]["missed"], 20)
        self.assertEqual(controls["other_reference"]["shown"]["missed"], 0)
        for group in controls.values():
            for layer in ("hidden", "primary", "independent", "joint_any"):
                self.assertEqual(group[layer], {"missed": 0, "tested": 20})
        stages = ("shown", "defaults", "primary", "complete", "joint_any")
        keep = [{r["file"] for r in self.faults if r["passes"][k]} for k in stages]
        self.assertEqual(list(map(len, keep)), [93, 70, 48, 23, 21])
        self.assertTrue(all(b < a for a, b in zip(keep, keep[1:])))
        self.assertEqual({(r["uid"], r["target"]) for r in self.faults
                          if r["file"] in keep[-2] - keep[-1]}, {("U06", 0), ("U09", 0)})
        self.assertEqual(keep[-1], {r["file"] for r in self.faults if r["passes"]["joint_all"]})
        self.assertEqual(sum(r["passes"]["tree_same"] for r in self.faults), 60)
        self.assertEqual(sum(r["passes"]["tree_unique_same"] for r in self.faults), 24)
        forced = [r["passes"] for r in self.faults if r["name"] == "force_option"]
        self.assertEqual(len(forced), 16)
        self.assertTrue(all(r["defaults"] and not r["override"] and not r["named"] for r in forced))
        self.assertEqual(sum(r["tree_same"] for r in forced), 5)

    def test_direct_minimality_certificate(self):
        # Each survivor differs on exactly one member of the larger witness bank.
        # Their union is therefore necessary as well as sufficient within that bank.
        extra = json.loads(SUPPLEMENT.read_bytes())
        necessary = set()
        pairs = Counter()
        for row in self.faults:
            if row["passes"]["joint_any"]:
                witness, = row["witnesses"]
                necessary.add((row["uid"], witness))
                pairs[row["uid"], row["name"]] += 1
        selected = {(uid, r["origin"]) for uid, calls in extra.items() for r in calls}
        self.assertEqual(necessary, selected)
        self.assertEqual(len(necessary), 13)
        self.assertEqual(Counter(pairs.values()), {1: 3, 2: 9})
        self.assertEqual(extra["U03"], [])
        self.assertEqual(sum(bool(r["kwargs"]) for rows in extra.values() for r in rows), 2)
        self.assertEqual(sum(r["outputs"][0] != r["outputs"][1]
                             for rows in extra.values() for r in rows), 1)

    def test_reject_receipt_changes(self):
        item = json.loads(RECEIPT.read_bytes())["revisions"]["U01-0"]["0/other_reference"]
        refs = self.refs["U01-0"]
        source = self.cases["U01"]["files"][1]
        self.assertEqual(acceptance(item, refs, source), [True, True])
        for field, value in (("failed", [0]), ("called", [0, 0]),
                             ("file", "0" * 64), ("result", "0" * 64)):
            changed = deepcopy(item)
            changed[field] = value
            with self.assertRaises(ValueError):
                acceptance(changed, refs, source)


if __name__ == "__main__":
    unittest.main()
