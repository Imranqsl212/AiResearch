"""Synthetic plans and receipts only, isolated from every study roster."""
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from . import audit
from .. import record
from ..usage import reader


def stamp(seconds):
    base = datetime(2026, 12, 16, 4, 25, tzinfo=timezone.utc)
    return (base + timedelta(seconds=seconds)).isoformat(timespec="microseconds")


def previous(bridge="complete"):
    optional = {}
    for study, last in (("modules", -600), ("reissue", -500), ("bridge", 10)):
        status = bridge if study == "bridge" else "complete"
        profiles = {}
        for p in "gt":
            profiles[study + "_" + p] = (
                dict(status="absent", first_start=None, last_record=None) if status == "absent" else
                dict(status="sealed", first_start=stamp(last - 5), last_record=stamp(last)))
        optional[study] = dict(status=status, profiles=profiles)
    by_profile = {}
    for p, assigned in dict(q=4576, g=15110, t=15040).items():
        cap = sum(c for profiles, _, c in audit.base.integrity.COUNTS.values() if p in profiles)
        cap += {"q": 0, "g": 1900 * 32, "t": 1878 * 32}[p]
        missing = 1824 if bridge == "absent" and p in "gt" else 0
        n = assigned - missing
        by_profile[p] = dict(assigned=assigned, max_output_tokens=cap, received=n, unresolved=0,
                             no_record=missing, missing=missing, input_tokens=2 * n,
                             output_tokens=n, client_us=1000000 * n)
    combined = {k: sum(row[k] for row in by_profile.values()) for k in by_profile["q"]}
    return dict(as_of_utc=stamp(1000), optional=optional, combined_by_profile=by_profile,
                sealed_rosters=29 if bridge == "absent" else 31, combined=combined)


class Eligibility(TestCase):
    def test_bridge_and_other_prerequisites(self):
        for status, ready in (("complete", 10), ("absent", 0), ("partial", None)):
            self.assertEqual(audit.predecessor(previous(status)),
                             reader.utc(stamp(ready)) if ready is not None else None)
        for study in ("modules", "reissue"):
            old = previous()
            old["optional"][study]["status"] = "partial"
            self.assertIsNone(audit.predecessor(old))
        old = previous("absent")
        old["optional"]["bridge"]["profiles"]["bridge_g"]["first_start"] = stamp(-4)
        with self.assertRaises(ValueError):
            audit.predecessor(old)

    def test_later_module_or_reissue_still_controls(self):
        for study in ("modules", "reissue"):
            old = previous("absent")
            old["optional"][study]["profiles"][study + "_g"]["last_record"] = stamp(900)
            self.assertEqual(audit.predecessor(old), reader.utc(stamp(900)))


