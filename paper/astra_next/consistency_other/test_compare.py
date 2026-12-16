"""Frozen designs, generated responses and stub outcomes. No live collection or execution."""
from contextlib import redirect_stderr
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

from ..balanced_history import study
from ..crossed import score as crossing
from ..js_transfer import score as transfer
from ..recount_other import archive, decode, design, javascript, tally
from . import compare
from .__main__ import main


def receipt(index, earlier=False):
    text = '{"answer":"A"}' if index % 3 else '{"answer":"B"}'
    instant = "2026-12-15T" + ("17:59:00" if earlier else "18:01:00") + "+00:00"
    return dict(input_tokens=120 + index % 9, response=text, finish="stop" if index % 11 else "length",
                started_utc=instant, finished_utc=instant, response_sha256=sha256(text.encode()).hexdigest())


def choice_wave(plan, ends, outcomes, report):
    return dict(plan={"assignments": len(plan.rows)}, outcomes=outcomes, design=report,
                receipts=dict(count=len(ends), input_tokens=sum(x["input_tokens"] for x in ends)))


def cycle(cases):
    roster = archive.plan(compare.ROOT, "cycle_t")
    old = archive.plan(compare.ROOT, "panel_t")
    grid = design.balanced(compare.ROOT, roster, old, cases)
    prior = [receipt(i, earlier=True) for i in range(len(old.rows))]
    later = [receipt(i) for i in range(len(roster.rows))]
    # Both production readers are replaced by synthetic data before invoking the scorer.
    with mock.patch.object(study, "finished", side_effect=[
            (old.header, list(zip(old.rows, prior))), (roster.header, list(zip(roster.rows, later)))]):
        a = study.score("t")
    b = choice_wave(roster, later, tally.cycle_totals(grid, later, prior), grid.report)
    return a, b


def crossed(cases):
    roster = archive.plan(compare.ROOT, "crossed_t")
    grid = design.crossing(roster, cases)
    ends = [receipt(i) for i in range(len(roster.rows))]
    a = crossing.summary([crossing.observation(row, end) for row, end in zip(roster.rows, ends)])
    return a, choice_wave(roster, ends, tally.crossed_totals(grid, ends), grid.report)


def js_transfer(cases):
    roster = archive.plan(compare.ROOT, "js_transfer_t")
    grid = design.transfer(roster, cases)
    grades, outcomes = [], []
    # Synthesize abstract file results directly. No source is decoded or run here.
    for i, (row, x) in enumerate(zip(roster.rows, grid.problems)):
        o = tally.Outcome(x, i % 2, 55, "choice")
        if i % 11 == 0:
            o = replace(o, value=None, kind="invalid")
        elif x.mode == "edit":
            if i % 7 == 1:
                o = replace(o, value=x.start, kind="keep")
            elif i % 7 == 2:
                o = replace(o, value=x.start, kind="same", statuses=("ok",)*8)
            elif i % 7 == 3:
                o = replace(o, value=None, kind="change", statuses=("type",)*8)
            else:
                o = replace(o, kind="change", statuses=("ok",)*8)
        outcomes.append(o)
        grades.append(dict(row["meta"], trial_id=row["trial_id"], joint=o.value, kind=o.kind,
                           valid=o.kind != "invalid", status=o.statuses,
                           finish="length" if o.kind == "invalid" else "stop",
                           seconds=0.1, input_tokens=55, output_tokens=6))
    a = dict(transfer.score(grades), profile="t", executions=100, receipt_sha256="a"*64)
    size = sum(len(r.statuses) for r in outcomes)
    b = dict(plan={"assignments": len(outcomes)}, outcomes=javascript.summarize(outcomes, cases),
             evaluator=dict(distinct_executions=100, archive_payload_sha256="a"*64, verified_grades=560,
                            file_input_uses=size, reused_file_input_uses=size-100),
             receipts=dict(input_tokens=560*55, output_tokens=560*6, count=560,
                           length_stops=sum(x.kind == "invalid" for x in outcomes)))
    return a, b


