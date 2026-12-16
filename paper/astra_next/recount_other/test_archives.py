"""Synthetic event chains and JS output archives. No live journal or candidate execution."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

from . import archive, decode, design, javascript as js, tally
from .__main__ import audit, rotations
from .archive import AuditError, ROOT

FENCE = chr(96) * 3


def pack(value, ascii_only=False):
    return json.dumps(value, sort_keys=True, ensure_ascii=ascii_only, separators=(",", ":")).encode()


def digest(data):
    return sha256(data).hexdigest()


def closed_archive(root, roster, answers):
    """Write only below the test's private temporary directory."""
    h = roster.header
    previous = freeze = digest(pack(h))
    events = []
    clock = datetime(2026, 12, 15, 19, tzinfo=timezone.utc)
    for row, answer in zip(roster.rows, answers, strict=True):
        begin = {k: row[k] for k in ("position", "trial_id", "prompt_sha256", "request_sha256", "options")}
        begin.update(status="started", requested=h["model"], manifest=h["manifest"], ollama=h["ollama"],
                     started_utc=clock.isoformat(), previous=previous, resent=False,
                     attempt_id=row["trial_id"] + "-1")
        clock += timedelta(seconds=1)
        end = dict(begin, status="received", finish="stop", reported=h["model"], response=answer,
                   response_sha256=digest(answer.encode()), input_tokens=112, output_tokens=15,
                   seconds=1.0, finished_utc=clock.isoformat())
        previous = digest(pack(end))
        events.extend([begin, end])
    folder = root / "runs" / roster.wave
    folder.mkdir(parents=True)

    def save():
        data = b"".join(pack(record) + b"\n" for record in events)
        (folder / "events.jsonl.gz").write_bytes(gzip.compress(data, compresslevel=1))
        seal = pack(dict(freeze=freeze, events=digest(data), count=h["count"])) + b"\n"
        (folder / "seal.json").write_bytes(seal)
        return digest(seal)

    return events, save


def envelope(data):
    return pack(dict(data=data, sha256=digest(pack(data, True))), True) + b"\n"


class ChainTests(TestCase):
    def test_preflight_never_opens_response_archives(self):
        # Exercise the real preflight against the pinned sources, while making
        # any attempted response read fail before touching a journal.
        real_open, compressed = Path.open, gzip.open

        def plans_only(path, *args, **kwargs):
            if path.name.startswith(("events", "grades_", "seal.")):
                self.fail(f"preflight attempted to open {path.name}")
            return real_open(path, *args, **kwargs)

        def plan_gzip(path, *args, **kwargs):
            self.assertEqual(Path(path).name, "plan.jsonl.gz")
            return compressed(path, *args, **kwargs)

        with mock.patch.object(Path, "open", new=plans_only), mock.patch.object(gzip, "open", new=plan_gzip):
            report = audit(ROOT, ["js_transfer_g"])
        self.assertEqual(report["planned_assignments"], 560)
        self.assertNotIn("outcomes", report["waves"]["js_transfer_g"])

    def test_unsealed_rejected_before_open(self):
        with TemporaryDirectory() as tmp, mock.patch.object(archive, "events") as opener:
            with self.assertRaisesRegex(AuditError, "unsealed"):
                audit(Path(tmp), ["cycle_t"], sealed=True)
            opener.assert_not_called()

    def test_event_chain_rechecks_even_after_changing_outer_digest(self):
        row = {"position": 1, "trial_id": "x", "options": {"num_predict": 32, "num_ctx": 2048},
               "prompt_sha256": "0", "request_sha256": "1"}
        head = dict(wave="crossed_t", frozen_utc="2026-12-15T10:00:00+00:00", count=1,
                    model="test", manifest="x", ollama="0.35.0")
        roster = archive.Plan(head, [row])
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            records, save = closed_archive(root, roster, ['{"answer":"A"}'])
            save()
            ends, evidence = archive.events(root, roster)
            self.assertEqual((len(ends), evidence["length_stops"]), (1, 0))
            for i, key, changed in ((1, "response", "B"), (0, "previous", "z"), (0, "resent", True),
                                    (1, "output_tokens", 33), (1, "input_tokens", False),
                                    (1, "finished_utc", "2026-12-15T11:59:59+00:00"),
                                    (1, "reported", "different"), (1, "status", "started")):
                old = records[i][key]
                records[i][key] = changed
                save()
                with self.subTest(key=key), self.assertRaises(AuditError):
                    archive.events(root, roster)
                records[i][key] = old
            records.pop()
            save()
            with self.assertRaisesRegex(AuditError, "missing receipt"):
                archive.events(root, roster)

    def test_activation_order(self):
        bad = []
        order = "gt tg tg tg tg gt tg gt tg gt gt tg gt gt".split()
        times = [(i * 2 + j, i * 2 + j + 1, "js_transfer_" + p, i)
                 for i, pair in enumerate(order) for j, p in enumerate(pair)]
        self.assertEqual(rotations("js_transfer", times, bad), order)
        self.assertFalse(bad)
        rotations("js_transfer", times[:-1], bad)
        self.assertTrue(bad)


class JavascriptTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = decode.fixtures(ROOT)
        cls.plan = archive.plan(ROOT, "js_transfer_t")
        cls.grid = design.transfer(cls.plan, cls.cases)

    def test_label_and_physical_order_are_different_factors(self):
        r = self.grid.report
        self.assertEqual(r["packages_with_same_physical_order"], 7)
        self.assertEqual(r["tasks_with_file_0_contract_first"], 6)
        self.assertEqual(sum(bits[1] for bits in r["factors_by_task"].values()), 7)
        for task in design.JS_ORDER:
            flags = [x for x in self.grid.problems if x.task == task and x.mode == "one"
                     and x.confirmation is not None]
            self.assertEqual(sum(x.start == x.target for x in flags), 2)
            self.assertEqual(sum(x.producer == x.target for x in flags), 2)
            self.assertTrue(all(x.target == x.confirmation for x in flags))

    def test_exposed_probability_and_confirmation_follow_physical_mapping(self):
        # Swapped labels and opposed client instructions must not be graded
        # using the displayed producer as the requested side.
        i = next(i for i, x in enumerate(self.grid.problems)
                 if x.view == "posterior" and x.n == 1 and x.labels == "BA" and x.producer == 0)
        x = self.grid.problems[i]
        self.assertEqual((x.target, x.labels[x.target]), (1, "A"))
        text = self.plan.rows[i]["prompt"]
        self.assertIn("A=9/10 B=1/10", text)
        with self.assertRaisesRegex(AuditError, "exposed posterior"):
            decode.javascript(text.replace("A=9/10 B=1/10", "A=1/10 B=9/10"), self.cases)
        j = next(j for j, y in enumerate(self.grid.problems) if y.view == "confirmed"
                 and y.labels == "BA" and y.producer == 0 and y.confirmation == 1)
        original = self.plan.rows[j]
        changed = decode.javascript(original["prompt"].replace("Client confirmation: A", "Client confirmation: B"),
                                    self.cases)
        self.assertEqual(changed.target, 0)
        with self.assertRaisesRegex(AuditError, "metadata mismatch"):
            design.metadata(archive.Plan(self.plan.header, [original]), [changed])

    def test_invalid_delivery_and_length(self):
        def parse(answer, finish="stop"):
            return js.delivery({"finish": finish, "response": answer})
        for kind in ("", "js", "javascript"):
            self.assertEqual(parse(f" {FENCE}{kind} \r\nfirst\r\nsecond\r\n{FENCE}\n"), "first\r\nsecond\n")
        self.assertEqual(parse(" KEEP\n"), "KEEP")
        self.assertIsNone(parse("KEEP", "length"))
        for bad in ("keep", f"{FENCE}JS\ntext\n{FENCE}", f"{FENCE}js\n \n{FENCE}",
                    f"words\n{FENCE}\nmodule\n{FENCE}", f"{FENCE}\n{FENCE}\n{FENCE}"):
            self.assertIsNone(parse(bad))

    def test_ordered_execution_keys_and_json_identity(self):
        key = js.execution_key("a" * 64, "b" * 64, "C08", "output\n", {"z": False, "a": "é"})
        self.assertEqual(key, "313b00cdae915f0f904c6ad2b7c01552669f950c5ff0c293a1d8abb33e474277")
        self.assertNotEqual(key, js.execution_key("a" * 64, "b" * 64, "C08", "output\n", {"a": "é", "z": False}))
        self.assertEqual(js.portable({"z": 1, "a": False}), js.portable({"a": False, "z": 1}))
        for a, b in ((False, 0), (True, 1), ("value\n", "value"), ([1, 2], [2, 1])):
            self.assertNotEqual(js.portable(a), js.portable(b))

    def test_neither_does_not_revert(self):
        i = next(i for i, x in enumerate(self.grid.problems)
                 if x.task == "C08" and x.mode == "edit" and x.start == 0)
        x = self.grid.problems[i]
        bank = mock.Mock()
        answers = [{"status": "ok", "output": e["outputs"][0]} for e in self.cases[x.task]["examples"]]
        answers[0] = {"status": "ok", "output": [[0, "ink"]]}  # boolean false differs from numeric zero
        bank.lookup.side_effect = answers
        end = dict(finish="stop", response=f"{FENCE}js\nsynthetic\n{FENCE}", input_tokens=15,
                   output_tokens=4, seconds=1.0)
        row, detail = js.classify(x, self.plan.rows[i], end, self.cases, bank)
        self.assertEqual((detail["matches"][0], row.value, row.kind), (7, None, "change"))
        self.assertIsNone(js.guarded([row])[0].value)
        bad, _ = js.classify(x, self.plan.rows[i], dict(end, finish="length"), self.cases, bank)
        self.assertEqual(js.guarded([bad])[0].value, x.start)
        self.assertEqual(bank.lookup.call_count, 8)
        bank.lookup.side_effect = [{"status": "syntax"}] * 8
        failed, _ = js.classify(x, self.plan.rows[i], end, self.cases, bank)
        self.assertEqual(js.delivery_counts(js.guarded([failed]))["failed_files"], 1)
        with self.assertRaises(AuditError):
            js.status_of({"status": "infrastructure"})
        with self.assertRaises(AuditError):
            js.status_of({"status": "process", "exit": 0})

    def test_contrasts_and_missing_mode_masses(self):
        rows = []
        for x in self.grid.problems:
            if x.mode == "one":
                rows.append(tally.Outcome(x, x.target, 80, "choice"))
            elif x.view == "raw":
                rows.append(tally.Outcome(x, None, 90, "invalid"))
            elif x.view == "posterior":
                rows.append(tally.Outcome(x, x.target, 90, "change"))
            else:
                rows.append(tally.Outcome(x, None, 90, "change", ("timeout",) * 8))
        out = js.summarize(rows, self.cases)
        self.assertEqual(out["strict"]["cells"]["edit"]["raw"]["neither_tenths"], 1120)
        guarded = out["guarded"]
        self.assertEqual(guarded["cells"]["edit"]["raw"]["expected_correct_tenths"], 560)
        self.assertEqual(guarded["cells"]["edit"]["confirmed"]["expected_correct_tenths"], 0)
        gap = guarded["contrasts"]["posterior_minus_raw"]["edit"]
        self.assertEqual((gap["expected_correct_tenths"], gap["preservation_earned"], gap["repair_earned"]),
                         (448, -56, 504))
        for c in guarded["by_package"].values():
            self.assertEqual(c["one_minus_edit"]["raw"]["expected_correct_tenths"], 64)
        for c in guarded["omit_package"].values():
            self.assertEqual(c["one_minus_edit"]["raw"]["expected_correct_tenths"], 384)

    def test_complete_synthetic_replay(self):
        """Use fixture values as synthetic records, never invoke a JS runtime."""
        h = self.plan.header
        answers, grades, entries = [], [], {}
        runner, binary = "a" * 64, "b" * 64
        for row in self.plan.rows:
            m = row["meta"]
            target = (m["confirmation"] if m["confirmation"] is not None
                      else m["producer"] ^ int(m["n"] == 1))
            grade = dict(m, trial_id=row["trial_id"], joint=target, valid=True,
                         finish="stop", seconds=1.0, input_tokens=112, output_tokens=15)
            if m["mode"] == "one":
                answers.append(json.dumps({"answer": m["labels"][target]}))
                grade.update(kind="choice")
            else:
                case = self.cases[m["uid"]]
                source = case["files"][target]
                answers.append(FENCE + "js\n" + source + FENCE)
                scores = [0, 0]
                for e in case["examples"]:
                    ordered = json.dumps(e["input"], ensure_ascii=True, separators=(",", ":"))
                    key = digest(pack([runner, binary, m["uid"], digest(source.encode()), ordered]))
                    value = e["outputs"][target]
                    entries[key] = dict(status="ok", output=value)
                    for i, expected in enumerate(e["outputs"]):
                        scores[i] += pack(expected) == pack(value)
                grade.update(kind="same" if target == m["start"] else "change", matches=scores,
                             source_sha256=digest(source.encode()), status=["ok"] * 8)
            grades.append(grade)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, save = closed_archive(root, self.plan, answers)
            binding = dict(freeze=digest(pack(h)), runner=runner, seal=save())
            (root / "js_grading").mkdir()
            (root / "js_grading/receipt.json").write_bytes(pack({"runner": runner}))
            (root / "js_transfer").mkdir()
            data = dict(binding=binding, entries=entries, binary=binary, grades=grades)
            (root / "js_transfer/grades_t.json.gz").write_bytes(gzip.compress(envelope(data), compresslevel=1))
            with mock.patch.object(archive, "plan", return_value=self.plan), \
                    mock.patch.object(decode, "fixtures", return_value=self.cases):
                report = audit(root, ["js_transfer_t"], sealed=True)
            result = report["waves"]["js_transfer_t"]
            self.assertEqual(result["evaluator"]["file_input_uses"], 280 * 8)
            self.assertEqual(result["evaluator"]["distinct_executions"], 28 * 8)
            self.assertEqual(result["outcomes"]["strict"]["cells"]["edit"]["confirmed"]["expected_correct_tenths"],
                             560)
            self.assertEqual(result["outcomes"]["strict"]["cells"]["edit"]["raw"]["expected_correct_tenths"],
                             1008)
            self.assertFalse(report["protocol_deviations"])
        wrong = deepcopy(grades)
        wrong[0]["joint"] ^= 1
        bank = js.Receipts(envelope(data), binding)
        with self.assertRaisesRegex(AuditError, "unused"):
            bank.close(grades)
        bank.used.update(entries)
        with self.assertRaisesRegex(AuditError, "grades disagree"):
            bank.close(wrong)
        with self.assertRaisesRegex(AuditError, "missing archived"):
            bank.lookup("C09", "new source", 0)
        with self.assertRaisesRegex(AuditError, "binding"):
            js.Receipts(envelope(data), dict(binding, seal="changed"))
