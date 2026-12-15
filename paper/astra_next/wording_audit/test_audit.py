"""Offline regression tests. Every dispatch, reply and non-reference execution is synthetic."""

import copy
from datetime import datetime, timedelta, timezone
import gzip
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest

from .archive import verify_log, verify_order
from .audit import reconstruct
from .contrasts import summarize
from .plans import (ROOT, WAVES, audit_plans, compact, digest, frozen, obj_digest, order_key, reference,
                    schedule, verify_blocks, verify_messages)
from .receipts import Evidence, References, delivery, input_key, splice, submission
from .reconcile import expected_profile, reconcile


def fenced(code):
    return "```python\n" + code.rstrip("\n") + "\n```"


def empty_bank(refs):
    return dict(runner=refs.runner, python="synthetic", tests={}, trees={})


def synthetic_reply(row, wave, refs):
    m = row["meta"]
    if wave.startswith("clarify_"):
        return "stop", "KEEP" if m["stage"] == "ticket" else "{}"
    uid, start, target = order_key(row)
    cell = m["arm"]
    if cell in ("000", "010"):
        return "stop", "KEEP"
    if cell == "011":
        return "stop", fenced("def wrong(): pass")
    if cell == "100":
        return "length", "KEEP"
    desired = start
    if cell == "111" and not (uid == "U07" and wave.endswith("g")):
        desired = target
    if cell == "101" and uid == "U03":
        desired = 1 - start
    return "stop", fenced(refs.cases[uid]["files"][desired])


def synthetic_log(header, rows, refs, offsets):
    previous = obj_digest(header)
    lines = []
    for row, offset in zip(rows, offsets):
        at = datetime(2026, 12, 16, 1, tzinfo=timezone.utc) + timedelta(seconds=2 * offset)
        common = dict(trial_id=row["trial_id"], attempt_id=row["trial_id"] + "-1", requested=header["model"],
                      position=row["position"], options=row["options"], previous=previous, resent=False,
                      manifest=header["manifest"], ollama=header["ollama"], prompt_sha256=row["prompt_sha256"],
                      request_sha256=row["request_sha256"], started_utc=at.isoformat())
        finish, text = synthetic_reply(row, header["wave"], refs)
        end = dict(common, status="received", response=text, response_sha256=digest(text.encode()),
                   finish=finish, reported=header["model"], seconds=1.0, input_tokens=100,
                   output_tokens=1152 if finish == "length" else 7,
                   finished_utc=(at + timedelta(seconds=1)).isoformat())
        lines.extend([compact(dict(common, status="started")), compact(end)])
        previous = obj_digest(end)
    return b"".join(line + b"\n" for line in lines)


