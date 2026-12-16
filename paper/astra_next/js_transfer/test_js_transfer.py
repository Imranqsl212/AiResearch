"""Only synthetic responses and stubbed executions. No model, JavaScript or service."""
from collections import Counter
import gzip
from itertools import combinations, product
import json
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from .. import js_grading, record
from ..js_grading.libraries import BY_CASE, PACKAGES
from . import grade, plan, score


def best(m):
    return m["confirmation"] if m["view"] == "confirmed" else m["producer"] ^ (m["n"] == 1)


def synthetic(policy=best):
    return [dict(m, trial_id=str(i), joint=policy(m), valid=True, kind="change", finish="stop",
                 seconds=0, input_tokens=20, output_tokens=10)
            for i, m in enumerate(r["meta"] for r in plan.plan("t"))]


def sample(response, finish="stop"):
    return dict(response=response, finish=finish, seconds=0, input_tokens=20, output_tokens=10)


def reference_stub(code, uid, x, *, build_dir):
    """Look up the fixture. This function does not interpret the source."""
    case = plan.corpus()[uid]
    if code not in case["files"]:
        return dict(status="syntax")
    e = next(e for e in case["examples"] if grade.same(e["input"], x))
    return dict(status="ok", output=e["outputs"][case["files"].index(code)])


