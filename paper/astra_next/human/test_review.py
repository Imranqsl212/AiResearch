"""Offline structural tests. No responses, submitted reviews or endorsements."""
from collections import Counter
import csv
import io
import json
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest


HERE = Path(__file__).resolve().parent
review = SimpleNamespace(**runpy.run_path(str(HERE / "review.py")))


def columns(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline="")))


class PacketTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = review.build()
        cls.key = columns(cls.files["key.csv"])
        cases, cls.records, cls.sources, cls.holdout = review.read_data(HERE.parent)
        cls.cases = {c["id"]: c for c in cases}

    def test_reproducible_and_pending(self):
        self.assertEqual(self.files, review.build())
        review.check_archive(review.ARCHIVE, self.files)
        manifest = json.loads(self.files["manifest.json"])
        self.assertEqual(manifest["status"], "pending")
        self.assertEqual(manifest["output_labels_per_reader"], 740)
        self.assertEqual(manifest["calls_per_reader"], {
            "visible": 10, "hidden_separating": 63, "hidden_shared": 57,
            "additional_separating": 108, "additional_shared": 64, "additional_named": 68})
        for name in ("incidents.csv", "decisions.csv"):
            self.assertFalse(columns(self.files[name]))

    def test_changed_source_or_packet_fails(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            review.create(root / "upstream/cases.json", b"[]")
            with self.assertRaisesRegex(ValueError, "Unexpected input"):
                review.read_data(root)
            packets = root / "packets"
            for name, raw in self.files.items():
                review.create(packets / name, raw)
            (packets / "key.csv").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Packet mismatch"):
                review.check_archive(packets, self.files)
            with self.assertRaises(FileExistsError):
                review.create(packets / "key.csv", b"changed")

    def test_blind_minimal_and_counterbalanced(self):
        self.assertEqual(len(set(row["item"] for row in self.key)), 20)
        orders, sides = [], []
        for reader in review.READERS:
            key = [row for row in self.key if row["reader"] == reader]
            orders.append([k["task"] for k in key])
            sides.append({k["task"]: k["x"] for k in key})
            self.assertEqual(set(orders[-1]), set(self.cases))
            self.assertEqual(Counter(sides[-1].values()), {"0": 5, "1": 5})
            folder = f"blind/{reader}/"
            self.assertEqual({name[len(folder):] for name in self.files if name.startswith(folder)},
                             {"README.md", f"{reader}.csv"})
            guide = self.files[folder + "README.md"].decode()
            self.assertNotRegex(guide, r"https?://|U\d\d|[VHI]\d\d|[a-f0-9]{40}|counterfactual")
            forms = columns(self.files[folder + reader + ".csv"])
            self.assertEqual([f["item"] for f in forms], [k["item"] for k in key])
            for form, row in zip(forms, key, strict=True):
                self.assertFalse(any(v for k, v in form.items() if k != "item"))
                case = self.cases[row["task"]]
                self.assertNotIn(case["entry"], guide)
                self.assertNotIn(case["project"], guide)
                page = guide.split("## " + row["item"] + "\n")[1].split("## ")[0]
                req = [c.replace(case["entry"] + "(", "f(") for c in case["contracts"]]
                self.assertIn(f"**X** {req[int(row['x'])]}\n\n**Y** {req[int(row['y'])]}", page)
        self.assertNotEqual(orders[0], orders[1])
        self.assertTrue(all(sides[0][uid] != sides[1][uid] for uid in self.cases))

    def test_all_links_calls_and_labels_in_both_orientations(self):
        for reader in review.READERS:
            folder = f"audit/{reader}/"
            guide = self.files[folder + "README.md"].decode()
            items = columns(self.files[folder + reader + ".csv"])
            checks = columns(self.files[folder + reader + "-calls.csv"])
            self.assertEqual((len(items), len(checks)), (10, 370))
            for item, key in zip(items, (k for k in self.key if k["reader"] == reader), strict=True):
                self.assertEqual(item["item"], key["item"])
                self.assertFalse(any(v for k, v in item.items() if k != "item"))
                uid = key["task"]
                case, record = self.cases[uid], self.records[uid]
                page = guide.split("## " + key["item"] + " · ")[1].split("## ")[0]
                for source in record["sources"]:
                    for k in ("source", "license_url"):
                        self.assertIn(source[k], page)
                for anchor in self.sources[uid]["anchors"].values():
                    self.assertIn(anchor["url"], page)
                for letter in "xy":
                    side = int(key[letter])
                    tag = "S" + str(record["variants"][side]["source_index"] + 1)
                    self.assertEqual(key["source_" + letter], tag)
                    self.assertIn(f"**{letter.upper()}** ({tag},", page)
                calls = [c for c in checks if c["item"] == item["item"]]
                self.assertEqual(len(calls), 37)
                for index, row in enumerate(calls):
                    self.assertFalse(row["note"] or row["x_ok"] or row["y_ok"])
                    if index < 13:
                        example = case["examples"][index]
                        args = example["input"] if uid == "U09" else [example["input"]]
                        kwargs, pair = {}, example["outputs"]
                        self.assertEqual(row["probe"], f"H{index:02}" if index else "V01")
                    else:
                        example = self.holdout[uid][index - 13]
                        args, kwargs, pair = example["args"], example["kwargs"], example["outputs"]
                        self.assertEqual(row["probe"], f"I{index - 12:02}")
                        self.assertEqual(row["family"], example["origin"])
                    self.assertEqual(row["args"], "args=" + review.encode(args))
                    self.assertEqual(row["kwargs"], "kwargs=" + review.encode(kwargs))
                    for letter in "xy":
                        self.assertEqual(row["expected_" + letter],
                                         letter + "=" + review.encode(pair[int(key[letter])]))

    def test_blank_exposed_or_incomplete_forms_rejected(self):
        with TemporaryDirectory() as temp:
            private = Path(temp)
            for reader in review.READERS:
                review.create(private / f"blind/{reader}.csv", self.files[f"blind/{reader}/{reader}.csv"])
            for action in ("blind", "audit", None):
                with self.assertRaisesRegex(ValueError, "unexposed"):
                    review.sealed(private, self.files, action)
            self.assertFalse(list(private.glob("*.lock.json")))
        with self.assertRaisesRegex(ValueError, "unexposed"):
            review.validate({"exposed": "unsure"}, review.BLIND, "test")
        with self.assertRaisesRegex(ValueError, "x_ok"):
            review.validate({"x_ok": ""}, review.CALLS, "test")

    def test_duplicate_moved_or_modified_calls_fail(self):
        raw = self.files["audit/r1/r1-calls.csv"]
        header, first, second, *tail = review.rows(raw)
        for changed in ([first, first, *tail], [second, first, *tail], [first, *tail],
                        [[*first[:5], first[6], first[5]], second, *tail]):
            with self.assertRaises(ValueError):
                list(review.read_form(review.sheet(header, changed), raw, 7, "calls"))

    def test_pair_projection_and_denominators_with_structural_markers(self):
        # Route the item codes themselves through the projection. These strings
        # cannot pass form validation and never enter a returned form or receipt.
        records = {}
        for key in self.key:
            task = records.setdefault(key["task"], {}).setdefault(key["reader"], {})
            for fields in (review.BLIND, review.AUDIT):
                markers = dict.fromkeys(fields, key["item"])
                review.restore(task, fields, markers, key["x"], key["y"])
            for name in ["V01", *[f"H{i:02}" for i in range(1, 13)], *[f"I{i:02}" for i in range(1, 25)]]:
                marker = {"probe": name, "x_ok": "side-" + key["x"], "y_ok": "side-" + key["y"]}
                review.restore(task, review.CALLS, marker, key["x"], key["y"])
                self.assertEqual((task[name + ".0"], task[name + ".1"]), ("side-0", "side-1"))
        _, stats, recognition = review.compare(records)
        self.assertEqual(sum(recognition.values()), 20)
        self.assertEqual(stats["plausibility"]["pairs"], 20)
        self.assertEqual(stats["supported"]["pairs"], 20)
        self.assertEqual([stats[g + "_labels"]["pairs"] for g in ("visible", "hidden", "additional")],
                         [20, 240, 480])
        paired = review.summarize_calls(records)
        self.assertEqual({k: v["pairs"] for k, v in paired.items()},
                         json.loads(self.files["manifest.json"])["calls_per_reader"])
        self.assertTrue(all(v["both_pass"] == 0 for v in paired.values()))

    def test_resolution_precedence(self):
        for method in ("consensus", "third"):
            with self.assertRaisesRegex(ValueError, "failed gate"):
                review.disposition("eligible", "yes", method, "retain", "test")
            self.assertEqual(review.disposition("exclude", "yes", method, "revise", "test"), "exclude")
            self.assertEqual(review.disposition("eligible", "yes", method, "revise", "test"), "revise")
        with self.assertRaisesRegex(ValueError, "unresolved"):
            review.disposition("eligible", "no", "unresolved", "retain", "test")
        self.assertEqual(review.disposition("revise", "no", "unresolved", "exclude", "test"), "exclude")


if __name__ == "__main__":
    unittest.main()
