"""Only authored receipts, temporary synthetic profiles and stubbed return values."""
from copy import deepcopy
import gzip
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .. import js_grading, record
from ..js_transfer import grade, plan
from . import reference, score


def synthetic_reply(profile, m):
    uid, view, start = m["uid"], m["view"], m["start"]
    files = plan.corpus()[uid]["files"]
    if m["mode"] == "one":
        return record.dump(dict(answer=m["labels"][start]))
    if uid == "C09" and view == "raw":
        return "KEEP"
    if uid == "C09" and view == "confirmed":
        return "bad delivery"
    file = files[start]
    if uid == "C08":
        if view == "raw" and profile == "t":
            file = f"drift{start}\n"
        elif view == "posterior":
            file = f"switch{1-start}\n"
        elif view == "confirmed":
            file = "broken0\n"
    elif uid == "C11" and view == "confirmed":
        file = f"timeout{1-start}\n"
    return "```js\n" + file + "```"


def fixture(root):
    for name in plan.SOURCES:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(record.ROOT / name, path)
    (root / "js_compat").mkdir()
    for profile in plan.PROFILES_USED:
        wave = plan.wave(profile)
        h = record.freeze(wave, *plan.PROFILES[profile], plan.plan(profile),
                          plan.SOURCES, plan.DESIGN, root)
        folder = root / "runs" / wave
        _, rows = record.frozen(folder, root)
        events = []
        previous = record.obj_hash(h)
        for row in rows:
            response = synthetic_reply(profile, row["meta"])
            start = record.started(h, row, previous, h["frozen_utc"])
            end = dict(start, status="received", finish="stop", response=response,
                       input_tokens=40, output_tokens=15, seconds=0, reported=h["model"],
                       response_sha256=record.digest(response), finished_utc=h["frozen_utc"])
            events.extend([start, end])
            previous = record.obj_hash(end)
        raw = record.lines(events)
        (folder / "events.jsonl.gz").write_bytes(gzip.compress(raw, mtime=0))
        (folder / "seal.json").write_text(record.dump(dict(count=len(rows), freeze=record.obj_hash(h),
                                                            events=record.digest(raw))))
    stub = root / "stub"
    stub.mkdir()
    (stub / "driver").write_bytes(b"fixture")
    (stub / "build.json").write_text(record.dump(
        dict(runner=js_grading.runner_digest(), binary=record.digest(b"fixture"),
             node=js_grading.NODE, v8=js_grading.V8,
             bundles=json.loads((root / "js_grading/bundles.json").read_bytes()))))
    return stub


def stub(data):
    def result(code, uid, x, *, build_dir):
        case = plan.corpus()[uid]
        if code in case["files"]:
            side = case["files"].index(code)
        else:
            side = int(code.strip()[-1])
        if grade.same(data[uid]["input"], x):
            if code.startswith("timeout"):
                return dict(status="timeout")
            field = "changed_setting" if code.startswith("drift") else "reference"
            side ^= code.startswith("switch")
            return dict(status="ok", output=data[uid][field][side])
        if code.startswith("broken"):
            return dict(status="syntax")
        row = next(e for e in case["examples"] if grade.same(e["input"], x))
        return dict(status="ok", output=row["outputs"][side])
    return result