class Compare(TestCase):
    @classmethod
    def setUpClass(cls):
        cases = decode.fixtures(compare.ROOT)
        cls.data = dict(cycle=cycle(cases), crossed=crossed(cases), js_transfer=js_transfer(cases))

    def test_cycle_and_repeats(self):
        a, b = self.data["cycle"]
        compare.cycle(compare.Checks("cycle_t"), a, b)
        for field in ("byte_identical_reply", "mode_changed", "different_bishkek_dates_started_utc"):
            other = deepcopy(b)
            other["outcomes"]["repeats"]["overall"][field] += 1
            with self.assertRaisesRegex(ValueError, field):
                compare.cycle(compare.Checks("cycle_t"), a, other)

    def test_crossed_invalids_and_relabeling(self):
        a, b = self.data["crossed"]
        compare.crossed(compare.Checks("crossed_t"), a, b)
        for key in ("lower", "upper", "unknown", "neither", "gain", "loss", "both", "equal_tokens"):
            other = deepcopy(a)
            other["by_task"]["C35"]["by_view"]["raw"]["name_conflict"][key] += 1
            with self.assertRaisesRegex(ValueError, key):
                compare.crossed(compare.Checks("crossed_t"), other, b)

    def test_crossed_shared_controls(self):
        a, b = self.data["crossed"]
        other = deepcopy(b)
        other["outcomes"]["presentation_pairs"]["raw_to_short"]["input_token_delta"]["123"] = 1
        with self.assertRaisesRegex(ValueError, "raw_to_short/token_delta"):
            compare.crossed(compare.Checks("crossed_t"), a, other)

    def test_js_invalid_and_failed_files(self):
        a, b = self.data["js_transfer"]
        compare.javascript(compare.Checks("js_transfer_t"), a, b)
        other = deepcopy(b)
        other["outcomes"]["guarded"]["cells"]["edit"]["raw"]["failed_files"] += 1
        with self.assertRaisesRegex(ValueError, "failed_files"):
            compare.javascript(compare.Checks("js_transfer_t"), a, other)

    def test_js_paired_net_distinguishes_missing_from_inversion(self):
        rec = dict(transition={left: {right: int((left, right) == ("neither", "follow"))
                                     for right in ("follow", "invert", "neither")}
                               for left in ("follow", "invert", "neither")},
                   pairs=1, both_have_mode=0, net_toward_follow=0, mode_changed=0)
        orig = dict(cells={"none_follow": 1}, pairs=1, net_follow=1)
        compare.javascript_pair(compare.Checks("js_transfer_t"), "pair", orig, rec, 1)
        with self.assertRaisesRegex(ValueError, "net_follow"):
            compare.javascript_pair(compare.Checks("js_transfer_t"), "pair", dict(orig, net_follow=0), rec, 1)

    def test_js_package_and_denominator(self):
        a, b = self.data["js_transfer"]
        for key in ("preservation_possible", "repair_earned"):
            other = deepcopy(b)
            cell = other["outcomes"]["guarded"]["omit_package"]["Papa Parse"]["one_minus_edit"]["confirmed"]
            cell[key] += 1
            with self.assertRaisesRegex(ValueError, "papaparse"):
                compare.javascript(compare.Checks("js_transfer_t"), a, other)

    def test_js_marginal_rate_reversal(self):
        a, b = self.data["js_transfer"]
        changed = deepcopy(a)
        rates = changed["interfaces"]["edit"]["rates"]["raw"]
        rates["9"]["follow"] += 1
        rates["1"]["follow"] -= 1
        with self.assertRaisesRegex(ValueError, "/1/follow"):
            compare.javascript(compare.Checks("js_transfer_t"), changed, b)

    def test_all_partial_pair_bounds(self):
        # Validate the crosswalk against both scorers for each missingness pattern.
        x = decode.Problem("totals", 0, 0, "AB", 0, "Iris", "Iris", (), "short")
        for u in (0, 1, None):
            for v in (0, 1, None):
                def synth(y):
                    return tally.Outcome(x, y, 20, "invalid" if y is None else "choice")
                def primary(y):
                    return dict(follow=None if y is None else 1-y, input_tokens=20)
                a = crossing.paired([(primary(u), primary(v))])
                b = tally.switch([(synth(u), synth(v))])
                compare.crossed_pair(compare.Checks("crossed_t"), "arm", a, b, 1, bounds=True)

    def test_bad_values(self):
        for raw in (b'{"k": 1, "k": 2}', b'{"k": NaN}'):
            with self.assertRaises(ValueError):
                compare.strict(raw)
        with self.assertRaises(ValueError):
            compare.Checks("example").eq("count", True, 1)

    def test_closed_cli_and_changed_input(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            waves = {name: self.data[name.rsplit("_", 1)[0]][1] for name in compare.WAVES}
            documents = {
                "recount_other/results.json": dict(schema="astra-recount-other-v1", mode="sealed",
                    waves=waves, planned_assignments=10592, protocol_deviations=[]),
                "balanced_history/results.json": {k: self.data["cycle"][0] for k in "qgt"},
                "crossed/results.json": {k: self.data["crossed"][0] for k in "gt"},
                **{f"js_transfer/results_{k}.json": dict(self.data["js_transfer"][0], profile=k)
                   for k in "gt"},
            }
            for path, value in documents.items():
                (root/path).parent.mkdir(exist_ok=True)
                (root/path).write_text(json.dumps(value), encoding="utf-8")
            report = str(root / "summary.json")
            self.assertEqual(main(["--root", tmp, "--output", report]), 0)
            self.assertEqual(main(["--root", tmp, "--compare", report]), 0)
            self.assertEqual(compare.verify(root)["assignments"], 10592)
            path = root / "crossed/results.json"
            path.write_bytes(path.read_bytes() + b"\n")
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as failure:
                main(["--root", tmp, "--compare", report])
            self.assertEqual(failure.exception.code, 2)
            path.write_text('{"wrong": {}}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "profiles"):
                compare.verify(root)
