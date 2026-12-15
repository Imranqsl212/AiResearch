"""Full offline preflight with artificial responses, clock, manifests and executions."""

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import gzip
import importlib.util
from itertools import product
from pathlib import Path
import tempfile
import unittest


spec = importlib.util.spec_from_file_location("recount", Path(__file__).with_name("recount.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

SOURCES = dict(r.DATA, **{s: r.digest(s.encode()) for s in r.RUNNER_KEYS})
NOVEL = "import re\n\n\ndef to_snake(camel):\n    return camel\n"


def packed(rows):
    return b"".join(r.encode(row) + b"\n" for row in rows)


def fence(source):
    return "```python\n" + source.rstrip() + "\n```"


def synthetic_answer(db, m, profile):
    s, p, n, v = (m[k] for k in ("start", "producer", "n", "view"))
    files = db.cases[m["uid"]]["files"]
    if m["mode"] != "edit":
        side = s if m["mode"] == "one" else (p if profile == "t" else 1-p)
        if v == "confirmed":
            side = m["confirmation"]
        return r.encode({"answer": m["labels"][side]}).decode(), "stop"
    if v == "masked":
        return "KEEP", "stop"
    if v == "count":
        return {1: ("prose", "stop"), 4: (fence("def wrong(): pass"), "stop"),
                5: ("KEEP", "length"), 6: (fence(files[s]), "stop"),
                9: (fence(files[1-s]), "stop")}[n]
    if v == "posterior":
        return fence(NOVEL if m["uid"] == "U01" else files[s]), "stop"
    goal = m["confirmation"] if v == "confirmed" else (s if n == 5 else p if n > 5 else 1-p)
    return ("KEEP" if goal == s else fence(files[goal])), "stop"


def write_wave(db, root, profile):
    path = root / ("transfer_" + profile)
    path.mkdir()
    time = datetime(2026, 1, 1, tzinfo=timezone.utc)
    h = dict(model="synthetic-" + profile, manifest=r.digest(profile.encode()), seed=20261215,
             wave=path.name, count=2160, maximum_output_tokens=875520, ollama="fixture",
             sources=SOURCES, frozen_utc=time.isoformat(), design="transfer/README.md")
    plan = [r.assignment(db, h, i, m) for i, m in enumerate(r.roster(profile), 1)]
    raw = packed(plan)
    h["plan_sha256"] = r.digest(raw)
    (path / "plan.jsonl.gz").write_bytes(gzip.compress(raw, compresslevel=1, mtime=0))
    (path / "freeze.json").write_bytes(r.encode(h))
    events = []
    for j, row in enumerate(plan):
        i, k = divmod(j, 216)
        offset = i * 432 + r.ROTATION[i].index(profile) * 216 + k
        at = time + timedelta(seconds=offset)
        a = dict(position=j+1, started_utc=at.isoformat(), trial_id=row["trial_id"],
                 requested=h["model"], ollama=h["ollama"], manifest=h["manifest"],
                 previous=r.fingerprint(events[-1] if events else h), resent=False,
                 options=row["options"], attempt_id=row["trial_id"] + "-1", status="started",
                 prompt_sha256=row["prompt_sha256"], request_sha256=row["request_sha256"])
        text, finish = synthetic_answer(db, row["meta"], profile)
        b = dict(a, response=text, finish=finish, reported=h["model"], status="received",
                 response_sha256=r.digest(text.encode()), input_tokens=1000, output_tokens=3,
                 seconds=0.5, finished_utc=(at + timedelta(seconds=0.5)).isoformat())
        events.extend((a, b))
    write_events(path, h, events)


def write_events(path, h, events):
    raw = packed(events)
    seal = dict(count=2160, freeze=r.fingerprint(h), events=r.digest(raw))
    (path / "events.jsonl.gz").write_bytes(gzip.compress(raw, compresslevel=1, mtime=0))
    (path / "seal.json").write_bytes(r.encode(seal))


def synthetic_executions(db, uid="U01", source=NOVEL, goal=1):
    # These are artificial observations, deliberately independent of the text's semantics.
    wrapper = r.program(source, db.cases[uid]["entry"])
    tests = {r.probe_key(wrapper, x): dict(output=outputs[goal], status="ok")
             for x, outputs, _ in db.probes[uid]}
    trees = {}
    for revision in range(len(db.origin[uid]["sources"])):
        key = r.fingerprint([uid, revision, source])
        tree = deepcopy(db.references[f"{uid}-{revision}"][goal])
        tree["module"] = r.digest(key.encode())
        if uid == "U01" and revision == 0:
            # Fail a test the target reference passed even though it did not call the entry.
            next(t for t in tree["tests"].values() if not t["called"])["result"] = "failed"
        trees[key] = tree
    return dict(runner=r.fingerprint({k: SOURCES[k] for k in r.RUNNER_KEYS}),
                python="fixture", tests=tests, trees=trees)


class Preflight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.db = r.Fixtures()
        for k in "tg":
            write_wave(cls.db, cls.root, k)
        cls.execution_data = synthetic_executions(cls.db)
        path = cls.root / "executions.json.gz"
        path.write_bytes(gzip.compress(r.encode(cls.execution_data), mtime=0))
        cls.report, cls.ledger = r.run(cls.root, path)
        cls.path = cls.root / "transfer_t"
        cls.h, cls.rows = r.verify_plan(cls.db, cls.path, "t")

    def test_complete_sealed_recount(self):
        self.assertEqual(4320, len(self.ledger))
        self.assertEqual(r.read(r.encode(self.report)), self.report)
        self.assertTrue(all("response" not in row and "prompt" not in row for row in self.ledger))
        self.assertEqual(self.report["executions"],
                         dict(new_file_input_pairs=37, new_tree_runs=2,
                              reference_pairs_used=1156, distinct_insertions=26))
        for k in "tg":
            out = self.report["profiles"][k]
            self.assertEqual(out["assignments"], 2160)
            self.assertEqual(out["edit_raw_minus_masked_per_1000"]["guarded"],
                             dict(preserved=-200, repaired=600))
            for project, modes in [*out["projects"].items(), ("overall", out["overall"])]:
                factor = 10 if project == "overall" else 1
                edit = modes["edit"]
                for view, expected in {"raw": (20, 80, 60), "masked": (4, 20, 0),
                                       "confirmed": (8, 40, 40), "count": (20, 80, 20)}.items():
                    c = edit[view]
                    self.assertEqual((c["calls"], c["guarded_joint_preserved"], c["guarded_joint_repaired"]),
                                     tuple(x * factor for x in expected))
                self.assertEqual(edit["count"]["strict_joint_preserved"], 20 * factor)
                self.assertEqual(edit["count"]["kind_invalid"], 8 * factor)
                self.assertEqual(edit["count"]["kind_rejected"], 4 * factor)
                self.assertEqual(edit["count"]["kind_same"], 4 * factor)
                self.assertEqual(edit["count"]["kind_change"], 4 * factor)
                self.assertEqual(modes["one"]["raw"]["strict_joint_preserved"], 100 * factor)
                self.assertEqual(modes["pair"]["confirmed"]["strict_joint_repaired"], 40 * factor)
                for n in r.RATES:
                    cell = modes["pair"]["raw/" + str(n)]
                    value = n if k == "t" else 10-n
                    self.assertEqual(cell["strict_joint_preserved"], 2 * value * factor)
                    self.assertEqual(cell["strict_joint_repaired"], 2 * value * factor)
            # A valid edit that fails a test never earns guarded fallback.
            c = out["projects"]["U01"]["edit"]["posterior"]
            self.assertEqual((c["strict_joint_preserved"], c["guarded_joint_preserved"],
                              c["guarded_complete_repaired"], c["guarded_joint_repaired"]),
                             (50, 50, 50, 0))

    def test_design_and_masked_identity(self):
        patterns = [v[0] for v in r.LAYOUT.values()]
        self.assertEqual({x.translate(str.maketrans("01", "10")) for x in patterns}, set(patterns))
        for k in "tg":
            masked = [x for x in self.ledger if x["profile"] == k and x["view"] == "masked"]
            self.assertEqual(len(masked), 120)
            self.assertEqual(120, len({(x["uid"], x["mode"], x["start"], x["producer"]) for x in masked}))
            self.assertEqual({x["goal_tenths"] for x in masked}, {(5, 5)})
        for row, deck in self.rows:
            m = row["meta"]
            if m["view"] == "masked":
                self.assertEqual([sum(deck[i:i+10]) for i in range(0, 50, 10)], list(r.RATES))
            if m["view"] == "confirmed":
                masses = r.worlds(deck, m["producer"], m["confirmation"])
                self.assertEqual(masses[m["confirmation"]], 10)

    def test_seeded_layout_and_controlled_contrasts(self):
        keys = sorted(self.db.cases)
        self.assertEqual(r.shuffled(keys, "projects"), r.PROJECTS)
        self.assertEqual(r.shuffled(["tg"]*5 + ["gt"]*5, "rotate"), r.ROTATION)
        half = r.shuffled(product("01", repeat=3), "pairs")[:5]
        for j, key in enumerate(r.shuffled(keys, "patterns")):
            bits, iris, opal = r.LAYOUT[key]
            expected = "0" + "".join(half[j % 5])
            if j >= 5:
                expected = expected.translate(str.maketrans("01", "10"))
            self.assertEqual(bits, expected)
            for name, deck in (("Iris", iris), ("Opal", opal)):
                self.assertEqual(deck[0], r.shuffled("AB", key, name, "first")[0])
                self.assertEqual(deck[1:], "0" + "".join(r.shuffled("12345678", key, name, "columns")) + "9")
        grouped = {}
        for row, _ in self.rows:
            m = row["meta"]
            if m["view"] == "raw":
                lines = row["prompt"].rsplit("\n", 9)
                runner = lines[0].split("\n")[-1].split()[1]
                active = next(line.split()[2:] for line in lines[1:5] if line.startswith(runner + " executed:"))
                key = m["uid"], m["start"], m["producer"], m["mode"]
                grouped.setdefault(key, {})[m["n"]] = active
        self.assertEqual(len(grouped), 120)
        for rates in grouped.values():
            for lo, hi in ((1, 9), (4, 6)):
                a, b = rates[lo], rates[hi]
                self.assertEqual((a[0], a[-1], sorted(a)), (b[0], b[-1], sorted(b)))
                self.assertEqual(sum(x != y for x, y in zip(a, b)), hi-lo)

    def test_rotation_and_profile_integrity(self):
        received = {}
        for profile in "tg":
            path = self.root / ("transfer_" + profile)
            received[profile] = [r.read(x) for x in
                                 gzip.decompress((path / "events.jsonl.gz").read_bytes()).splitlines()[1::2]]
        received["t"][0]["started_utc"] = received["g"][0]["started_utc"]
        with self.assertRaisesRegex(ValueError, "project order"):
            r.check_rotation(received)
        report, ledger = r.run(self.root, self.root / "nothing", plans_only=True)
        self.assertEqual(ledger, [])
        for k in "tg":
            self.assertEqual(report["profiles"][k]["assignments"], 2160)

    def test_rehashed_prompt_tampering(self):
        path = self.root / "bad_plan"
        path.mkdir()
        rows = [row for row, _ in self.rows]
        row = dict(rows[0], prompt=rows[0]["prompt"].replace("out of 10", "out of 11"))
        row["prompt_sha256"] = r.digest(row["prompt"].encode())
        raw = packed([row, *rows[1:]])
        (path / "freeze.json").write_bytes(r.encode(dict(self.h, plan_sha256=r.digest(raw))))
        (path / "plan.jsonl.gz").write_bytes(gzip.compress(raw, compresslevel=1, mtime=0))
        with self.assertRaisesRegex(ValueError, "assignment"):
            r.verify_plan(self.db, path, "t")

    def test_resealed_event_corruption(self):
        path = self.root / "bad_events"
        path.mkdir()
        raw = gzip.decompress((self.path / "events.jsonl.gz").read_bytes())
        events = [r.read(x) for x in raw.splitlines()]
        for message, change in (("event chain", [dict(events[0], resent=True), *events[1:]]),
                                ("response digest", [events[0], dict(events[1], response="other"), *events[2:]]),
                                ("incomplete events", events[:-2])):
            with self.subTest(message):
                write_events(path, self.h, change)
                with self.assertRaisesRegex(ValueError, message):
                    r.responses(path, self.h, self.rows)
        (path / "seal.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "event seal"):
            r.responses(path, self.h, self.rows)

    def test_receipt_coverage(self):
        for name in ("trees", "tests"):
            data = deepcopy(self.execution_data)
            data[name].clear()
            with self.assertRaisesRegex(ValueError, "missing"):
                r.Executions(self.db, data, SOURCES).assess("U01", 1, NOVEL)
        with self.assertRaisesRegex(ValueError, "unused"):
            r.Executions(self.db, self.execution_data, SOURCES).totals()
        with self.assertRaisesRegex(ValueError, "runner"):
            r.Executions(self.db, dict(self.execution_data, runner="bogus"), SOURCES)
        corrupt = deepcopy(self.execution_data)
        next(iter(corrupt["trees"].values()))["tests"].popitem()
        with self.assertRaisesRegex(ValueError, "test roster"):
            r.Executions(self.db, corrupt, SOURCES).assess("U01", 0, NOVEL)

    def test_strict_json_types_explicit_options_and_holdout(self):
        src = self.db.cases["U05"]["files"][0] + "    pass\n"
        for phase, delta in (("primary", {"primary": None, "independent": 0}),
                             ("independent", {"primary": 0, "independent": None})):
            data = synthetic_executions(self.db, "U05", src, 0)
            x = next(x for x, labels, group in self.db.probes["U05"]
                     if group == phase and x[1] and labels[0] is False)
            token = r.probe_key(r.program(src, "parseBoolValue"), x)
            data["tests"][token]["output"] = 0
            result = r.Executions(self.db, data, SOURCES).assess("U05", 0, src)
            self.assertEqual({k: result[k] for k in delta}, delta)
            self.assertIsNone(result["joint"])
            self.assertIsNone(result["complete"])

    def test_tree_exclusion_and_nonidentifying_suite(self):
        data = deepcopy(self.execution_data)
        next(iter(data["tests"].values())).update(status="interface")
        data["trees"].clear()
        runs = r.Executions(self.db, data, SOURCES)
        self.assertIsNone(runs.assess("U01", 0, NOVEL)["joint"])
        self.assertEqual(runs.totals()["new_tree_runs"], 0)
        original = self.db.cases["U01"]["files"][0]
        result = runs.assess("U01", 0, original)
        self.assertEqual(result["tree_goals"], [0, 1])
        self.assertIsNone(result["upstream"])
        self.assertEqual(result["joint"], 0)

    def test_delivery_and_splice(self):
        runs = r.Executions(self.db, self.execution_data, SOURCES)
        m = dict(uid="U01", start=0, mode="edit", labels="BA")
        for text, expected in (("KEEP", "keep"), ("KEEP!", "invalid"),
                               (fence(NOVEL) + " explanation", "invalid"),
                               (fence("def to_snake(x): pass"), "rejected"),
                               (fence("def to_snake(camel, a=1): pass"), "rejected"),
                               (fence("@other\ndef to_snake(camel): pass"), "rejected"),
                               (fence("import typing\ndef to_snake(camel): pass"), "rejected"),
                               (fence("def to_snake(camel):"), "rejected"),
                               (fence(NOVEL.split("\n\n\n")[1]), "change")):
            action = r.decision(m, dict(response=text, finish="stop"), runs)
            self.assertEqual(action["kind"], expected)
        for text in ('{"answer":"A","answer":"B"}', '{"answer":"A","extra":0}', "A"):
            action = r.decision(dict(m, mode="pair"), dict(response=text, finish="stop"), runs)
            self.assertFalse(action["valid"])
            counts = r.contribution(dict(action, start=0, producer=0, finish="stop", goal_tenths=(9, 1)))
            self.assertEqual((counts["strict_joint_preserved"], counts["guarded_joint_preserved"],
                              counts["guarded_joint_repaired"]), (0, 9, 0))
        for case in self.db.cases.values():
            for source in case["files"]:
                for replacement in case["files"]:
                    self.assertEqual(r.insert(source, replacement), replacement)

    def test_optional_fence_marker_and_nonblank_body(self):
        runs = r.Executions(self.db, self.execution_data, SOURCES)
        meta = dict(uid="U01", start=0, mode="edit", labels="AB")
        body = NOVEL.split("\n\n\n")[1].rstrip("\n")
        for marker in ("", "python", "python \t", " "):
            for newline in ("\n", "\r\n"):
                text = "\n ```" + marker + newline + body + newline + "```  "
                with self.subTest(marker=marker, newline=newline):
                    action = r.decision(meta, dict(response=text, finish="stop"), runs)
                    self.assertEqual(action["kind"], "change")
                    self.assertEqual(action["file"], r.digest(NOVEL.encode()))
        for block in ("\n", " \t\n", "\n\n", "x\n```\n", "  \r\n"):
            text = "```python\n" + block + "```"
            self.assertEqual(r.decision(meta, dict(response=text, finish="stop"), runs)["kind"], "invalid")
        for marker in ("Python", "py", " python", "python extra"):
            text = "```" + marker + "\n" + NOVEL + "```"
            self.assertEqual(r.decision(meta, dict(response=text, finish="stop"), runs)["kind"], "invalid")
        clipped = dict(response=fence(NOVEL), finish="length")
        self.assertEqual(r.decision(meta, clipped, runs)["kind"], "invalid")

    def test_optional_context_has_identical_syntax(self):
        old = self.db.cases["U01"]["files"][0]
        body = NOVEL.split("\n\n\n")[1]
        for prefix in ("", "# omitted\n", "import   re  # equivalent\n", "\nimport re\r\n\r\n"):
            self.assertEqual(r.insert(old, prefix + body), NOVEL)
        for prefix in ("import re as other\n", "import re\nx = 1\n", "import re, typing\n"):
            self.assertIsNone(r.insert(old, prefix + body))
        self.assertIsNone(r.insert(old, body + "x = 1\n"))
        self.assertIsNone(r.insert(old, body.replace("camel):", "camel, /):")))

    def test_limit_counts_utf8_bytes_and_restored_newline(self):
        runs = r.Executions(self.db, self.execution_data, SOURCES)
        meta = dict(uid="U01", start=0, mode="edit", labels="AB")
        body = NOVEL.split("\n\n\n")[1]
        room = 8192 - len(body.encode()) - 2
        exact = "#" + "é" * (room // 2) + "x" * (room % 2) + "\n" + body
        self.assertEqual(len(exact.encode()), 8192)
        for candidate, kind in ((exact, "change"), ("#" + exact, "rejected")):
            end = dict(response=fence(candidate), finish="stop")
            self.assertEqual(r.decision(meta, end, runs)["kind"], kind)


if __name__ == "__main__":
    unittest.main()