class NinthInput(unittest.TestCase):
    def test_reference_receipt(self):
        with patch.object(js_grading, "execute", side_effect=AssertionError("unexpected execution")):
            data = reference.verified()
            self.assertEqual(len(data), 14)
            self.assertEqual(reference.reference(data)["comparisons"], 28)
            self.assertEqual(len(score.check_design()), 64)
            self.assertEqual(data["C16"]["reference"], data["C16"]["changed_setting"])
            self.assertFalse(grade.same(False, 0))

    def test_intersection_and_exact_types(self):
        binary, code, uid = "0" * 64, "fake", "C08"
        probes = {uid: dict(input="test", reference=[False, "other"])}
        key = grade.key_for(js_grading.runner_digest(), binary, uid, code, "test")
        for before, value, matched, after in [(0, 0, None, None), (0, False, 0, 0),
                                               (1, False, 0, None), (None, False, 0, None),
                                               (1, "other", 1, 1)]:
            bank = grade.Bank(binary, entries={key: dict(status="ok", output=value)})
            assignments = [(dict(uid=uid, joint=before, trial_id="trial"), code)]
            rows, links = score.apply(assignments, probes, bank)
            self.assertEqual((rows[0]["joint"], links["trial"]["probe"]), (after, matched))
            self.assertEqual(assignments[0][0]["joint"], before)

    def test_incomplete_and_wrong_controls(self):
        with TemporaryDirectory() as d, patch.object(js_grading, "execute") as execute:
            root = Path(d)
            build = fixture(root)
            with self.assertRaisesRegex(ValueError, "both JS seals"):
                score.run(build, root=root)
            execute.assert_not_called()
            execute.side_effect = stub(reference.verified())
            grade.score_all("t", build, root=root)
            execute.reset_mock()
            with self.assertRaisesRegex(ValueError, "both JS seals"):
                score.run(build, root=root)
            execute.assert_not_called()
            grade.score_all("g", build, root=root)
            execute.reset_mock()
            execute.side_effect = lambda *a, **kw: dict(status="exception")
            with self.assertRaisesRegex(ValueError, "authored reference disagrees"):
                score.run(build, root=root)
            self.assertEqual(execute.call_count, 1)
            self.assertIn(execute.call_args.args[0], plan.corpus()["C08"]["files"])
            self.assertFalse((root / "js_compat/secondary.json.gz").exists())
            execute.reset_mock()
            (root / "runs/js_transfer_g/seal.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "receipt drift"):
                score.run(build, root=root)
            execute.assert_not_called()

    def test_both_profiles(self):
        data = reference.verified()
        with TemporaryDirectory() as d, patch.object(js_grading, "execute", side_effect=stub(data)) as execute:
            root = Path(d)
            build = fixture(root)
            paths = [root / f"js_transfer/grades_{p}.json.gz" for p in plan.PROFILES_USED]
            for p in plan.PROFILES_USED:
                grade.score_all(p, build, root=root)
            saved = [p.read_bytes() for p in paths]
            execute.reset_mock()
            summary = score.run(build, root=root)
            path = root / "js_compat/secondary.json.gz"
            record_bytes = path.read_bytes()
            doc = grade.unseal(gzip.decompress(record_bytes))
            self.assertEqual(execute.call_count, 28 + len(doc["entries"]))
            self.assertTrue(all(grade.same(x, data[uid]["input"])
                                for (_,uid,x), _ in execute.call_args_list))
            self.assertEqual([p.read_bytes() for p in paths], saved)
            self.assertEqual(len(doc["trials"]), 536)
            self.assertEqual(len({e["key"] for e in doc["trials"].values()}), len(doc["entries"]))
            all_edits = summary["overall"]
            self.assertEqual((all_edits["rows"], all_edits["copies"], all_edits["files"]), (560, 496, 536))
            self.assertEqual((all_edits["passed_8"], all_edits["passed_9"], all_edits["losses"]),
                             (528, 496, 32))
            self.assertEqual(all_edits["loss_kind"],
                             {"other_value":8, "other_reference":16, "timeout":8})
            self.assertEqual(all_edits["loss_fraction"], 32 / 528)
            self.assertEqual(summary["by_condition"]["raw"]["rows"], 224)
            self.assertEqual(summary["by_task"]["C08"]["overall"]["rows"], 40)
            t = summary["by_profile"]["t"]
            self.assertEqual((t["overall"]["rows"], t["overall"]["losses"]), (280, 20))
            c08 = t["by_task"]["C08"]["by_condition"]
            self.assertEqual(c08["raw"]["guarded"]["delta"],
                             dict(preservation=-1, repair=0, success=-.5))
            self.assertEqual(c08["posterior"]["strict"]["delta"],
                             dict(preservation=0, repair=-1, success=-.5))
            self.assertIsNone(c08["confirmed"]["loss_fraction"])
            self.assertEqual(c08["confirmed"]["probe_status"], {"ok":4})
            no_file = t["by_task"]["C09"]["by_condition"]
            self.assertEqual(no_file["raw"]["keep"], 8)
            self.assertEqual(no_file["confirmed"]["guarded"]["extended"]["preservation"], 1)
            self.assertEqual(no_file["confirmed"]["strict"]["extended"]["preservation"], 0)
            self.assertEqual(no_file["confirmed"]["invalid"], 4)
            self.assertEqual(t["by_task"]["C11"]["by_condition"]["confirmed"]["guarded"]["delta"],
                             dict(preservation=0, repair=-1, success=-.5))

            execute.side_effect = AssertionError("unexpected execution")
            self.assertEqual(score.run(root=root), summary)
            with self.assertRaisesRegex(ValueError, "overwrite"):
                score.run(build, root=root)
            # Only mutate the secondary receipt in this loop. Reuse one verified primary replay.
            baseline = score.primary(root)
            for target in ("missing", "extra", "output", "trial", "binding", "summary"):
                edited = deepcopy(doc)
                entries = edited["entries"]
                key = next(iter(entries))
                if target == "missing":
                    del entries[key]
                elif target == "extra":
                    entries["unused"] = entries[key]
                elif target == "output":
                    entries[key] = {"status":"syntax"}
                elif target == "trial":
                    edited["trials"].popitem()
                elif target == "binding":
                    edited["binding"]["profiles"]["t"]["grades_sha256"] = "bad"
                else:
                    edited["summary"]["overall"]["rows"] = -1
                path.write_bytes(gzip.compress(grade.seal(edited), mtime=0))
                with patch.object(score, "primary", return_value=baseline), self.assertRaises(ValueError):
                    score.run(root=root)
            path.write_bytes(record_bytes)
            altered = grade.unseal(gzip.decompress(saved[1]))
            altered["grades"][0]["valid"] = False
            altered["grades"][0]["kind"] = "edited"
            paths[1].write_bytes(gzip.compress(grade.seal(altered), mtime=0))
            with self.assertRaisesRegex(ValueError, "changed JS grades"):
                score.run(root=root)


if __name__ == "__main__":
    unittest.main()
