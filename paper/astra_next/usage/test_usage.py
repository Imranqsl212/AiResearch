"""Synthetic archives only. Never opens a study wave."""
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timedelta, timezone
import gzip
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from . import __main__ as cli
from .protocols import PROFILES, Study
from .reader import load
from .report import report, summary


def raw(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()


def checksum(data):
    return sha256(data).hexdigest()


def stamp(offset):
    base = datetime(2026, 12, 15, 17, 59, 58, tzinfo=timezone.utc)
    return (base + timedelta(seconds=offset)).isoformat(timespec="microseconds")


def lines(rows):
    return b"".join(raw(row) + b"\n" for row in rows)


def fixture(root, wave, slots, *, plan_change=None, event_change=None, header_change=None, sealed=True):
    """Rebuild outer hashes after a mutation to exercise inner checks independently."""
    dest = root / "runs" / wave
    dest.mkdir(parents=True, exist_ok=True)
    tag, manifest = PROFILES["g"]
    opts = dict(num_ctx=2048, num_predict=32, seed=20261215, temperature=0)
    prompt = "Synthetic user input π"
    wire = dict(model=tag, messages=[dict(role="user", content=prompt)], stream=False, keep_alive="3m",
                options=opts)
    rows = []
    for position in range(1, len(slots) + 1):
        meta = dict(arm="test", item=position)
        rows.append(dict(position=position, meta=meta, prompt=prompt, options=opts, schema=None,
                         trial_id=checksum(raw([wave, meta]))[:24], prompt_sha256=checksum(prompt.encode()),
                         request_sha256=checksum(raw(wire))))
    if plan_change:
        plan_change(rows)
    plan = lines(rows)
    h = dict(wave=wave, model=tag, manifest=manifest, seed=20261215, ollama="0.35.0",
             design="new-study", count=len(rows), frozen_utc=stamp(-1), maximum_output_tokens=32 * len(rows),
             plan_sha256=checksum(plan), sources={k: checksum(b"fixture") for k in ("record.py", "collect.py")})
    if header_change:
        header_change(h)
    (dest / "freeze.json").write_bytes(raw(h))
    (dest / "plan.jsonl.gz").write_bytes(gzip.compress(plan, mtime=0))
    if not sealed:
        return dest
    events = []
    freeze = previous = checksum(raw(h))
    for row, (begin, end) in zip(rows, slots):
        start = dict(trial_id=row["trial_id"], attempt_id=row["trial_id"] + "-1", position=row["position"],
                     requested=tag, manifest=manifest, ollama="0.35.0", options=opts, status="started",
                     prompt_sha256=row["prompt_sha256"], request_sha256=row["request_sha256"], resent=False,
                     started_utc=stamp(begin), previous=previous)
        body = "synthetic opaque reply"
        terminal = dict(start, reported=tag, status="received", response=body, response_sha256=checksum(body.encode()),
                        finish="stop", seconds=round(max(0.0, end - begin - 0.01), 6), finished_utc=stamp(end),
                        input_tokens=20, output_tokens=10, python="3.12.1", load_ns=None, prefill_ns=10, decode_ns=20)
        previous = checksum(raw(terminal))
        events.extend((start, terminal))
    if event_change:
        event_change(events)
    data = lines(events)
    (dest / "events.jsonl.gz").write_bytes(gzip.compress(data, mtime=0))
    (dest / "seal.json").write_bytes(raw(dict(freeze=freeze, count=len(rows), events=checksum(data))))
    return dest


class AuditTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(dir=Path(__file__).parent)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("collect.py", "record.py"):
            (self.root / name).write_bytes(b"fixture")

    def audit(self, mode="complete", expected=None):
        return report(load(self.root, mode, {} if expected is None else expected), mode)

    def test_interleaving_repeated_requests_and_two_clocks(self):
        fixture(self.root, "a_g", [(0, 1), (3, 5)])
        fixture(self.root, "new_module_g", [(1, 2)])
        data = self.audit()
        self.assertEqual(data["outside_protocol_registry"], ["a_g", "new_module_g"])
        self.assertEqual([b["wave"] for b in data["chronological_blocks"]], ["a_g", "new_module_g", "a_g"])
        self.assertEqual(data["totals"]["scheduled"]["max_output_tokens"], 96)
        self.assertEqual(data["duplicate_requests"]["extra_assignments"], 2)
        self.assertEqual(data["duplicate_requests"]["request_groups_with_multiple_receipts"], 1)
        seen = data["totals"]["observed"]
        self.assertEqual(seen["starts_by_day_utc"], {"2026-12-15": 3})
        self.assertEqual(seen["starts_by_day_asia_bishkek"], {"2026-12-15": 2, "2026-12-16": 1})
        self.assertEqual(seen["span_us"], 5000000)
        self.assertEqual(seen["request_wall_us"]["sum"], 4000000)
        self.assertEqual(seen["client_monotonic_us"]["sum"], 3970000)
        self.assertEqual(seen["between_requests_us"]["sum"], 1000000)
        self.assertEqual(seen["service"]["load_ns"], {"n": 0, "missing": 3, "sum": None})
        self.assertEqual(seen["service"]["decode_ns"]["sum"], 60)
        self.assertEqual(seen["input_tokens"]["sum"], 60)
        self.assertEqual(seen["output_tokens"]["sum"], 30)
        output = b"".join(cli.outputs(data).values())
        self.assertNotIn(b"synthetic opaque reply", output)
        self.assertNotIn(b"Synthetic user input", output)

    def test_risk_counts_and_service_missingness(self):
        fixture(self.root, "a_g", [(0, 1), (2, 3)], event_change=lambda rows: rows[-1].update(
            finish="length", input_tokens=2047, output_tokens=3, seconds=1.000001, decode_ns=None))
        data = self.audit()
        seen = data["totals"]["observed"]
        self.assertEqual(seen["length_below_cap"], 1)
        self.assertEqual(seen["finish"], {"stop": 1, "length": 1})
        self.assertEqual(seen["context"]["observed_over_context"], 1)
        self.assertEqual(seen["context"]["max_over_context"], 1)
        self.assertEqual(seen["context"]["min_remaining_at_observed_output"], -2)
        self.assertEqual(seen["client_longer_than_wall"], 1)
        self.assertEqual(seen["service"]["decode_ns"]["missing"], 1)
        self.assertEqual(data["duplicate_requests"]["groups_with_different_input_counts"], 1)

    def test_protocol_and_deadline_checks(self):
        fixture(self.root, "a_g", [(0, 1), (3, 4)])
        study = Study("new-study", "g", 2048, (("text", 32, 2),), stamp(3), stamp(1))
        wave = self.audit(expected={"a_g": (study, "g")})["waves"]["a_g"]
        self.assertTrue(wave["protocol_checked"])
        self.assertEqual(wave["starts_before_open"], 1)
        self.assertEqual(wave["starts_at_or_after_close"], 1)
        self.assertEqual(wave["finishes_after_close"], 1)
        with self.assertRaisesRegex(ValueError, "missing frozen waves"):
            self.audit(expected={"absent": (study, "g")})
        with self.assertRaisesRegex(ValueError, "wave protocol"):
            self.audit(expected={"a_g": (study, "t")})
        with self.assertRaisesRegex(ValueError, "setting counts"):
            self.audit(expected={"a_g": (Study("new-study", "g", 2048, (("text", 32, 3),)), "g")})

    def test_shared_launch_cutoff_and_incomplete_coverage(self):
        fixture(self.root, "earlier", [(0, 1)], header_change=lambda h: h.update(frozen_utc=stamp(-3)))
        fixture(self.root, "module_first", [(1, 2)])
        fixture(self.root, "module_later", [(4, 5)], sealed=False)
        gated = Study("new-study", "g", 2048, (("text", 32, 1),), first_before=stamp(2))
        expected = {k: (gated, "g") for k in ("module_first", "module_later")}
        partial = self.audit("partial", expected)["conditional_studies"][0]
        self.assertIsNone(partial["started_before_cutoff"])
        fixture(self.root, "module_later", [(4, 5)])
        full = self.audit(expected=expected)["conditional_studies"][0]
        self.assertTrue(full["started_before_cutoff"])
        self.assertTrue(full["earlier_receipts_finished_by_start"])
        fixture(self.root, "module_first", [(2, 3)])
        late = self.audit(expected=expected)["conditional_studies"][0]
        self.assertFalse(late["started_before_cutoff"])

    def test_plans_and_partial_skip_unsealed_data(self):
        fixture(self.root, "a_g", [(0, 1)])
        pending = fixture(self.root, "b_g", [(2, 3)], sealed=False)
        (pending / "events.jsonl.gz").write_bytes(b"invalid archive without a seal")
        (pending / "events.jsonl").write_bytes(b"never open")
        with self.assertRaisesRegex(ValueError, "unsealed waves"):
            self.audit()
        partial = self.audit("partial")
        self.assertEqual(partial["unsealed"], ["b_g"])
        self.assertEqual(partial["totals"]["scheduled"]["assignments"], 2)
        self.assertEqual(partial["totals"]["observed"]["receipts"], 1)
        self.assertIsNone(partial["waves"]["b_g"]["observed"])
        self.assertIn(b"unknown", cli.outputs(partial)["partial.md"])
        (pending / "seal.json").write_bytes(b"malformed")
        self.assertIsNone(self.audit("plans")["totals"]["observed"])
        with self.assertRaises(ValueError):
            self.audit("partial")

    def test_overlapping_or_reversed_timestamps(self):
        for slots in [[(-2, 1)], [(1, 0)], [(0, 3), (2, 4)]]:
            with self.subTest(slots=slots), self.assertRaisesRegex(ValueError, "chronology"):
                fixture(self.root, "a_g", slots)
                self.audit()
        fixture(self.root, "a_g", [(0, 3)])
        fixture(self.root, "b_g", [(2, 4)])
        with self.assertRaisesRegex(ValueError, "overlapping request"):
            self.audit()

    def test_event_corruption_with_fresh_seal(self):
        for key, bad in (("seconds", -1), ("seconds", float("nan")), ("seconds", 0.0000001),
                         ("decode_ns", -1), ("prefill_ns", True), ("load_ns", "0"),
                         ("input_tokens", 2048), ("input_tokens", True), ("output_tokens", 33),
                         ("output_tokens", -1), ("output_tokens", 2.5), ("finish", "aborted"),
                         ("response_sha256", "0" * 64), ("reported", "other"), ("python", ""),
                         ("position", True), ("status", "uncertain"), ("resent", True),
                         ("finished_utc", stamp(1).replace("+00:00", "+06:00"))):
            with self.subTest(key=key, bad=bad), self.assertRaises(ValueError):
                fixture(self.root, "a_g", [(0, 1)], event_change=lambda rows: rows[-1].update({key: bad}))
                self.audit()
        for change in (lambda rows: rows.pop(), lambda rows: rows.extend(rows[:2]),
                       lambda rows: rows[-2].update(previous="0" * 64),
                       lambda rows: rows[-2].update(attempt_id="other"),
                       lambda rows: rows[-2].update(position=1), lambda rows: rows.reverse()):
            with self.subTest(change=change), self.assertRaises(ValueError):
                fixture(self.root, "a_g", [(0, 1), (2, 3)], event_change=change)
                self.audit()

    def test_corrupted_rosters_and_headers(self):
        for change in (lambda rows: rows[0].update(prompt="changed"),
                       lambda rows: rows[0].update(request_sha256="0" * 64),
                       lambda rows: rows[0]["options"].update(num_predict=True),
                       lambda rows: rows[0]["options"].update(temperature=1),
                       lambda rows: rows[0].update(position=2),
                       lambda rows: rows[1].update(rows[0], position=2)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                fixture(self.root, "a_g", [(0, 1), (2, 3)], plan_change=change, sealed=False)
                self.audit("plans")
        for key, bad in (("ollama", "other"), ("seed", 0), ("manifest", "0" * 64),
                         ("maximum_output_tokens", 1), ("count", True),
                         ("plan_sha256", "0" * 64), ("sources", {})):
            with self.subTest(key=key), self.assertRaises(ValueError):
                fixture(self.root, "a_g", [(0, 1)], header_change=lambda h: h.update({key: bad}), sealed=False)
                self.audit("plans")

    def test_binding_and_canonical_form(self):
        path = fixture(self.root, "a_g", [(0, 1)])
        seal = path / "seal.json"
        original = json.loads(seal.read_bytes())
        for key in ("freeze", "events"):
            seal.write_bytes(raw(dict(original, **{key: "0" * 64})))
            with self.assertRaises(ValueError):
                self.audit()
        seal.write_bytes(b'{"count":1,' + raw(original)[1:])
        with self.assertRaisesRegex(ValueError, "duplicate JSON field"):
            self.audit()
        seal.write_bytes(raw(original))
        archive = path / "events.jsonl.gz"
        plain = gzip.decompress(archive.read_bytes())
        for malformed in (plain[:-1], b" " + plain):
            archive.write_bytes(gzip.compress(malformed))
            seal.write_bytes(raw(dict(original, events=checksum(malformed))))
            with self.assertRaisesRegex(ValueError, "noncanonical"):
                self.audit()

    def test_quantiles_and_round_trip(self):
        self.assertEqual(summary(range(1, 101))["p95"], 95)
        self.assertEqual(summary([3, 2, 1, 4])["p50"], 2)
        fixture(self.root, "a_g", [(0, 1)])
        output = self.root / "usage"
        output.mkdir()
        original_load = load
        def synthetic(root, mode):
            return original_load(root, mode, {})
        def run(*flags):
            with patch.object(cli, "HERE", output), patch.object(cli, "load", synthetic), \
                    patch("sys.argv", ["usage", *flags]), redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                cli.main()
        run("--plans", "--write")
        run("--partial", "--write")
        run("--write")
        run()
        self.assertEqual((output / "usage.md").read_bytes(), cli.outputs(self.audit())["usage.md"])
        self.assertEqual(len(list(output.iterdir())), 6)
        (output / "usage.json").write_bytes(b"stale report")
        with self.assertRaises(SystemExit):
            run()
