"""Fabricated event chains and timing. No stored records are opened."""
from copy import deepcopy
from unittest import TestCase

from .audit import chronology, physical
from .plans import OPTIONS, SCHEMA, WAVES, schedule
from .records import canonical, chain, compare, key, read, sha, trial


class RecordTests(TestCase):
    def test_seal_and_receipt_checks(self):
        head = dict(model="m", manifest="h", ollama="o", frozen_utc="2026-12-01T00:00:00Z")
        r = trial("toy_g", 1, "Msg", {}, OPTIONS, SCHEMA)
        sent = dict(status="started", attempt_id=r["trial_id"]+"-1", requested="m", manifest="h",
                    ollama="o", previous=key(head), started_utc="2026-12-01T00:00:01Z", resent=False,
                    **{k: r[k] for k in ("position", "trial_id", "request_sha256",
                                       "prompt_sha256", "options")})
        end = dict(sent, status="received", reported="m", response="[]", finish="stop", seconds=1,
                   finished_utc="2026-12-01T00:00:02Z", input_tokens=5, output_tokens=1,
                   response_sha256=sha("[]"), python="3.11.8", load_ns=None, prefill_ns=3, decode_ns=1)

        def check(e):
            data = canonical(sent)+b"\n"+canonical(e)+b"\n"
            return chain(head, [r], data, dict(freeze=key(head), events=sha(data), count=1))

        self.assertEqual(check(end), [end])
        for change in (dict(response="bad"), dict(output_tokens=385), dict(resent=True),
                       dict(seconds=1.2345678), dict(load_ns=-1), dict(extra="field"),
                       dict(input_tokens=True), dict(previous="another"), dict(status="uncertain")):
            with self.assertRaises(ValueError):
                check(dict(end, **change))
        with self.assertRaises(ValueError):
            read('{"n": 1, "n": 2}')
        with self.assertRaises(ValueError):
            compare(True, 1, "typed")

    def test_order_and_deadline(self):
        then = "2026-12-16T16:00:00Z"
        prior = dict(full_rows=dict(status="absent"), assigned_rosters=41, as_of_utc=then,
                     combined=dict.fromkeys(physical([]), 0))
        heads = {w: dict(frozen_utc=then) for w in WAVES}
        ends = {w: [] for w in WAVES}
        for w, lo, hi in schedule():
            for _ in range(lo, hi):
                ends[w].append(dict(started_utc=then, finished_utc=then, input_tokens=1,
                                    output_tokens=1, finish="stop", seconds=0))
        stages = {k: physical([r for w in names for r in ends[w]]) for k, names in
                  (("toys", WAVES[:2]), ("projects", WAVES[2:]), ("totals", WAVES))}
        status = dict(stages, profiles={w: dict(status="sealed", **physical(ends[w])) for w in WAVES})
        now = dict(assigned_rosters=45, as_of_utc="2026-12-16T20:00:00Z", compact=status,
                   combined=stages["totals"])
        chronology(now, prior, heads, ends)
        altered = deepcopy(ends)
        altered["toy_t"][0]["finished_utc"] = "2026-12-16T16:00:01Z"
        with self.assertRaisesRegex(ValueError, "dispatch order"):
            chronology(now, prior, heads, altered)
        altered = deepcopy(ends)
        altered["toy_g"][0]["started_utc"] = "2026-12-16T17:15:00Z"
        with self.assertRaisesRegex(ValueError, "late first"):
            chronology(now, prior, heads, altered)
        altered = deepcopy(ends)
        last = altered[schedule()[-1][0]][-1]
        last.update(started_utc="2026-12-16T18:55:00Z", finished_utc="2026-12-16T18:56:00Z")
        with self.assertRaisesRegex(ValueError, "dispatch order"):
            chronology(now, prior, heads, altered)
        last.update(started_utc="2026-12-16T18:54:59Z")
        chronology(now, prior, heads, altered)