def fixture(destination, refs, size=640, pending=False):
    # Copy only allowlisted plan/reference inputs. Never use live archives or held-out responses.
    for name in ("wording/PROTOCOL.md", "wording/rosters.sha256", "upstream/cases.json",
                 "upstream/provenance.json", "upstream/source-audit.json", "trees/tree_index.json",
                 "trees/references.json", "independent/holdout.json", "transfer/controls.json.gz"):
        (destination / name).parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / name, destination / name)
    design = frozen(ROOT, "wording_t")[0]["design"]
    order = [wave for _, wave in schedule(design) for _ in range(32)][:size]
    for wave in (*WAVES, "clarify_t", "clarify_g"):
        header, rows = frozen(ROOT, wave)
        parent = "wording/rosters" if wave in WAVES else "runs"
        archive = destination / parent / wave
        archive.mkdir(parents=True)
        for name in ("freeze.json", "plan.jsonl.gz"):
            copyfile(ROOT / parent / wave / name, archive / name)
        offsets = [i for i, w in enumerate(order) if wave == w] if wave in WAVES else range(-2000, -960)
        blob = synthetic_log(header, rows, refs, offsets)
        if len(offsets) == len(rows):
            (archive / "events.jsonl.gz").write_bytes(gzip.compress(blob))
            seal = dict(count=len(offsets), events=digest(blob), freeze=obj_digest(header))
            (archive / "seal.json").write_bytes(compact(seal))
        elif offsets:
            if pending and order[-1] == wave:
                blob = b"".join(blob.splitlines(keepends=True)[:-1])
            (destination / "wording" / (wave + ".jsonl")).write_bytes(blob)
    totals = dict(assigned=640, received=size-int(pending), missing=640-size+int(pending),
                  unresolved=int(pending), no_record=640-size, max_output_tokens=737280)
    status = "absent" if not size else "complete" if size == 640 else "partial"
    final = dict(as_of_utc="2026-12-16T14:20:00+00:00", assigned_rosters=39,
                 combined=dict(assigned=39678, max_output_tokens=4523392),
                 pins_sha256=digest((destination / "wording/rosters.sha256").read_bytes()),
                 wording=dict(status=status, totals=totals))
    (destination / "wording/final.json").write_bytes(compact(final))
    for folder, filename in (("wording", "executions.json.gz"), ("clarify", "ticket_checks.json.gz")):
        if folder == "wording" and not size:
            continue
        (destination / folder).mkdir(exist_ok=True)
        (destination / folder / filename).write_bytes(gzip.compress(compact(empty_bank(refs))))


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.checks, cls.plans, cls.tickets = audit_plans()
        cls.header = frozen(ROOT, "wording_t")[0]
        cls.refs = References(ROOT, cls.header)
        cls.row = next(r for r in cls.plans["wording_t"] if order_key(r) == ("U01", 0, 1)
                       and r["meta"]["arm"] == "111")

    def test_prompts_and_schedule(self):
        self.assertEqual(sum(x["toggles_checked"] for x in self.checks.values()), 960)
        self.assertEqual(self.checks["wording_g"]["leads"], ["U04", "U02", "U01", "U08", "U03"])
        for wave in WAVES:
            self.assertEqual(self.checks[wave]["exposure"]["messages_with_doctests"], 128)
            self.assertEqual(self.checks[wave]["exposure"]["empty_cell_positions"], {"change": 3, "working": 2})
        rows = copy.deepcopy(self.plans["wording_t"])
        rows[0], rows[1] = rows[1], rows[0]
        with self.assertRaisesRegex(ValueError, "square"):
            verify_blocks(rows, self.header["design"]["projects"], "t")
        rows[0]["prompt"] += " Extra hint."
        trees = reference(ROOT, self.header, "trees/tree_index.json")
        with self.assertRaisesRegex(ValueError, "wording$"):
            verify_messages(rows, frozen(ROOT, "clarify_t")[1], self.refs.cases, trees)

    def test_parser_and_splice(self):
        def read(text, finish="stop"):
            return submission(dict(response=text, finish=finish))
        self.assertEqual(read("  KEEP\n"), "KEEP")
        self.assertIsNone(read("KEEP", "length"))
        for text in ("keep", "Before " + fenced("a"), fenced("a") + fenced("b"), "```py\na\n```", fenced("  ")):
            self.assertIsNone(read(text))
        self.assertEqual(read("```\r\nbody\r\n```"), "body\n")
        self.assertEqual(read("```python \t\na\n```"), "a\n")
        for case in self.refs.cases.values():
            for installed in case["files"]:
                for target in case["files"]:
                    self.assertEqual(splice(installed, target), target)
        installed = self.refs.cases["U01"]["files"][0]
        for bad in ("def to_snake(x): pass", "def to_snake(camel=None): pass",
                    "def to_snake(camel, /): pass", "def to_snake(camel): pass\nx = 1",
                    "@decorated\ndef to_snake(camel): pass", "x=9\ndef to_snake(camel): pass",
                    "def to_snake(camel):\n", "def to_snake(camel): pass #" + "X" * 8200):
            self.assertIsNone(splice(installed, bad))

    def test_new_executions_and_tree_loss(self):
        uid = "U01"
        case = self.refs.cases[uid]
        source = case["files"][1].replace("    return", "    # synthetic\n    return")
        records = empty_bank(self.refs)
        for _, args, answers in self.refs.inputs[uid]:
            k = input_key(source, case["entry"], args)
            records["tests"][k] = dict(status="ok", output=answers[1])
        tree = copy.deepcopy(self.refs.trees["U01-0"][1])
        tree["module"] = digest(b"synthetic")
        records["trees"][obj_digest([uid, 0, source])] = tree
        end = dict(response=fenced(source), finish="stop")
        bank = Evidence(self.refs, records)
        grade = bank.classify(self.row, end)
        self.assertEqual((grade["primary"], grade["independent"], grade["joint"]), (1, 1, 1))
        self.assertEqual(bank.summary()["new_tree_runs"], 1)
        next(iter(tree["tests"].values()))["result"] = "failed"
        failed = Evidence(self.refs, records).classify(self.row, end)
        self.assertIsNone(failed["joint"])
        self.assertIsNone(delivery(failed)["guarded"])
        self.assertEqual(delivery(failed)["category"], "changed_neither")
        del records["tests"][k]
        with self.assertRaisesRegex(ValueError, "missing tests"):
            Evidence(self.refs, records).classify(self.row, end)
        with self.assertRaisesRegex(ValueError, "unused"):
            Evidence(self.refs, records).summary()

    def test_guarded_and_prohibited(self):
        bank = Evidence(self.refs, empty_bank(self.refs))
        row = copy.deepcopy(self.row)
        row["meta"]["confirmation"] = 0
        grade = bank.classify(row, dict(response="KEEP", finish="stop"))
        scored = delivery(grade)
        self.assertEqual((grade["joint"], scored["category"]), (0, "prohibited_keep"))
        self.assertTrue(scored["guarded_success"])
        self.assertFalse(scored["strict_success"])
        self.assertEqual(bank.summary()["new_file_input_pairs"], 0)

    def test_event_and_sequence_errors(self):
        rows = self.plans["wording_t"][:1]
        blob = synthetic_log(self.header, rows, self.refs, [0])
        logs = verify_log(self.header, rows, blob, complete=True)
        with self.assertRaises(ValueError):
            verify_log(self.header, rows, blob.replace(b'"previous":"', b'"previous":"x'), complete=True)
        with self.assertRaises(ValueError):
            verify_log(self.header, rows, blob.splitlines(keepends=True)[0], complete=False)
        with self.assertRaisesRegex(ValueError, "joint roster prefix"):
            verify_order(self.header["design"], self.plans, {"wording_t": [], "wording_g": logs})

    def test_full_sealed_reconciliation(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as temp:
            root = Path(temp)
            fixture(root, self.refs)
            data = reconstruct(root)
            seal = root / "wording/rosters/wording_t/seal.json"
            seal.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "seal"):
                reconstruct(root)
        self.assertTrue(data["complete"])
        self.assertEqual(data["executions"]["reference_pairs_used"], 1156)
        self.assertEqual(data["primary"]["wording_g"]["change"]["strict"]["paired"]["gain"], 18)
        tables = data["groups"]["wording_t"]["all"]
        closed = tables["change"]["guarded"]
        self.assertEqual(closed["pairs"]["000-111"]["gain"], 20)
        self.assertEqual(closed["factors"]["response"]["n"], 80)
        self.assertEqual(closed["interactions"]["target*response*parameters"]["difference"], 18)
        self.assertEqual(tables["working"]["cells"]["010"]["strict"]["successes"], 0)
        self.assertEqual(tables["working"]["cells"]["010"]["guarded"]["successes"], 20)
        self.assertEqual(tables["working"]["strict"]["pairs"]["000-010"]["loss"], 20)
        self.assertTrue(all(len(x) == 40 for x in data["drift"].values()))
        report = dict(status="complete", executions=data["executions"],
                      profiles={w[-1]: expected_profile(data, w) for w in WAVES})
        report["profiles"]["g"]["rows"].reverse()
        reconcile(data, report)
        report["profiles"]["t"]["results"]["release"]["repair"]["guarded"]["focus"]["gain"] += 1
        with self.assertRaisesRegex(ValueError, "focus/gain"):
            reconcile(data, report)
        report["profiles"]["t"]["results"]["release"]["repair"]["guarded"]["focus"]["gain"] -= 1
        report["profiles"]["g"]["rows"].append(report["profiles"]["g"]["rows"][0])
        with self.assertRaisesRegex(ValueError, "duplicate score"):
            reconcile(data, report)

    def test_partial_and_absent(self):
        with TemporaryDirectory(dir=Path(__file__).parent) as temp:
            root = Path(temp)
            fixture(root, self.refs, size=7, pending=True)
            data = reconstruct(root)
            self.assertFalse(data["complete"])
            self.assertFalse(data["absent"])
            self.assertEqual(data["usage"]["wording_t"]["unresolved"], 1)
            self.assertEqual(data["usage"]["wording_t"]["received"], 6)
            self.assertEqual(data["usage"]["wording_g"]["dispatches"], 0)
            self.assertEqual(data["primary"]["wording_t"]["change"]["guarded"]["paired"]["gain"], 1)
            self.assertEqual(data["primary"]["wording_t"]["change"]["guarded"]["paired"]["bounds"], [-18, 20])
            report = dict(status="partial", executions=data["executions"],
                          profiles={w[-1]: expected_profile(data, w) for w in WAVES})
            reconcile(data, report)
            self.assertIsNone(report["profiles"]["t"]["results"]["all"]["repair"]["strict"]["interactions"])
            snap = root / "wording/wording_t.jsonl"
            snap.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "ledger totals"):
                reconstruct(root)
        with TemporaryDirectory(dir=Path(__file__).parent) as temp:
            root = Path(temp)
            fixture(root, self.refs, size=0)
            self.assertTrue(reconstruct(root)["absent"])
        zero = summarize({wave: {} for wave in WAVES})
        self.assertTrue(zero["absent"])
        self.assertEqual(zero["primary"]["wording_g"]["change"]["strict"]["111"]["bounds"], [0, 20])
        partial = summarize({"wording_t": {("U01", 0, 1, "111"): {
            "category": "changed_other", "guarded_success": True, "strict_success": True, "finish": "stop"}},
            "wording_g": {}})
        effect = partial["groups"]["wording_t"]["U01"]["change"]["strict"]
        self.assertEqual(effect["pairs"]["000-111"]["bounds"], [-1, 2])
        self.assertEqual(effect["pairs"]["000-111"]["observed"], 0)
        self.assertIsNone(effect["interactions"]["target*response*parameters"]["difference"])


if __name__ == "__main__":
    unittest.main()
