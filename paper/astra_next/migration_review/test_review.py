"""Offline alignment and tamper tests. No reader judgments are supplied."""

import ast
import csv
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
spec = spec_from_file_location("migration_review", HERE / "review.py")
review = module_from_spec(spec)
spec.loader.exec_module(review)
forms = review.forms


def records(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), strict=True))


class Packets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = review.build()
        cls.key = records(cls.files["key.csv"])
        cls.cases = {case["id"]: case for case in json.loads(
            (HERE.parent / "migrations/spec.json").read_bytes())}

    def test_archive_is_deterministic_and_pending(self):
        forms.check_archive(review.ARCHIVE, self.files)
        self.assertEqual(self.files, review.build())
        report = json.loads(self.files["manifest.json"])
        self.assertEqual(report["status"], "pending")
        self.assertEqual(report["calls_per_reader"], sum(report["calls_by_group"].values()))
        self.assertEqual((report["calls_per_reader"], report["output_labels_per_reader"]), (148, 296))
        for name in ("decisions.csv", "incidents.csv"):
            self.assertEqual(records(self.files[name]), [])
        for name, raw in self.files.items():
            self.assertNotIn(b"@", raw, name)
            self.assertNotRegex(raw, rb"(?i)/(?:home|users)/[^/\s]+/", name)
            if name.startswith(("blind/", "audit/")) and name.endswith(".csv"):
                fixed = 7 if name.endswith("-calls.csv") else 1
                for row in records(raw):
                    values = list(row.values())
                    self.assertTrue(all(values[:fixed]))
                    self.assertEqual(set(values[fixed:]), {""})

    def test_blinding_and_release_placement(self):
        self.assertEqual(len(self.key), 8)
        self.assertEqual(len({row["item"] for row in self.key}), 8)
        orders, sides = [], {}
        for reader in forms.READERS:
            rows = [row for row in self.key if row["reader"] == reader]
            self.assertCountEqual([row["x"] for row in rows], list("0011"))
            order = [row["task"] for row in rows]
            self.assertCountEqual(order, self.cases)
            orders.append(order)
            blind = self.files[f"blind/{reader}/README.md"].decode()
            audit = self.files[f"audit/{reader}/README.md"].decode()
            self.assertNotRegex(blind, r"https?://|M0[1-4]\b|S[12]\b|[VHI]\d\d\b")
            for phase, page in (("blind", blind), ("audit", audit)):
                items = [row["item"] for row in rows]
                self.assertEqual(re.findall(r"^## (P[0-9A-F]{7})", page, re.M), items)
                form = records(self.files[f"{phase}/{reader}/{reader}.csv"])
                self.assertEqual([r["item"] for r in form], items)
            for row in rows:
                uid = row["task"]
                case = self.cases[uid]
                sides[reader, uid] = (row["x"], row["y"])
                self.assertCountEqual(sides[reader, uid], "01")
                for hidden in (case["repo"], case["entry"], case["witness"], case["path"]):
                    self.assertNotIn(hidden, blind)
                for letter in ("x", "y"):
                    side = int(row[letter])
                    src = f"S{side+1}"
                    self.assertEqual(row[f"source_{letter}"], src)
                    text = case["contracts"][side]
                    label = f"**{letter.upper()}**"
                    self.assertIn(f"{label} {text}", blind.split("## " + row["item"])[1].split("## ")[0])
                    section = audit.split("## " + row["item"])[1].split("## ")[0]
                    self.assertIn(f"{label} ({src}) {text}", section)
                    version = case["versions"][side]
                    line, = [line for line in section.splitlines() if line.startswith("- " + src + " ")]
                    self.assertIn(version["tag"], line)
                    self.assertIn(version["revision"] + "/" + case["path"], line)
                    self.assertIn(version["revision"] + "/" + case["license"], line)
        self.assertTrue(all(a != b for a, b in zip(*orders)))
        for uid in self.cases:
            self.assertEqual(sides["r1", uid], sides["r2", uid][::-1])

    def test_all_calls_against_the_literal_tables(self):
        tree = ast.parse((HERE.parent / "migrations/fixtures.py").read_bytes())
        table, = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)]
        extras = json.loads((HERE.parent / "compat_checks/holdout.json").read_bytes())
        for reader in forms.READERS:
            calls = records(self.files[f"audit/{reader}/{reader}-calls.csv"])
            ordered = [r for r in self.key if r["reader"] == reader]
            self.assertEqual([c["item"] for c in calls], [r["item"] for r in ordered for _ in range(37)])
            for row in ordered:
                uid = row["task"]
                examples = []
                for i, entry in enumerate(table[uid]):
                    kw = {"allow_unicode": entry[3]} if len(entry) == 4 else {}
                    examples.append(("V01" if i == 0 else f"H{i:02}", "original", [entry[0]], kw,
                                     (entry[1], entry[1] if len(entry) == 2 else entry[2])))
                for i, extra in enumerate(extras[uid], 1):
                    examples.append((f"I{i:02}", extra["origin"], extra["args"], extra["kwargs"], extra["outputs"]))
                local = [c for c in calls if c["item"] == row["item"]]
                for call, (probe, family, args, kw, outputs) in zip(local, examples, strict=True):
                    self.assertEqual((call["probe"], call["family"]), (probe, family))
                    for col, prefix, value in (("args", "args", args), ("kwargs", "kwargs", kw),
                                               ("expected_x", "x", outputs[int(row["x"])]),
                                               ("expected_y", "y", outputs[int(row["y"])])):
                        self.assertEqual(call[col], prefix + "=" + json.dumps(value, separators=(",", ":")))

    def test_tampered_key_and_extra_files(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            root = Path(tmp)
            for name, raw in self.files.items():
                forms.create(root / name, raw)
            (root / "key.csv").write_bytes(self.files["key.csv"] + b"\n")
            with self.assertRaisesRegex(ValueError, "key.csv"):
                forms.check_archive(root, self.files)
            (root / "key.csv").write_bytes(self.files["key.csv"])
            (root / "blind/r2/extra").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "extra"):
                forms.check_archive(root, self.files)

    def test_moved_calls_swapped_expected_values_and_wrong_reader(self):
        template = self.files["audit/r1/r1-calls.csv"]
        header, *rows = forms.rows(template)
        altered = [r.copy() for r in rows]
        altered[0][5], altered[0][6] = "x=" + rows[0][6][2:], "y=" + rows[0][5][2:]
        for raw in (forms.sheet(header, altered), forms.sheet(header, rows[1:] + rows[:1]),
                    forms.sheet(header, rows[:-1]), self.files["audit/r2/r2-calls.csv"]):
            with self.assertRaises(ValueError):
                list(forms.read_form(raw, template, 7, "calls"))

    def test_changed_input_and_bad_task_alignment(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            path = "migrations/fixtures.py"
            forms.create(Path(tmp) / path, (HERE.parent / path).read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "Unexpected bytes"):
                review.pinned(path, Path(tmp))
        raw = (HERE.parent / "migrations/fixtures.py").read_bytes()
        initial = review.original_rows(raw)["M01"]
        extra = json.loads((HERE.parent / "compat_checks/holdout.json").read_bytes())["M01"]
        with self.assertRaisesRegex(ValueError, "witness"):
            review.probes(self.cases["M01"], initial[::-1], extra)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            review.probes(self.cases["M01"], initial, extra[1:] + extra[-1:])

    def test_blank_cannot_close_round(self):
        with TemporaryDirectory(dir=HERE) as tmp:
            root = Path(tmp)
            for reader in forms.READERS:
                forms.create(root / f"blind/{reader}.csv", self.files[f"blind/{reader}/{reader}.csv"])
            with self.assertRaisesRegex(ValueError, "unexposed"):
                forms.sealed(root, self.files, "blind")
            self.assertFalse((root / "blind.lock.json").exists())

    def test_canonical_side_alignment_and_option_groups(self):
        # Exercise indexing with column names only. No valid ratings are created.
        index = {r["item"]: r for r in self.key}
        by_task = {uid: {reader: {} for reader in forms.READERS} for uid in self.cases}
        for reader in forms.READERS:
            for call in records(self.files[f"audit/{reader}/{reader}-calls.csv"]):
                row = index[call["item"]]
                task = by_task[row["task"]][reader]
                call.update(x_ok=row["source_x"], y_ok=row["source_y"])
                forms.restore(task, forms.CALLS, call, row["x"], row["y"])
        for task in by_task.values():
            self.assertEqual(task["r1"], task["r2"])
            self.assertEqual(len(task["r1"]), 74)
            for field, token in task["r1"].items():
                self.assertEqual(token, "S1" if field.endswith(".0") else "S2")
        grouped = review.paired_counts(by_task)
        expected = json.loads(self.files["manifest.json"])["calls_by_group"]
        self.assertEqual({k: v["pairs"] for k, v in grouped.items()}, expected)
        self.assertEqual(sum(n for k, n in expected.items() if "allow_unicode" in k), 16)
        self.assertEqual(sum(n for k, n in expected.items() if k.endswith("/separating")), 90)


if __name__ == "__main__":
    unittest.main()
