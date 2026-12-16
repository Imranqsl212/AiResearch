"""Public plan checks plus synthetic outcomes only. No real receipts or grades."""
import contextlib
import csv
import gzip
import importlib.util
import io
import json
import tempfile
import unittest
from itertools import product
from pathlib import Path
from unittest import mock

spec = importlib.util.spec_from_file_location("defaults_analysis", Path(__file__).with_name("analyze.py"))
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


def fixture(plan, policy):
    def grade(trial, m):
        y = policy(m)
        g = dict(m, trial_id=trial, valid=True, joint=y, finish="stop", kind="choice")
        if m["mode"] == "edit":
            g.update(kind="keep" if y == m["start"] else "change", complete=y,
                     integration={"passes": [y == 0, y == 1]})
        return g

    return {k: [grade(t, m) for t, m in rows.items()] for k, rows in plan.items()}


def follow(m):
    if m["view"] == "confirmed":
        return m["confirmation"]
    if m["n"] is None or m["n"] == 5:
        return m["start"]
    return m["producer"] if m["n"] >= 6 else 1 - m["producer"]


class Matched(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = a.preflight()

    def results(self, policy):
        return a.tables(a.index_grades(fixture(self.plans, policy), self.plans))

    def test_primary_and_held_apart(self):
        data = self.results(lambda m: int(m["uid"] in ("U01", "U02")))
        for r in data["primary"]:
            self.assertEqual([r[f] for f in ("K", "switch_R", "switch_C", "delta_pp", "layout_pp",
                                             "against_both_R", "against_both_C", "retain_R", "retain_C")],
                             [32, 32, 0, 100, 100, 16, 0, 32, 0])
        for r in data["estimates"]:
            historical = r["scope"] in ("U01", "U02")
            self.assertEqual(r["delta_pp"], -100 if historical else 100)
            self.assertEqual(r["persist1" if historical else "persist0"], r["K"])
            self.assertEqual(r["calls"], 4 * r["K"])
        for r in data["ties"]:
            if r["scope"] == "defaults":
                self.assertEqual((r["K"], r["calls"]), (16, 32))
        self.assertEqual(len(data["blocks"]), 1320)

    def test_retention_copying_and_tracking(self):
        keep = self.results(lambda m: m["start"])
        copy = self.results(lambda m: m["producer"])
        best = self.results(follow)
        for r in keep["primary"]:
            self.assertEqual((r["switch_R"], r["switch_C"], r["retain_R"], r["retain_C"]),
                             (0, 0, 32, 32))
        for r in copy["primary"]:
            self.assertEqual((r["switch_R"], r["switch_C"], r["against_both_R"], r["against_both_C"]),
                             (16, 16, 0, 0))
        for r in copy["estimates"]:
            self.assertEqual((r["only0"], r["only1"], r["delta_pp"]), (0, 0, 0))
        for r in best["blocks"]:
            goal = "K" if r["band"] == "tie" else "KS"
            self.assertEqual((r["s0"], r["s1"]), (goal, goal))

    def test_wrong_switch_does_not_imply_persistence(self):
        def policy(m):
            if m["start"] == m["producer"] == 1 and m["n"] in (1, 9):
                return 1 - follow(m)
            return follow(m)

        grades = fixture(self.plans, policy)
        for g in grades["t"]:
            if (g["mode"], g["uid"], g["view"], g["n"], g["start"], g["producer"]) == (
                    "edit", "U03", "raw", 1, 1, 1):
                g.update(complete=None, joint=None, kind="change")
        data = a.tables(a.index_grades(grades, self.plans))
        r = next(x for x in data["estimates"] if x["profile"] == "t" and x["mode"] == "edit"
                 and x["scope"] == "defaults" and x["view"] == "raw")
        self.assertEqual((r["switch0"], r["switch1"], r["delta_pp"], r["retain1"]), (8, 0, 25, 7))
        self.assertEqual((r["persist0"], r["reverse0"], r["partner_unresolved0"]), (0, 7, 1))

    def test_fixed_letter_or_position(self):
        for policy, unweighted in [(lambda m: m["labels"].index("A"), -25),
                                   (lambda m: m["labels"].index("B"), 25),
                                   (lambda m: int(a.LAYOUT[m["uid"]][1] == "2"), 0)]:
            for r in self.results(policy)["primary"]:
                self.assertEqual((r["delta_pp"], r["layout_pp"]), (unweighted, 0))

    def test_all_four_call_patterns(self):
        for q in product("KSNI", repeat=4):
            sides = ("".join(q[:2]), "".join(q[2:]))
            r = a.estimate([dict(s0=sides[0], s1=sides[1], layout="A2", band="1-9")])
            ends, misses, retains = [0, 0], [0, 0], [0, 0]
            for s, goal, action in zip((0, 0, 1, 1), (0, 1, 1, 0), q, strict=True):
                if action in "NI":
                    misses[goal] += 1
                else:
                    ends[s if action == "K" else 1-s] += 1
                retains[s] += (s != goal and action in "KI")
            for i in (0, 1):
                self.assertEqual((r[f"end{i}"], r[f"unresolved{i}"], r[f"guard_retain{i}"]),
                                 (ends[i], misses[i], retains[i]))
            self.assertEqual(r["delta_pp"], 100*((q[2] == "S") - (q[0] == "S")))

    def test_reject_drift_and_malformed_grades(self):
        for update in ({"trial_id": "missing"}, {"start": True}, {"joint": False},
                       {"valid": False}, {"finish": "length"}):
            grades = fixture(self.plans, follow)
            grades["t"][0].update(update)
            with self.assertRaises(ValueError):
                a.index_grades(grades, self.plans)
        grades = fixture(self.plans, follow)
        grades["g"].pop()
        with self.assertRaises(ValueError):
            a.index_grades(grades, self.plans)
        for valid, kind, expected in ((True, "change", "N"), (False, "rejected", "I")):
            self.assertEqual(a.action(dict(mode="edit", valid=valid, kind=kind, finish="stop",
                                           joint=None, complete=0, integration={"passes": [False, True]})),
                             expected)

    def test_flag_gate(self):
        with mock.patch.object(a, "sealed", side_effect=AssertionError), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            a.main([])
            for args in (["--sealed"], ["--output", "anything"], ["--seal", "--output", "x"]):
                with self.assertRaises(SystemExit):
                    a.main(args)

    def test_synthetic_export_and_seals(self):
        with tempfile.TemporaryDirectory(dir=a.HERE) as temp, \
                mock.patch.object(a, "preflight", return_value=self.plans):
            root = Path(temp)
            args = ["--sealed", "--output", str(root / "out")]
            for k, pin in a.FREEZES.items():
                p = root / "runs" / ("transfer_" + k)
                p.mkdir(parents=True)
                payload = (b"synthetic\n" * 2) * 2160
                (p / "events.jsonl.gz").write_bytes(gzip.compress(payload))
                seal = dict(freeze=pin, count=2160, events=a.digest(payload))
                (p / "seal.json").write_bytes(a.canonical(seal))
                if k == "t":
                    with self.assertRaises(FileNotFoundError):
                        a.main(args, root)
            (root / "transfer").mkdir()
            raw = a.canonical(dict(profiles=fixture(self.plans, follow)))
            (root / "transfer/grades.json.gz").write_bytes(gzip.compress(raw))
            a.main(args, root)
            with (root / "out/primary.csv").open(newline="") as f:
                self.assertEqual(len(list(csv.DictReader(f))), 6)
            with self.assertRaises(FileExistsError):
                a.main(args, root)
            (p / "events.jsonl.gz").write_bytes(gzip.compress(b"truncated"))
            with self.assertRaisesRegex(ValueError, "archive"):
                a.main(args, root)
            (p / "seal.json").write_bytes(a.canonical(dict(seal, events=a.digest(b"truncated"))))
            with self.assertRaisesRegex(ValueError, "archive"):
                a.main(args, root)
            (p / "seal.json").write_bytes(a.canonical(dict(seal, count=2159)))
            with self.assertRaisesRegex(ValueError, "seal"):
                a.main(args, root)


if __name__ == "__main__":
    unittest.main()