class Ledger(TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        root = Path(stack.enter_context(TemporaryDirectory(dir=audit.HERE)))
        self.output = root / "migration_usage"
        self.output.mkdir()
        self.rosters = root / "migrations" / "rosters"
        self.old = root / "previous.json"
        stack.enter_context(patch.multiple(audit, HERE=self.output, FINAL=self.output / "final.json",
                                           PINS=self.output / "rosters.sha256"))
        stack.enter_context(patch.object(audit.design, "ROSTERS", self.rosters))
        stack.enter_context(patch.object(audit.design, "verify"))
        self.baseline = stack.enter_context(patch.object(audit.base, "_check"))
        stack.enter_context(patch.object(audit.base, "FINAL", self.old))
        self.clock = stack.enter_context(patch.object(record, "utc", return_value=stamp(13000)))
        self.prior()
        self.plans = {}
        for name in audit.NAMES:
            path = self.rosters / name
            path.mkdir(parents=True)
            model, manifest = reader.PROFILES[name[-1]]
            rows = [record.trial(f"fixture {i}", dict(block=i // 96, index=i),
                                 record.spec(values=("A", "B")) if i % 3 else None,
                                 limit=32 if i % 3 else 1152, ctx=4096) for i in range(384)]
            items = record.build(name, model, rows)
            plan = record.lines(items)
            header = dict(wave=name, model=model, manifest=manifest, count=384, seed=record.SEED,
                          sources={}, ollama="0.35.0", frozen_utc=stamp(-2000),
                          maximum_output_tokens=155648, plan_sha256=record.digest(plan))
            (path / "plan.jsonl.gz").write_bytes(gzip.compress(plan, mtime=0))
            (path / "freeze.json").write_text(record.dump(header))
            self.plans[name] = header, items
        pins = "".join(f"{record.obj_hash(h)}  {n}\n" for n, (h, _) in self.plans.items())
        audit.PINS.write_text(pins)
        stack.enter_context(patch.object(audit, "ANCHOR", record.digest(pins)))

    def prior(self, bridge="complete"):
        ledger = previous(bridge)
        self.old.write_text(record.dump(ledger))
        states = {k: v["status"] for k, v in ledger["optional"].items()}
        self.baseline.return_value = states, {"disposition/final.json"}

    def deliver(self, n, first=11, terminal=None):
        # Independent expansion of the scheduled profile order.
        pattern = "".join(p * 96 for p in "gttgtggt")
        for name, (h, rows) in self.plans.items():
            path = self.rosters / name
            events = []
            prev = record.obj_hash(h)
            for i, p in enumerate(pattern):
                if i > n or (i == n and not terminal) or p != name[-1]:
                    continue
                start = record.started(h, rows[len(events) // 2], prev, stamp(first + i))
                events.append(start)
                end = stamp(first + i + 1)
                if i == n:
                    if terminal == "uncertain":
                        events.append(dict(start, status="uncertain", reason="FixtureError", finished_utc=end))
                    break
                reply = dict(start, status="received", finished_utc=end, reported=h["model"],
                             response="fixture", response_sha256=record.digest("fixture"),
                             finish="stop", input_tokens=2, output_tokens=1, seconds=1, python="3.11.0",
                             load_ns=None, prefill_ns=1, decode_ns=2)
                events.append(reply)
                prev = record.obj_hash(reply)
            if events:
                raw = record.lines(events)
                if len(events) == 768 and events[-1]["status"] == "received":
                    (path / "events.jsonl.gz").write_bytes(gzip.compress(raw, mtime=0))
                    (path / "seal.json").write_text(record.dump(
                        dict(freeze=record.obj_hash(h), count=384, events=record.digest(raw))))
                else:
                    (path / "events.jsonl").write_bytes(raw)

    def test_pins_and_freeze_bytes_bound(self):
        self.assertEqual(audit.plans()["assigned"], 768)
        path = self.rosters / "migrate_g" / "freeze.json"
        path.write_bytes(path.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "freeze hash"):
            audit.plans()
        # Replacing the index alongside an altered freeze must fail too.
        altered = "".join(f"{record.digest((self.rosters / n / 'freeze.json').read_bytes())}  {n}\n"
                          for n in audit.NAMES)
        audit.PINS.write_text(altered)
        with self.assertRaisesRegex(ValueError, "freeze hash"):
            audit.plans()

    def test_complete_and_inventory(self):
        self.deliver(768)
        with self.assertRaisesRegex(ValueError, "missing or indirect file"):
            audit._check(True)
        for member in audit.PRODUCTS:
            (self.rosters.parent / member).write_bytes(b"fixture")
        states, members = audit._check(True)
        self.assertEqual(set(states.values()), {"complete"})
        self.assertEqual(audit.verify(), states)
        self.assertEqual(audit.required(), members)
        self.assertEqual(sum(p.endswith("seal.json") for p in members), 2)
        self.assertIn("disposition/final.json", members)
        self.assertTrue(audit.PLAN_PATHS <= members)
        self.assertTrue({"migrations/" + m for m in audit.PRODUCTS} <= members)
        saved = json.loads(audit.FINAL.read_bytes())
        self.assertEqual(saved["sealed_rosters"], 33)
        self.assertEqual(saved["combined"]["received"], 35494)
        self.assertEqual(saved["combined"]["max_output_tokens"], 3672704)
        self.assertEqual(saved["migrations"]["totals"]["client_us"], 768000000)
        with self.assertRaises(ValueError):
            audit._check(True)
        self.old.write_bytes(self.old.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "ledger changed"):
            audit.verify()

    def test_absent_after_deadline_only(self):
        self.prior("absent")
        self.clock.return_value = stamp(4799)
        with self.assertRaisesRegex(ValueError, "launch window open"):
            audit._check(True)
        self.clock.return_value = stamp(4800)
        states, members = audit._check(True)
        self.assertEqual(states["migrations"], "absent")
        self.assertFalse(any(p.endswith(("seal.json", ".jsonl")) for p in members))
        saved = json.loads(audit.FINAL.read_bytes())
        self.assertEqual(saved["combined"]["missing"], 3648 + 768)
        self.assertEqual(saved["migrations"]["totals"]["no_record"], 768)
        (self.output / "unknown.jsonl").write_bytes(b"x")
        with self.assertRaisesRegex(ValueError, "unknown migration snapshot"):
            audit.verify()

    def test_single_seal_and_standalone_snapshot(self):
        self.deliver(700, terminal="uncertain")
        self.clock.return_value = stamp(1100)
        states, members = audit._check(True)
        self.assertEqual(states["migrations"], "partial")
        self.assertIn("migrations/rosters/migrate_g/seal.json", members)
        self.assertIn("migration_usage/migrate_t.jsonl", members)
        self.assertNotIn("migrations/rosters/migrate_t/events.jsonl", members)
        counts = json.loads(audit.FINAL.read_bytes())["migrations"]["totals"]
        self.assertEqual((counts["received"], counts["unresolved"], counts["no_record"]), (700, 1, 67))
        live = self.rosters / "migrate_t" / "events.jsonl"
        snap = self.output / "migrate_t.jsonl"
        self.assertEqual(live.read_bytes(), snap.read_bytes())
        live.write_bytes(live.read_bytes() + b"\n")
        with self.assertRaisesRegex(ValueError, "changed live journal"):
            audit.verify()
        live.rename(self.output / "fixture.live")
        self.assertEqual(audit.verify(), states)
        snap.write_bytes(snap.read_bytes()[:-1])
        with self.assertRaises(ValueError):
            audit.verify()

    def test_unresolved_cutoff_and_two_snapshots(self):
        self.deliver(100, terminal="started")
        self.clock.return_value = stamp(11999)
        with self.assertRaisesRegex(ValueError, "delivery window open"):
            audit._check(True)
        self.clock.return_value = stamp(12000)
        states, members = audit._check(True)
        self.assertEqual(states["migrations"], "partial")
        self.assertEqual(sum(p.endswith(".jsonl") for p in members), 2)
        self.assertEqual(audit.verify(), states)

    def test_no_stale_migration_products(self):
        self.deliver(1)
        (self.rosters.parent / "results.json").write_bytes(b"fixture")
        with self.assertRaisesRegex(ValueError, "stale product"):
            audit._check(True)
        self.assertFalse(audit.FINAL.exists())

    def test_overlap_with_predecessor_and_interrupted_bridge(self):
        self.deliver(1, first=9)
        with self.assertRaisesRegex(ValueError, "predecessor"):
            audit._check(True)
        self.prior("partial")
        with self.assertRaisesRegex(ValueError, "predecessor"):
            audit._check(True)

    def test_no_skipped_profile(self):
        self.deliver(97)
        (self.rosters / "migrate_g" / "events.jsonl").rename(self.output / "fixture.live")
        with self.assertRaisesRegex(ValueError, "non-prefix"):
            audit._check(True)

    def test_first_start_equal_to_deadline(self):
        self.deliver(1, first=4800)
        with self.assertRaisesRegex(ValueError, "deadline"):
            audit._check(True)
