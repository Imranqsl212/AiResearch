"""Synthetic transfer ledgers, document mutations and a complete isolated replay."""
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from ..recount_transfer import test_recount as samples
from . import verify as v


def keep_all():
    rows = []
    for profile in ("t", "g"):
        for meta in samples.r.roster(profile):
            n = meta["n"] or 5
            weights = samples.r.worlds([1]*n + [0]*(10-n), meta["producer"], meta["confirmation"])
            rows.append(dict(meta, profile=profile, trial_id=f"{len(rows):024x}", valid=True,
                             kind="keep" if meta["mode"] == "edit" else "choice",
                             joint=meta["start"], guarded_joint=meta["start"], goal_tenths=list(weights)))
    return rows


def synthetic_article(folder, rows):
    folder.mkdir(exist_ok=True)
    index = {"order": {"table": ["other", "delivered"]},
             "tables": {"delivered": {"caption": "Fixture", "rows": rows}}}
    (folder / "index.json").write_text(json.dumps(index), encoding="utf-8")
    md = ["| " + " | ".join(row) + " |" for row in rows]
    md.insert(1, "| " + " | ".join(["---"]*13) + " |")
    (folder / "blind.md").write_text("**Table 2.** Fixture\n\n" + "\n".join(md), encoding="utf-8")
    tex = [r"\label{tab:delivered}", r"\toprule"]
    for i, row in enumerate(rows):
        cells = [r"\textbf{" + s + "}" if not i else s.replace("-", r"\ensuremath{-}") for s in row]
        tex.append(" & ".join(cells) + r" \\")
    tex.extend([r"\bottomrule", r"\end{table*}"])
    (folder / "blind.tex").write_text("\n".join(tex), encoding="utf-8")


class TableCheck(unittest.TestCase):
    def test_swapped_profiles(self):
        profiles = {k: dict(model=m, manifest=h) for k, (m, h) in v.PROFILES.items()}
        with self.assertRaisesRegex(ValueError, "profile"):
            v.check_profiles({"t": profiles["g"], "g": profiles["t"]})
        profiles["g"]["manifest"] = profiles["t"]["manifest"]
        with self.assertRaisesRegex(ValueError, "Granite"):
            v.check_profiles(profiles)

    def test_different_rows_and_failure_modes(self):
        ledger = keep_all()

        def alter(profile, mode, view, n=None, reply=None, **changes):
            item, = [r for r in ledger if r["start"] == r["producer"] == 0 and r["uid"] == "U10"
                     and r["profile"] == profile and r["mode"] == mode and r["view"] == view
                     and r["n"] == n and r["confirmation"] == reply]
            item.update(changes)

        alter("t", "pair", "masked", joint=1, guarded_joint=1)
        alter("g", "one", "raw", 1, joint=1, guarded_joint=1)
        alter("t", "edit", "count", 1, kind="change", joint=None, guarded_joint=None)
        alter("t", "edit", "posterior", 9, kind="change", joint=None, guarded_joint=None)
        alter("g", "edit", "confirmed", 5, 1, kind="change", joint=1, guarded_joint=1)
        alter("g", "edit", "confirmed", 5, 0, kind="rejected", valid=False, joint=None)
        alter("t", "one", "confirmed", 5, 0, kind="invalid", valid=False, joint=None)
        rows = v.project(reversed(ledger))
        self.assertEqual(rows[1], "Qwen3 Pair 97.5 2.5 100.0 0.0 +2.5 -2.5 50.00 50.00 50.00 40 0".split())
        self.assertEqual(rows[2], "Qwen3 One 100.0 0.0 100.0 0.0 0.0 0.0 50.00 50.00 50.00 40 0".split())
        self.assertEqual(rows[3][-5:], ["50.00", "49.95", "49.55", "40", "0"])
        self.assertEqual(rows[4][:4], ["Granite", "Pair", "100.0", "0.0"])
        self.assertEqual(rows[5][4:9], ["99.9", "0.9", "-0.1", "+0.9", "50.40"])
        self.assertEqual(rows[6][-2:], ["40", "1"])

    def test_missing_duplicate_and_corrupted_grades(self):
        ledger = keep_all()
        for bad in (ledger[:-1], [ledger[1], *ledger[1:]]):
            with self.assertRaises(ValueError):
                v.project(bad)
        for changes in [dict(goal_tenths=[0, 0]), dict(guarded_joint=None), dict(joint=True),
                        dict(valid=False), dict(trial_id=ledger[1]["trial_id"]), dict(start=False)]:
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                v.project([dict(ledger[0], **changes), *ledger[1:]])

    def test_document_drift(self):
        rows = v.project(keep_all())
        with tempfile.TemporaryDirectory() as tmp:
            article = Path(tmp)
            for name in ("index.json", "blind.md", "blind.tex"):
                synthetic_article(article, rows)
                target = article / name
                data = target.read_bytes()
                for before, after in ((b"100.0", b"99.9"), (b"Told R", b"Told P")):
                    target.write_bytes(data.replace(before, after, 1))
                    with self.subTest(name=name), self.assertRaisesRegex(ValueError, name):
                        v.check_article(article, rows)

    def test_isolated_replay(self):
        # Only ship the seven fixed controls, independent script and new synthetic evidence.
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base / "review copy/paper/astra_next"
            for name in [*samples.r.DATA, "recount_transfer/recount.py", "table_check/verify.py"]:
                (root / name).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(v.ROOT / name, root / name)
            fixtures = samples.r.Fixtures()
            (root / "runs").mkdir()
            # Put the required profile IDs in the artificial headers before fixture generation.
            # The isolated subprocess uses the unmodified recount on those synthetic records.
            assignment = samples.r.assignment
            def labelled(db, header, i, meta):
                header["model"], header["manifest"] = v.PROFILES[header["wave"][-1]]
                return assignment(db, header, i, meta)
            with patch.object(samples.r, "assignment", labelled):
                for k in "tg":
                    samples.write_wave(fixtures, root / "runs", k)
            executions = samples.r.encode(samples.synthetic_executions(fixtures))
            (root / "transfer/executions.json.gz").write_bytes(gzip.compress(executions, mtime=0))
            rows = [v.HEADER]
            for model in ("Qwen3", "Granite"):
                rows.append([model, *"Pair 50.0 50.0 50.0 50.0 0.0 0.0 50.00 50.00 50.00 40 40".split()])
                rows.append([model, *"One 100.0 0.0 100.0 0.0 0.0 0.0 50.00 50.00 50.00 40 40".split()])
                rows.append([model, *"Edit 100.0 0.0 80.0 60.0 -20.0 +60.0 70.00 50.00 47.50 40 40".split()])
            synthetic_article(root / "article", rows)
            with self.assertRaisesRegex(ValueError, "outside"):
                v.verify(root, root / "article")

            def inventory():
                return {p: samples.r.digest(p.read_bytes()) if p.is_file() else None for p in base.rglob("*")}

            before = inventory()
            command = [sys.executable, "-I", "-B", "-S", str(root / "table_check/verify.py"),
                       "--temp-dir", str(base)]
            result = subprocess.run(command, cwd=base, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Verified Table 2 (delivered)", result.stdout)
            self.assertEqual(before, inventory())


if __name__ == "__main__":
    unittest.main()
