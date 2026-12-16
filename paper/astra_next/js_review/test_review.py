"""Offline checks on fresh blanks and synthetic mutations. No reader returns."""

import csv
import io
import json
import tempfile
import unittest
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from unittest.mock import patch

spec = spec_from_file_location("js_review", Path(__file__).with_name("review.py"))
review = module_from_spec(spec)
spec.loader.exec_module(review)


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode(), newline=""), strict=True))


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.data = review.read_inputs()
        self.files = review.build()
        self.key = rows(self.files["coordinator/key.csv"])
        self.cases = {c["id"]: c for c in self.data["cases/js/cases.json"]}

    def test_reproducible_blank_archive(self):
        manifest = self.files["manifest.json"]
        self.assertEqual(review.sha(manifest), (review.HERE / "manifest.sha256").read_text().strip())
        self.assertEqual(json.loads(manifest)["files_sha256"],
                         {k: review.sha(v) for k, v in self.files.items() if k != "manifest.json"})
        self.assertEqual(self.files, review.build())
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "blanks"
            review.write_new(out, self.files)
            with self.assertRaises(FileExistsError):
                review.write_new(out, self.files)
            self.assertEqual(self.files, {str(p.relative_to(out)): p.read_bytes()
                                          for p in out.rglob("*") if p.is_file()})
            # Even an alias of a checkout must stay out of bounds.
            alias = Path(tmp) / "alias"
            alias.symlink_to(out, target_is_directory=True)
            with patch.object(review, "REPOSITORY", out.resolve()), self.assertRaises(ValueError):
                review.write_new(alias / "forbidden", self.files)

    def test_drift_rejected_before_decode(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = root / next(iter(review.PINS))
            first.parent.mkdir(parents=True)
            first.write_bytes(b"synthetic drift")
            with self.assertRaisesRegex(ValueError, "Source changed"):
                review.read_inputs(root)

    def test_pairing_and_blind_allowlist(self):
        ids = "C08 C09 C11 C12 C15 C16 C19 C20 C23 C24 C27 C28 C31 C32".split()
        self.assertEqual(len({r["item"] for r in self.key}), 28)
        self.assertEqual(Counter((r["task"], r["x"]) for r in self.key),
                         Counter((uid, i) for uid in ids for i in "01"))
        orders = []
        for reader in review.READERS:
            entries = [r for r in self.key if r["reader"] == reader]
            orders.append([r["task"] for r in entries])
            self.assertEqual(sorted(orders[-1]), ids)
            self.assertEqual(Counter((self.cases[r["task"]]["project"], r["x"])
                                     for r in entries).most_common(1)[0][1], 1)
            base = f"blind/{reader}/"
            self.assertEqual({k for k in self.files if k.startswith(base)},
                             {base + "README.md", base + reader + ".csv"})
            form = rows(self.files[base + reader + ".csv"])
            self.assertEqual([r["item"] for r in form], [r["item"] for r in entries])
            self.assertTrue(all(value == "" for r in form for k, value in r.items() if k != "item"))
            pages = self.files[base + "README.md"].decode()
            self.assertNotRegex(pages, r"\bC\d\d\b|https?://|transform\(|\b[HVN]\d\d\b|~~~")
            intro, *blocks = pages.strip().split("\n\n## ")
            self.assertEqual(intro, (review.HERE / "blind.md").read_text().strip())
            for entry, block in zip(entries, blocks, strict=True):
                uid = entry["task"]
                req = self.cases[uid]["contracts"]
                self.assertEqual(sorted([entry["x"], entry["y"]]), ["0", "1"])
                self.assertEqual(block.split("\n\n"), [entry["item"], review.TASKS[uid][1],
                                 "**X** " + req[int(entry["x"])], "**Y** " + req[int(entry["y"])]])
        self.assertNotEqual(*orders)

    def test_audit_preserves_each_source_and_label(self):
        for reader in review.READERS:
            base = f"audit/{reader}/"
            guide = self.files[base + "README.md"].decode()
            form = rows(self.files[base + reader + ".csv"])
            calls = rows(self.files[base + reader + "-calls.csv"])
            selected = [r for r in self.key if r["reader"] == reader]
            self.assertEqual([r["item"] for r in form], [r["item"] for r in selected])
            self.assertTrue(all(value == "" for r in form for k, value in r.items() if k != "item"))
            self.assertEqual(len(calls), 126)
            for index, entry in enumerate(selected):
                uid = entry["task"]
                case = self.cases[uid]
                block = guide.split("## " + entry["item"])[1].split("\n## ")[0]
                self.assertIn(case["source"], block)
                self.assertIn("[" + case["license"] + "]", block)
                self.assertIn("@" + case["version"], block)
                for side in "xy":
                    i = int(entry[side])
                    self.assertIn(f'**{side.upper()}** {case["contracts"][i]}\n\n~~~js\n'
                                  + case["files"][i] + "~~~", block)
                ninth = self.data["js_evidence/extensions.json"]["probes"][uid]
                source = case["examples"] + [{"input": ninth["input"], "outputs": ninth["reference"]}]
                for j, original in enumerate(source):
                    call = calls[9 * index + j]
                    self.assertEqual(call["item"], entry["item"])
                    self.assertEqual(call["probe"], ("V01", "H01", "H02", "H03", "H04",
                                                     "H05", "H06", "H07", "N09")[j])
                    self.assertEqual(call["input"], "input=" + review.encode(original["input"]))
                    for side in "xy":
                        value = original["outputs"][int(entry[side])]
                        self.assertEqual(call["expected_" + side], side + "=" + review.encode(value))
                    self.assertEqual(list(call.values())[5:], [""] * 4)

    def test_comparison_joins_matching_sides_without_judgments(self):
        lookup = {(e["reader"], e["task"]): e for e in self.key}
        ledger = rows(self.files["coordinator/comparison.csv"])
        self.assertEqual(len({(r["task"], r["criterion"], r["side"], r["probe"])
                              for r in ledger}), 14 * (5 + 9 + 3 * 9))
        self.assertEqual(len(ledger), 574)
        for row in ledger:
            self.assertEqual(list(row.values())[10:], [""] * 7)
            expected = {"unstated": "no", "plausibility": "3 or 4"}.get(row["criterion"], "yes")
            self.assertEqual(row["pass_rule"], expected)
            for reader in review.READERS:
                entry = lookup[reader, row["task"]]
                self.assertEqual(row[reader + "_item"], entry["item"])
                field = row[reader + "_field"]
                self.assertIn(field, getattr(review, row["form"].upper()).split())
                if row["side"] == "both":
                    self.assertEqual(field, row["criterion"])
                else:
                    self.assertEqual(entry[field[-1]], row["side"])
                    self.assertEqual(field[:-2], row["criterion"])
        for name, fixed in (("receipts", 3), ("disposition", 1), ("incidents", 0)):
            records = rows(self.files[f"coordinator/{name}.csv"])
            self.assertTrue(all(not any(list(r.values())[fixed:]) for r in records))

    def test_synthetic_mutations(self):
        self.assertEqual(review.encode({"z": False, "a": 0}), '{"z":false,"a":0}')
        extra = self.data["js_evidence/extensions.json"]
        extra["substitutions"] = "UNPUBLISHED_MARKER"
        extra["probes"]["C08"]["changed_setting"] = "UNPUBLISHED_MARKER"
        with patch.object(review, "read_inputs", return_value=self.data):
            self.assertEqual(self.files, review.build())
        extra["probes"]["C08"]["input"] = "different input"
        with self.assertRaisesRegex(ValueError, "ninth input"):
            review.load_tasks(self.data)


if __name__ == "__main__":
    unittest.main()
