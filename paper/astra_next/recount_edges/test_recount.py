"""Frozen inputs with synthetic responses, execution banks and seals only."""
from datetime import datetime, timedelta, timezone
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from ..recount_transfer import recount as transfer
from . import __main__ as cli, modules, routing, screens
from .receipts import PINS, ROOT, decode, digest, encode, fingerprint, load_plan, sealed


def reply(value, finish="stop"):
    return dict(response=value, finish=finish)


def events(h, rows, answers, slots=None):
    link, records = fingerprint(h), []
    for i, (row, answer) in enumerate(zip(rows, answers, strict=True)):
        slot = 0 if slots is None else slots[sum(i >= j for j in (22, 50, 78))]
        start = datetime(2026, 12, 16, tzinfo=timezone.utc) + timedelta(seconds=300*slot + 2*i)
        common = {k: row[k] for k in ("trial_id", "position", "prompt_sha256", "request_sha256", "options")}
        common.update(attempt_id=row["trial_id"]+"-1", started_utc=start.isoformat(), requested=h["model"],
                      manifest=h["manifest"], ollama=h["ollama"], previous=link, resent=False)
        end = dict(common, **answer, status="received", reported=h["model"], seconds=1.0,
                   finished_utc=(start+timedelta(seconds=1)).isoformat(), input_tokens=10,
                   output_tokens=3, response_sha256=digest(answer["response"].encode()))
        records.extend((dict(common, status="started"), end))
        link = fingerprint(end)
    return records


def seal(directory, h, records):
    directory.mkdir(exist_ok=True, parents=True)
    raw = b"".join(encode(r) + b"\n" for r in records)
    (directory / "events.jsonl.gz").write_bytes(gzip.compress(raw))
    header = dict(freeze=fingerprint(h), count=h["count"], events=digest(raw))
    (directory / "seal.json").write_bytes(encode(header))


def references(study, sources, runner):
    tests = {transfer.probe_key(code, x): dict(status="ok", output=screens.answers(case, x)[side])
             for (case, side), code in sources.items() for x in screens.INPUTS[study]}
    return dict(runner=runner, results=tests)


