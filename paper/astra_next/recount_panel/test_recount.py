"""All events here are fabricated in memory. The real inputs are frozen plans only."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main
import gzip
import itertools
import shutil

import counts
import design as d
import receipts
import recount


def synthetic_events(header, trials, index):
    """Three deterministic simulators. The second presentation can be scheduled first."""
    beginning = datetime(2026, 12, 15, 11, tzinfo=timezone.utc)
    previous = d.hashed(header)
    for pos, t in enumerate(trials):
        block, within = divmod(pos, 230)
        time = beginning + timedelta(seconds=block*690 + index*230 + within)
        row = t.row
        start = dict(trial_id=row["trial_id"], position=pos+1, requested=header["model"],
                     manifest=header["manifest"], ollama=header["ollama"], options=row["options"],
                     attempt_id=row["trial_id"] + "-1", previous=previous, resent=False,
                     started_utc=time.isoformat(), request_sha256=row["request_sha256"],
                     prompt_sha256=row["prompt_sha256"], status="started")
        yield start
        # Policy with deliberately opposite repeats, always follow, always truncated.
        m = row["meta"]
        follow = (m["matches"] >= 5) if index == 0 else True
        if index == 0 and (m["arm"].startswith("repeat") or (m["arm"], m["row"]) == ("tie", "1")):
            follow = not follow
        response = d.encode({"answer": m["labels"][m["producer"] if follow else 1-m["producer"]]})
        end = dict(start, status="received", response=response, response_sha256=d.digest(response),
                   input_tokens=256, output_tokens=32 if index == 2 else 8, reported=header["model"],
                   finish="length" if index == 2 else "stop", seconds=0.5,
                   finished_utc=(time + timedelta(seconds=0.5)).isoformat())
        yield end
        previous = d.hashed(end)


def pack(header, events):
    raw = "".join(d.encode(item) + "\n" for item in events).encode()
    return raw, dict(freeze=d.hashed(header), events=d.digest(raw), count=3680)


class PanelTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.load_plans()
        cls.header, cls.trials = cls.plans["panel_q"]
        cls.prefixes, cls.bits = d.displays(cls.header, d.ROOT)
        cls.events = list(synthetic_events(cls.header, cls.trials, 0))

    def test_three_synthetic_seals(self):
        with TemporaryDirectory() as tmp:
            runs = Path(tmp)
            for i, (wave, (h, trials)) in enumerate(self.plans.items()):
                path = runs / wave
                path.mkdir()
                for name in ("freeze.json", "plan.jsonl.gz"):
                    shutil.copyfile(d.ROOT / "runs" / wave / name, path / name)
                data, seal = pack(h, synthetic_events(h, trials, i))
                (path / "events.jsonl.gz").write_bytes(gzip.compress(data, compresslevel=1))
                (path / "seal.json").write_text(d.encode(seal))
            report = recount.recount(runs, sealed=True)
            q, g, t = (report["profiles"][k] for k in d.PINS)
            self.assertEqual(report["planned_assignments"], 11040)
            self.assertEqual(q["unique_request_choices"]["n"], 3424)
            self.assertEqual(q["repeats"]["all"]["disagree_both_valid"], 224)
            self.assertEqual(g["repeats"]["all"]["disagree_both_valid"], 0)
            self.assertEqual(t["repeats"]["all"]["neither_valid"], 224)
            self.assertEqual(t["length_finishes"], 3680)
            for view in d.VIEWS:
                result = q["views"][view]
                self.assertEqual(result["blocks_over_40"], 16)
                self.assertEqual(result["overall"]["agree"], 960)
                self.assertEqual(result["overall"]["expected_correct_tenths"], 5760)
                self.assertEqual(result["overall"]["expected_denominator"], 9600)
                self.assertEqual(result["nearest_errors"]["adaptive"], [480, 384, 384, 320, 320])
                self.assertEqual(result["nearest_errors"]["static"], [480, 384, 384, 320, 320])
                self.assertEqual(result["complements"]["disagree_both_valid"], 480)
                for task in d.TASKS:
                    self.assertEqual(result["by_task"][task]["agree"], 240)
                    self.assertEqual(result["leave_out"][task]["n"], 720)
                self.assertEqual(result["follow_preserves"]["n"], 480)
                self.assertEqual(result["follow_changes"]["n"], 480)
                self.assertEqual(g["views"][view]["overall"]["agree"], 480)
                self.assertEqual(g["views"][view]["overall"]["expected_correct_tenths"], 4800)
                self.assertEqual(g["views"][view]["nearest_errors"]["adaptive"], [0]*5)
                self.assertEqual(t["views"][view]["overall"]["agree"], 0)
                self.assertEqual(t["views"][view]["overall"]["n"], 960)
                self.assertEqual(t["views"][view]["overall"]["valid"], 0)
            for k in d.KINDS:
                c = q["controls"][k]
                self.assertEqual(c["recognition"]["correct"], 16)
                self.assertEqual(c["tie"]["0"]["decisive_n"], 0)
                self.assertEqual(c["difference_of_changes"], {"numerator": 16, "denominator": 16})
                self.assertEqual(c["changes"]["other"]["delta_follow"], 0)
            previous = d.encode(report)
            recount.compare_report(report, previous)
            q["views"]["code_raw"]["overall"]["n"] = 959
            with self.assertRaisesRegex(ValueError, "differs"):
                recount.compare_report(report, previous)
            # A complete profile cannot be silently substituted for another.
            for name in ("seal.json", "events.jsonl.gz"):
                shutil.copyfile(runs / "panel_g" / name, runs / "panel_q" / name)
            with self.assertRaisesRegex(ValueError, "seal"):
                receipts.read_sealed(self.plans, runs)

    def test_prompt_and_source_mutations(self):
        trial = next(t for t in self.trials if t.slot[:2] == ("both", "raw")
                     and t.context.task == "totals")
        text = trial.row["prompt"]
        for change in [text + "\nTarget: A", text.replace("Today ", "Target: A\nToday ", 1),
                       text.replace("initial=0", "initial=None", 1),
                       text.replace("tied.", "tied. Target: B")]:
            with self.assertRaises(ValueError):
                d.decode(dict(trial.row, prompt=change), self.prefixes)
        for field, value in (("target", "A"), ("other", 4), ("producer", 1-trial.context.producer)):
            with self.assertRaises(ValueError):
                d.decode(dict(trial.row, meta={**trial.row["meta"], field: value}), self.prefixes)
        with self.assertRaises(ValueError):
            d.verify_row(dict(trial.row, target="A"), self.header, trial.row["position"])
        with self.assertRaises(ValueError):
            d.verify_row(dict(trial.row, options=dict(d.OPTIONS, temperature=True)),
                         self.header, trial.row["position"])

    def test_replaced_sources_and_rewritten_freeze(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("PANEL.md", "identification/decks.json", *set(d.TASKS.values())):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(d.ROOT / name, root / name)
            shutil.copyfile(root / d.TASKS["totals"], root / d.TASKS["C07"])
            with self.assertRaisesRegex(ValueError, "source changed"):
                d.displays(self.header, root)
            path = root / "runs" / "panel_q"
            path.mkdir(parents=True)
            rewritten = dict(self.header, count=3679)
            (path / "freeze.json").write_text(d.encode(rewritten))
            with self.assertRaisesRegex(ValueError, "unexpected freeze"):
                d.load_plans(root / "runs", root)

    def test_changes_that_preserve_all_counts(self):
        group = list(self.trials[:230])
        i = next(i for i, t in enumerate(group) if t.slot == ("both", "raw", d.DECK[9]))
        trial = group[i]
        name = trial.context.runner
        prompt = trial.row["prompt"]
        # Flip request and execution together. The agreement vector still matches exactly.
        for part in (name + " requested: ", name + " executed:  "):
            j = prompt.index(part) + len(part)
            prompt = prompt[:j] + ("A" if prompt[j] == "B" else "B") + prompt[j+1:]
        group[i] = d.decode(dict(trial.row, prompt=prompt), self.prefixes)
        self.assertEqual(trial.active, group[i].active)
        with self.assertRaisesRegex(ValueError, "current executions"):
            d.check_context(group, self.bits)
        group = list(self.trials[:230])
        # A coordinated row swap preserves flags, map, uniqueness and 4/6 balance.
        for j, t in enumerate(group):
            if t.slot[2] in d.DECK[4:7:2]:
                meta = dict(t.row["meta"], row=d.DECK[6] if t.slot[2] == d.DECK[4] else d.DECK[4])
                group[j] = d.decode(dict(t.row, meta=meta), self.prefixes)
        with self.assertRaisesRegex(ValueError, "deck or row swap"):
            d.check_context(group, self.bits)

    def test_missing_and_duplicate_rows(self):
        with self.assertRaisesRegex(ValueError, "denominator"):
            d.validate(self.trials[:-1], self.bits)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            d.check_context(self.trials[:229] + [self.trials[0]], self.bits)

    def test_event_corruption_even_with_recomputed_seal(self):
        for events in [self.events[:-1], self.events + self.events[:2],
                       self.events[:2] + self.events[:-2],
                       [self.events[0], self.events[3]] + self.events[2:]]:
            with self.assertRaises(ValueError):
                receipts.verify_events(self.header, self.trials, *pack(self.header, events))
        for field, value in (("reported", "other"), ("input_tokens", True), ("output_tokens", 33),
                             ("response", "changed"), ("resent", True), ("previous", "0"*64),
                             ("finished_utc", "2026-12-15T09:00:00+00:00")):
            events = self.events[:]
            events[1] = {**events[1], field: value}
            with self.assertRaises(ValueError):
                receipts.verify_events(self.header, self.trials, *pack(self.header, events))
        raw, seal = pack(self.header, self.events)
        with self.assertRaisesRegex(ValueError, "denominator"):
            receipts.verify_events(self.header, self.trials, raw, dict(seal, count=3679))

    def test_binary_decoder(self):
        self.assertEqual(receipts.parse(' \n{"answer": "B"} ', "stop"), "B")
        self.assertIsNone(receipts.parse('{"answer":"A"}', "length"))
        for bad in ('A', '{"answer":"A","answer":"B"}', '{"answer":"A","target":"B"}',
                    '{"answer":"a"}', '{"answer":true}', '{"answer":["A"]}', '{"answer":" B"}'):
            self.assertIsNone(receipts.parse(bad, "stop"))

    def test_adaptive_switch(self):
        rows = list(itertools.product((0, 1), repeat=3))
        columns = tuple(map(counts.mask, zip(*rows)))
        target = counts.mask(b if a else c for a, b, c in rows)
        # Pad to at least four selectable positions for the fourth budget.
        costs = counts.distances(columns + (0,), 255, target)
        self.assertEqual(costs["adaptive"][2], 0)
        self.assertEqual(costs["static"][2], 2)
        self.assertEqual(costs["static"][3], 0)


if __name__ == "__main__":
    main()