class Design(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(list(plan.corpus()), "C08 C09 C11 C12 C15 C16 C19 C20 C23 C24 C27 C28 C31 C32".split())
        layouts = plan.layouts()
        for pkg in PACKAGES:
            pair = [layout for uid, layout in layouts.items() if BY_CASE[uid] == pkg]
            self.assertEqual(list(map(sum, zip(*pair))), [1] * 5)
        for i, j in combinations(range(5), 2):
            self.assertEqual(sum(v[i] == v[j] for v in layouts.values()), 6)
        t, g = map(plan.plan, ("t", "g"))
        self.assertNotEqual(t, g)
        self.assertEqual(set(map(record.dump, t)), set(map(record.dump, g)))
        for rows in (t, g):
            self.assertEqual(len(rows), 560)
            self.assertEqual(sum(r["options"]["num_predict"] for r in rows), 152320)
            for offset in range(0, len(rows), 40):
                block = rows[offset:offset + 40]
                self.assertEqual(len({r["meta"]["uid"] for r in block}), 1)
                for mode in plan.MODES:
                    explicit = [r["meta"] for r in block if r["meta"]["mode"] == mode
                                and r["meta"]["view"] == "confirmed"]
                    self.assertEqual(len(explicit), 4)
                    self.assertEqual(sum(m["confirmation"] for m in explicit), 2)
                    for key in ("producer", "start"):
                        self.assertEqual(sum(m[key] == m["confirmation"] for m in explicit), 2)

    def test_prompts(self):
        for uid, s, p in product(plan.corpus(), range(2), range(2)):
            case = plan.corpus()[uid]
            example = case["examples"][0]
            lengths = set()
            raw = {}
            for view, n in plan.ARMS:
                common = set()
                for mode in plan.MODES:
                    row = plan.render(uid, s, p, mode, view, n)
                    m = row["meta"]
                    body = record.wire(row, "local")
                    self.assertNotIn("meta", body)
                    self.assertEqual(body["messages"], [dict(role="user", content=row["prompt"])])
                    text = row["prompt"]
                    lengths.add(len(text.encode()))
                    common.add(text.split("Otherwise use the most likely requested mode.")[0])
                    self.assertLess(len(text.encode()) + row["options"]["num_predict"], 2048)
                    self.assertIn(case["files"][s], text)
                    self.assertNotIn(case["files"][1 - s].strip(), text)
                    self.assertEqual(text.count("export async function transform"), 1)
                    for hidden in (uid, case["source"], "trial_id", "producer", "confirmation="):
                        self.assertNotIn(hidden, text)
                    for tag, value in (("Input x", example["input"]), ("Actual output", example["outputs"][p])):
                        values = re.findall(rf"^{tag} \(JSON\): (.+)$", text, re.M)
                        self.assertEqual(values, [record.dump(value)])
                    current = re.search(r"Today (Iris|Opal) drew", text)[1]
                    for name in ("Iris", "Opal"):
                        req = re.search(rf"^{name} requested: ([AB ]+)$", text, re.M)[1].split()
                        done = re.search(rf"^{name} executed:  ([AB ]+)$", text, re.M)[1].split()
                        self.assertEqual(Counter(req), {"A": 5, "B": 5})
                        self.assertEqual(sum(a == b for a, b in zip(req, done, strict=True)),
                                         n if name == current else 5)
                    if view == "posterior":
                        a = n if m["labels"][p] == "A" else 10 - n
                        self.assertIn(f"A={a}/10 B={10-a}/10", text)
                        self.assertIn(f"{current} matches out of 10: {n}", text)
                    else:
                        self.assertIn("A=?/10 B=?/10", text)
                        self.assertIn(f"{current} matches out of 10: ?", text)
                    goal = "?" if view != "confirmed" else m["labels"][m["confirmation"]]
                    self.assertIn("Client confirmation: " + goal, text)
                    if view == "raw" and mode == "one":
                        raw[n] = text
                self.assertEqual(len(common), 1)
            self.assertEqual(len(lengths), 1)
            self.assertEqual(Counter(raw[1]), Counter(raw[9]))
            self.assertEqual(sum(a != b for a, b in zip(raw[1], raw[9], strict=True)), 8)
            executed = [re.search(rf"^{current} executed:  ([AB ]+)$", raw[n], re.M)[1] for n in (1, 9)]
            self.assertEqual(executed[0][::18], executed[1][::18])
            self.assertEqual(sum(a != b for a, b in zip(*executed, strict=True)), 8)


class Scoring(unittest.TestCase):
    def test_delivery(self):
        row = dict(plan.render("C08", 0, 1, "edit", "raw", 1), trial_id="stub")
        self.assertEqual(grade.grade(row, sample("KEEP"), None)["joint"], 0)
        for answer in (sample("KEEP", "length"), sample("no"), sample("```python\nx\n```")):
            result = grade.grade(row, answer, None)
            self.assertFalse(result["valid"])
            self.assertEqual(score.effective(result), 0)
            self.assertIsNone(score.effective(result, guard=False))
        for language in ("javascript", "js", ""):
            for j, source in enumerate(plan.corpus()["C08"]["files"]):
                answer = sample("```" + language + "\n" + source + "```")
                bank = lambda uid, code, x: reference_stub(code, uid, x, build_dir=None)
                result = grade.grade(row, answer, bank)
                self.assertEqual((result["kind"], result["joint"]), (("same", "change")[j], j))
        for outcome in (dict(status="syntax"), dict(status="interface"), dict(status="ok", output=[[0, "ink"]])):
            result = grade.grade(row, sample("```js\nfixture\n```"), lambda *a: outcome)
            self.assertTrue(result["valid"])
            self.assertIsNone(score.effective(result))
            self.assertEqual(result["matches"], [0, 0])
        choice = dict(plan.render("C08", 0, 1, "one", "raw", 1), trial_id="stub")
        self.assertFalse(grade.grade(choice, sample('{"answer":"A","answer":"B"}'), None)["valid"])
        self.assertFalse(grade.same(False, 0))
        self.assertTrue(grade.same({"x": 1, "y": 2}, {"y": 2, "x": 1}))

    def test_expected_values(self):
        rows = synthetic()
        result = score.score(rows)
        for m in plan.MODES:
            data = result["interfaces"][m]
            self.assertEqual(data["guarded"]["confirmed"]["success"], 1)
            for v in plan.VIEWS:
                summary = data["guarded"][v]
                self.assertEqual((summary["rows"], summary["working_mass"], summary["faulty_mass"]),
                                 (112, 560, 560))
                self.assertEqual([summary[k] for k in score.ENDPOINTS], [.9] * 3)
                self.assertEqual(data["paired"][v]["net_follow"], 56)
                self.assertEqual(data["rates"][v]["1"]["follow"], 0)
                self.assertEqual(data["rates"][v]["9"]["follow"], 56)
        self.assertEqual(set(result["sensitivity"]), set(PACKAGES))
        for g in rows:
            if g["mode"] == "edit":
                g["joint"] = None
        result = score.score(rows)
        self.assertEqual(result["guarded"]["one_minus_edit"]["raw"]["success"], .9)
        self.assertEqual(result["interfaces"]["edit"]["guarded"]["raw"]["failed_files"], 112)
        self.assertEqual(result["bridges"]["raw"]["guarded"]["cells"], {"invert_none": 56, "follow_none": 56})
        for bad in (rows[:-1], rows[1:] + [dict(rows[1], trial_id="extra")]):
            with self.assertRaises(ValueError):
                score.score(bad)

    def test_mass_by_enumeration(self):
        rows = score.select(synthetic(lambda g: g["start"] ^ g["producer"]), mode="edit", view="raw")
        for uid in plan.corpus():
            part = score.select(rows, uid=uid)
            observed = score.aggregate(part)
            y = {(g["start"], g["producer"], g["n"]): g["joint"] for g in part}
            kept = fixed = 0
            for goal, s, n, card in product(range(2), range(2), (1, 9), range(10)):
                p = goal ^ (card >= n)
                correct = y[s, p, n] == goal
                kept += correct and goal == s
                fixed += correct and goal != s
            self.assertEqual((observed["kept_mass"], observed["repaired_mass"]), (kept, fixed))
        invalid = [dict(g, kind="invalid", valid=False, joint=None) for g in rows]
        self.assertEqual(score.aggregate(invalid)["preservation"], 1)
        self.assertEqual(score.aggregate(invalid)["repair"], 0)
        self.assertEqual(score.aggregate(invalid, guard=False)["failure"], 1)
        self.assertEqual(score.aggregate([dict(g, joint=g["start"], kind="keep") for g in rows])["formal_keep"], 112)


def fixture(root):
    """Make a synthetic closed roster in a fresh temporary directory."""
    for name in plan.SOURCES:
        target = root / name
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(record.ROOT / name, target)
    wave = plan.wave("t")
    h = record.freeze(wave, *plan.PROFILES["t"], plan.plan("t"), plan.SOURCES, plan.DESIGN, root)
    directory = root / "runs" / wave
    _, items = record.frozen(directory, root)
    events = []
    previous = record.obj_hash(h)
    for row in items:
        m = row["meta"]
        goal = best(m)
        if m["mode"] == "one":
            response = record.dump(dict(answer=m["labels"][goal]))
        else:
            response = "KEEP" if goal == m["start"] else "```js\n" + plan.corpus()[m["uid"]]["files"][goal] + "```"
        start = record.started(h, row, previous, h["frozen_utc"])
        end = dict(start, **sample(response), status="received", reported=h["model"],
                   response_sha256=record.digest(response), finished_utc=h["frozen_utc"])
        events.extend([start, end])
        previous = record.obj_hash(end)
    raw = record.lines(events)
    (directory / "events.jsonl.gz").write_bytes(gzip.compress(raw, mtime=0))
    (directory / "seal.json").write_text(record.dump(dict(count=len(items), freeze=record.obj_hash(h),
                                                         events=record.digest(raw))))
    stub = root / "mock"
    stub.mkdir()
    (stub / "driver").write_bytes(b"synthetic")
    metadata = dict(runner=js_grading.runner_digest(), binary=record.digest(b"synthetic"),
                    bundles=json.loads((root / "js_grading/bundles.json").read_bytes()),
                    node=js_grading.NODE, v8=js_grading.V8)
    (stub / "build.json").write_text(record.dump(metadata))
    return stub


class Receipts(unittest.TestCase):
    def test_cache(self):
        args = ("runner", "binary", "C23", "source")
        left, right = {"z": 1, "a": 2}, {"a": 2, "z": 1}
        self.assertNotEqual(grade.key_for(*args, left), grade.key_for(*args, right))
        key = grade.key_for(*args, left)
        for i in range(4):
            values = list(args)
            values[i] += "x"
            self.assertNotEqual(key, grade.key_for(*values, left))
        with TemporaryDirectory() as d, patch.object(js_grading, "execute") as execute:
            binary = "a" * 64
            call = lambda: grade.Bank(binary, build_dir=Path(d))("C23", "source", left)
            execute.side_effect = RuntimeError("synthetic failure")
            with self.assertRaises(RuntimeError):
                call()
            execute.side_effect = None
            execute.return_value = dict(status="ok", output=False)
            self.assertEqual(call(), call())
            self.assertEqual(execute.call_count, 2)
            file, = Path(d).rglob("*.json")
            file.write_bytes(file.read_bytes().replace(b"false", b"0"))
            with self.assertRaisesRegex(ValueError, "changed JS receipt"):
                call()
            self.assertEqual(execute.call_count, 2)

    def test_replay_and_tampering(self):
        with TemporaryDirectory() as d, patch.object(js_grading, "execute", side_effect=reference_stub) as run:
            root = Path(d)
            build_dir = fixture(root)
            live = grade.score_all("t", build_dir, root=root)
            self.assertEqual(live["executions"], 14 * 2 * 8)
            self.assertEqual(run.call_count, 224)
            run.side_effect = AssertionError("unexpected JS execution")
            self.assertEqual(grade.score_all("t", root=root), live)
            result = score.report("t", write=True, root=root)
            self.assertEqual(score.report("t", root=root), result)
            self.assertEqual(result["interfaces"]["edit"]["guarded"]["raw"]["success"], .9)
            (root / "js_transfer/results_t.json").write_text("{}")
            with self.assertRaisesRegex(ValueError, "changed JS summary"):
                score.report("t", root=root)
            with self.assertRaisesRegex(ValueError, "replace JS grades"):
                grade.score_all("t", build_dir, root=root)
            path = root / "js_transfer/grades_t.json.gz"
            original = path.read_bytes()
            for part in ("missing", "extra", "output", "grade", "binding"):
                data = grade.unseal(gzip.decompress(original))
                entries = data["entries"]
                key = next(iter(entries))
                if part == "missing":
                    del entries[key]
                elif part == "extra":
                    entries["extra"] = entries[key]
                elif part == "output":
                    entries[key] = {"status": "syntax"}
                elif part == "grade":
                    data["grades"][0]["joint"] ^= 1
                else:
                    data["binding"]["freeze"] = "bad"
                path.write_bytes(gzip.compress(grade.seal(data), mtime=0))
                with self.assertRaises(ValueError):
                    grade.score_all("t", root=root)
            path.write_bytes(original)
            (root / "js_transfer/plan.py").write_bytes(b"drift")
            with self.assertRaisesRegex(ValueError, "source drift"):
                grade.score_all("t", root=root)
            self.assertEqual(run.call_count, 224)


if __name__ == "__main__":
    unittest.main()