class Recount(unittest.TestCase):
    def setUp(self):
        # A test can never silently switch to an actual sealed wave or execution archive.
        allowed = {"module_scope/source.json", "upstream/cases.json", "upstream/provenance.json"}
        allowed.update(f"runs/{w}/{name}" for w in PINS for name in ("freeze.json", "plan.jsonl.gz"))
        read_bytes = Path.read_bytes

        def guard(path):
            if path.is_relative_to(ROOT):
                self.assertIn(str(path.relative_to(ROOT)), allowed)
            return read_bytes(path)

        self.enterContext(patch.object(Path, "read_bytes", guard))
        self.temp = Path(self.enterContext(TemporaryDirectory()))
        for module in (cli, screens, routing):
            self.enterContext(patch.object(module, "ROOT", self.temp))

    def test_preflight_and_missing_seal(self):
        report, ledger = cli.run("preflight")
        self.assertEqual((report["assignments"], len(ledger)), (548, 0))
        self.assertEqual(report["waves"]["modules_g"]["edits"], 84)
        with self.assertRaisesRegex(ValueError, "withholding"):
            cli.run("modules")

    def test_resealed_but_broken_records(self):
        h, rows = load_plan("cal_q")
        h, rows = dict(h, count=2), rows[:2]
        full = events(h, rows, [reply("X"), reply("Y")])
        seal(self.temp, h, full)
        self.assertEqual(len(sealed(self.temp, h, rows)[1]), 2)
        for index, change in [(0, {"resent": True}), (1, {"response": "altered"}),
                              (2, {"previous": "0"*64}), (3, {"input_tokens": 2048}),
                              (1, {"output_tokens": True}), (1, {"reported": "wrong"}),
                              (3, {"finished_utc": h["frozen_utc"]}), (3, {"status": "uncertain"})]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                corrupt = full.copy()
                corrupt[index] = dict(full[index], **change)
                seal(self.temp, h, corrupt)
                sealed(self.temp, h, rows)
        seal(self.temp, h, full[:-1])
        with self.assertRaisesRegex(ValueError, "partial"):
            sealed(self.temp, h, rows)

    def test_parser(self):
        for text in ('{"answer":"A","answer":"B"}', '{"answer":true}', '{"answer":"A","x":1}', '"A"'):
            self.assertIsNone(decode(reply(text), "choice"))
        self.assertIsNone(decode(reply("KEEP", "length"), "fence"))
        self.assertIsNone(decode(reply('{"file":"```"}'), "json"))
        self.assertIsNone(decode(reply(json.dumps({"file": "é"*4097})), "json"))
        self.assertEqual(decode(reply("```\r\nx\r\n```"), "fence"), "x\n")
        self.assertIsNone(decode(reply("```python\nx\n```\nexplanation"), "fence"))
        self.assertIsNone(decode(reply('{"answer":"1"}'), "choice", {"01": "x.py"}))

    def test_control_type_and_unused_receipts(self):
        _, rows = load_plan("cal_g")
        sources = screens.programs("cal", rows)
        data = references("cal", sources, "runner")
        bank = screens.Checks("cal", data, "runner", sources)
        token = transfer.probe_key(sources["head", 0], screens.INPUTS["cal"][0])
        data["results"][token]["output"][0] = False  # Python equality alone would accept this as 0.
        with self.assertRaisesRegex(ValueError, "reference failed"):
            screens.Checks("cal", data, "runner", sources)
        data["results"]["unused"] = {}
        with self.assertRaisesRegex(ValueError, "unused"):
            bank.receipt()
        del data["results"][token]
        with self.assertRaisesRegex(ValueError, "missing"):
            bank.test("head", 0, sources["head", 0])

    def test_all_five_screens(self):
        runner = load_plan("screen_g")[0]["sources"]["sandbox.py"]
        for wave in (w for w in PINS if not w.startswith("modules_")):
            h, rows = load_plan(wave)
            study = wave.split("_")[0]
            programs = screens.programs(study, rows)
            path = self.temp / ("calibration_checks.json.gz" if study == "cal" else "screen_checks.json.gz")
            path.write_bytes(gzip.compress(encode(references(study, programs, runner))))
            answers = []
            for row in rows:
                m = row["meta"]
                goal = m["required"]
                transport = screens.arm(m).split("-")[-1]
                if transport == "choice":
                    value = json.dumps({"answer": "AB"[goal ^ m["swap"]]})
                elif transport == "json":
                    value = '{"file":"KEEP"}'
                else:
                    value = "```python\n" + programs[m["case"], goal] + "```"
                answers.append(reply(value))
            seal(self.temp / "runs" / wave, h, events(h, rows, answers))
        report, ledger = cli.run("screens")
        self.assertEqual(len(ledger), 336)
        self.assertEqual(report["controls"]["screen"]["reference_tests_passed"], 72)
        self.assertEqual(report["calibration"]["selected"], "fence")
        scores = report["screen"]["scores"]["g"]
        self.assertEqual(scores["choice"]["full"], 16)
        self.assertEqual((scores["letter-json"]["repair"], scores["letter-json"]["preserve"]), (0, 8))
        self.assertEqual(scores["changes"]["letter-json -> letter-fence"]["faulty"]["01"], 8)
        self.assertEqual(scores["words-fence"]["keep"], 0)
        self.assertTrue(scores["words-fence"]["passed"])
        output, records = self.temp / "report.json", self.temp / "ledger.jsonl.gz"
        cli.main(["--screens", "--output", str(output), "--ledger", str(records)])
        self.assertEqual(json.loads(output.read_bytes()), report)
        saved = [json.loads(s) for s in gzip.decompress(records.read_bytes()).splitlines()]
        self.assertEqual(saved, ledger)
        self.assertTrue(all("prompt" not in r and "response" not in r for r in saved))

    def test_target_is_distinct_from_admission(self):
        h, rows = load_plan("modules_g")
        inputs = modules.Inputs(h)
        row = rows[22]
        m = row["meta"]
        name = inputs.cases[m["uid"]]["entry"]
        response = reply(f"```python\n@decorator\ndef {name}(): pass\n```")
        record = modules.edit(inputs, row, response, (5, 5), None)
        self.assertEqual((record["destination"], record["kind"]), ("target", "rejected"))
        neighbor = next(iter(inputs.neighbors[m["uid"], m["start"]] - {name}))
        self.assertEqual(modules.destination(inputs, m, f"def {neighbor}(): pass"), "neighbor")
        self.assertEqual(modules.destination(inputs, m, "def f(): pass\ndef g(): pass"), "not_one_function")
        old = "import re\ndef foo(a=1): return a\n"
        self.assertEqual(modules.splice(old, "import  re\ndef foo(a=1): return a"), old)
        self.assertIsNone(modules.splice(old, "def foo(b=1): return b"))
        self.assertIsNone(modules.splice(old, "import json\ndef foo(a=1): return a"))

    def test_module_pipeline(self):
        orders = transfer.shuffled(["tg", "gt"] * 2, "whole-module", "order")
        for profile in "tg":
            wave = "modules_" + profile
            h, rows = load_plan(wave)
            inputs = modules.Inputs(h)
            answers = []
            for row in rows[:22]:
                m = row["meta"]
                uid, i, order = m["uid"], m["revision"], m["order"]
                mapping = inputs.maps[uid, i, order]
                pick = next(j for j, f in mapping.items() if (f == inputs.targets[uid, i]) == (order == "asc"))
                answers.append(reply(json.dumps({"answer": pick})))
            answers.extend([reply("KEEP")]*84)
            slots = [2*i + order.index(profile) for i, order in enumerate(orders)]
            seal(self.temp / "runs" / wave, h, events(h, rows, answers, slots))
        report, ledger = cli.run("modules")
        self.assertEqual(len(ledger), 212)
        self.assertEqual(report["profiles"]["g"]["location"]["totals"]["hits"], 10)
        self.assertEqual(report["profiles"]["g"]["targeting"], {"keep": 84})
        self.assertNotIn("results", report["profiles"]["g"])
        # A tiny synthetic control and tree bank exercises the independent execution join.
        db = SimpleNamespace(cases=inputs.cases, revision=inputs.revision, controls={}, references={},
                             index={}, probes={})
        for uid in modules.PROJECTS:
            db.probes[uid] = [(j, [0, 1], stage) for j, stage in enumerate(("primary", "independent"))]
            for side, code in enumerate(inputs.cases[uid]["files"]):
                wrapper = transfer.program(code, inputs.cases[uid]["entry"])
                for j in range(2):
                    db.controls[transfer.probe_key(wrapper, j)] = dict(status="ok", output=side)
                revision = inputs.revision(uid, side)
                key = f"{uid}-{revision}"
                db.index[key] = dict(path=inputs.targets[uid, revision], siblings=[])
                installed = inputs.source[uid]["installed"][side]
                self.assertEqual(modules.module_digest(inputs, uid, side, code), digest(installed.encode()))
                db.references[key] = [dict(status="ok", module=modules.module_digest(inputs, uid, side, src),
                                           tests={"a": {"result": "passed"}})
                                      for src in inputs.cases[uid]["files"]]
        runner = fingerprint({k: h["sources"][k] for k in transfer.RUNNER_KEYS})
        archive = self.temp / "module_scope/executions.json.gz"
        archive.parent.mkdir()
        archive.write_bytes(gzip.compress(encode(dict(runner=runner, trees={}, tests={}))))
        with patch.object(transfer, "Fixtures", return_value=db):
            report, ledger = cli.run("modules")
        result = report["profiles"]["g"]["results"]
        self.assertEqual(result["open"]["confirmed"]["strict"]["kept_mass"], 120)
        self.assertEqual(result["desc"]["confirmed"]["strict"]["kept_mass"], 0)
        self.assertEqual(result["desc"]["confirmed"]["guarded"]["kept_mass"], 120)
        self.assertEqual(result["asc"], result["open"])
        # Use matched synthetic excerpts to exercise evidence matching and transition accounting.
        def excerpt_plan(db, directory, profile):
            header, records = load_plan("modules_" + profile)
            parts = []
            for row in records[22:]:
                m = row["meta"]
                text = transfer.presentation(db, m)
                deck = transfer.cards(text, m) or (True, False)*10
                parts.append((dict(row, prompt=text), deck))
            return header, parts

        (self.temp / "transfer").mkdir()
        (self.temp / "transfer/executions.json.gz").write_bytes(archive.read_bytes())
        with (patch.object(transfer, "Fixtures", return_value=db),
              patch.object(transfer, "verify_plan", side_effect=excerpt_plan),
              patch.object(transfer, "responses", return_value=[reply("KEEP")]*84),
              patch.object(transfer, "check_rotation")):
            matched, _ = cli.run("modules")
        profile = matched["profiles"]["t"]
        self.assertEqual(profile["results"]["open"], profile["results"]["excerpt"])
        self.assertEqual(profile["transitions"]["confirmed_same"], 24)
        db.references["U01-0"][0]["module"] = "f"*64
        with (patch.object(transfer, "Fixtures", return_value=db),
              patch.object(routing, "excerpts", return_value=(None, None)),
              self.assertRaisesRegex(ValueError, "tree candidate mismatch")):
            cli.run("modules")

    def test_valid_neither_does_not_fall_back(self):
        row = dict(valid=True, joint=None, start=0, producer=1, kind="change", goal_tenths=(5, 5))
        self.assertEqual(routing.aggregate([row], True)["kept_mass"], 0)
        self.assertEqual(routing.aggregate([dict(row, valid=False)], True)["kept_mass"], 5)


if __name__ == "__main__":
    unittest.main()
