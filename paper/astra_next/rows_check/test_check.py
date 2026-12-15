"""Fabricated messages, plans, responses and seals. Never opens a study file."""
from collections import defaultdict
from datetime import timedelta
import gzip
from itertools import product
from math import comb
from pathlib import Path
import unittest
from unittest.mock import patch

from . import __main__ as cli, receipts, records
from .counts import Trial, bounds, overlap, repeat_counts, repeats, summarize
from .history import CHOICE, OPTIONS, Context, Display, History, predict
from .plans import Study, mask_order, profile_report, reconstruct, serial_order
from .records import Roster, decode, pack, sha, utc, wire_hash


def message(p, active=992, unrelated=248):
    # Deliberately different masks, program body and wording from the real panel.
    iris, opal = (active, unrelated) if p == "g" else (unrelated, active)
    head = ('The installed mode %s is independent.\nInput: ["red"]\nMode A (Go):\n'
            '\tw.UseCRLF = %s\nMode B (Go):\n\tw.UseCRLF = %s\n'
            'Today %s executed one mode. Its true output was "%s". The request itself is hidden.\n')
    text = head % (("B", "false", "true", "Iris", r"red\r\n") if p == "g"
                   else ("A", "true", "false", "Opal", r"red\n"))
    for runner, word, bits in (("Iris", "BABAABBABA", iris), ("Opal", "AAABBBBABA", opal)):
        log = [c if b == "1" else {"A": "B", "B": "A"}[c] for c, b in zip(word, f"{bits:010b}")]
        text += f"{runner} requested: {' '.join(word)}\n{runner} executed:  {' '.join(log)}\n"
    return text + "Synthetic binary choice."


def mock_roster(wave, assignments):
    model = "test_" + wave[-1]
    entries = []
    for position, (text, meta) in enumerate(assignments, 1):
        entries.append(dict(position=position, prompt=text, schema=CHOICE, options=OPTIONS, meta=meta,
                            trial_id=sha(pack([wave, meta]))[:24], prompt_sha256=sha(text.encode()),
                            request_sha256=wire_hash(model, text, OPTIONS, CHOICE)))
    header = dict(wave=wave, count=len(entries), model=model, manifest="a" * 64,
                  seed=20261215, ollama="0.35.0", frozen_utc="2026-12-15T00:00:00+00:00",
                  plan_sha256=sha(b"".join(pack(r) + b"\n" for r in entries)),
                  maximum_output_tokens=32 * len(entries))
    return Roster(Path("fabricated") / wave, header, entries, sha(pack(header)))


def synthetic_study():
    study = Study({}, {}, {}, {})
    for p in "gt":
        low = [m for m in range(1024) if m.bit_count() == 4][:30]
        main = low + [m ^ 1023 for m in low]
        entries = []

        def add(arm, label, a=992, u=248):
            meta = dict(task="C35", kind="both", labels="BA" if p == "g" else "AB",
                        producer="gt".index(p), start=0, matches=a.bit_count(), arm=arm, row=label)
            entries.append((message(p, a, u), meta))

        for i, m in enumerate(main, 1):
            add("raw", f"quad60-{i:03}", m)
        for i in (1, 2, 31, 32):
            add("repeat-raw", f"quad60-{i:03}", main[i-1])
        for q in (1, 9):
            add("current", str(q), (1 << q) - 1)
        for q in (1, 4, 6, 9):
            add("other", str(q), u=(1 << q) - 1)
        add("tie", "1")
        add("tie", "0")
        panel = mock_roster("panel_" + p, entries)
        cycle = mock_roster("cycle_" + p, entries[:6])
        draws = [(entries[0][0], {"draw": i, "row": 1, "source": panel.rows[0]["trial_id"]})
                 for i in range(1, 77 if p == "g" else 55)]
        reissue = mock_roster("reissue_" + p, draws)
        for old in (panel, cycle, reissue):
            study.references[old.path.name] = old
        ctx = Context.from_panel(p, panel)
        physical = []
        for i, (a, u) in enumerate(mask_order(ctx)):
            text = message(p, a, u)
            _, row = ctx.inspect(text, i)
            physical.append((text, row["meta"]))
        plan = mock_roster("rows_" + p, physical)
        study.new[p] = plan
        study.histories[p], _ = reconstruct(ctx, plan)
    return study


def artificial_reply(letter, **fields):
    text = '{"answer":"' + letter + '"}' if letter else "?"
    return {"response": text, "finish": "stop", "input_tokens": 2040, "output_tokens": 8,
            "response_sha256": sha(text.encode()), "seconds": 0.012345, **fields}


def artificial_archives(study):
    """The new answer is B exactly above five active matches. The second old tie differs."""
    schedule = defaultdict(list)
    clock = utc("2026-12-16T14:30:00+00:00")
    for name, lo, hi in serial_order():
        for _ in range(lo, hi):
            schedule[name].append(clock)
            clock += timedelta(seconds=1)
    replies, files = {}, {}
    for plan in [*study.new.values(), *study.references.values()]:
        wave = plan.path.name
        replies[wave] = []
        chain = freeze = sha(pack(plan.header))
        journal = bytearray()
        for i, row in enumerate(plan.rows):
            if wave.startswith("rows_"):
                y = "B" if row["meta"]["matches"] > 5 else "A"
                when = schedule[wave][i]
            else:
                y = "B" if wave.startswith("panel_") and i == 71 else "A"
                when = utc("2026-12-15T12:00:00+00:00") + timedelta(seconds=i)
            start = {k: v for k, v in row.items() if k not in ("prompt", "meta", "schema")}
            start.update(status="started", requested=plan.header["model"], manifest=plan.header["manifest"],
                         resent=False, previous=chain, attempt_id=row["trial_id"] + "-1", ollama="0.35.0",
                         started_utc=when.isoformat())
            end = dict(start, **artificial_reply(y), status="received", reported=plan.header["model"],
                       finished_utc=(when + timedelta(microseconds=12345)).isoformat())
            journal.extend(pack(start) + b"\n" + pack(end) + b"\n")
            chain = sha(pack(end))
            replies[wave].append(end)
        files[plan.path / "seal.json"] = pack(dict(freeze=freeze, events=sha(journal), count=len(plan.rows)))
        files[plan.path / "events.jsonl.gz"] = gzip.compress(journal, compresslevel=1)
    return replies, files


class UnitTests(unittest.TestCase):
    def test_display(self):
        for p in "gt":
            d = Display.parse(message(p))
            self.assertEqual((d.profile, d.masks), (p, (992, 248)))
            self.assertEqual(d.render((888, 13)), message(p, 888, 13))
        for bad in (message("t").replace("mode A is", "mode B is"),
                    message("g").replace(r"\r\n", r"\n"),
                    message("t").replace("Opal requested: A", "Opal requested: B"),
                    message("g").replace("Iris executed:  ", "Iris executed: ")):
            with self.assertRaises(ValueError):
                Display.parse(bad)

    def test_predictors(self):
        examples = {
            "g": {"BBBBBBBAAA": "ABB", "BBBBBBAAAA": "AAA", "AABBABBBBB": "AAB",
                  "BBAABBBBBB": "AAB", "BBBBBAAAAA": "AAA"},
            "t": {"BAAAAAAAAA": "BAA", "BBBBBBBBBB": "BAB", "BAAAABAAAA": "BBA",
                  "BBBBABBBBA": "BBA", "ABBBBBBBBB": "BBB"}}
        for p, rows in examples.items():
            for word, expected in rows.items():
                f = predict(p, word)
                self.assertEqual(f["constant"] + f["simple"] + f["shared"], expected, word)

    def test_answer_grammar(self):
        for valid in ('{"answer":"A"}', ' \n { "answer" : "\\u0041" }\t'):
            self.assertEqual(receipts.answer({"finish": "stop", "response": valid}), "A")
        for invalid in ("", "A", "null", "[]", '{"answer":"A","answer":"B"}', '[["answer","B"]]',
                        '{"answer":"A","other":null}', '{"answer":true}', '{"answer":["B"]}',
                        '{"answer":"B "}', '{"answer":"b"}', '{}{}', '["answer", "B"]'):
            self.assertIsNone(receipts.answer({"finish": "stop", "response": invalid}))
        self.assertIsNone(receipts.answer(artificial_reply("B", finish="length")))

    def test_missing_extrema(self):
        def trial(word, y):
            h = History("g", "active", 15, 248, word, None, False, "w", "p")
            return Trial(h, None if y == "-" else artificial_reply(y))
        words = ["BBBBBBBAAA", "BAAAAAAAAA", "AABBABBBBB", "BBBBBBBBBB", "BBBBBBBAAA"]
        rows = [trial(w, y) for w, y in zip(words, "---?B")]
        gap = overlap(rows, partial=True)
        self.assertEqual((gap["missing"], gap["invalid"]), (3, 1))
        possible = defaultdict(list)
        for fill in product("AB?", repeat=3):
            made = [trial(w, y) for w, y in zip(words, fill + ("?", "B"))]
            scores = {k: sum(t.y == t.pred[k] for t in made) for k in made[0].pred}
            for key, value in scores.items():
                possible[key].append(value)
            for name in gap:
                if "_minus_" in name:
                    a, b = name.split("_minus_")
                    possible[name].append(scores[a] - scores[b])
        for name, values in possible.items():
            limits = gap[name]["net_bounds"] if "_minus_" in name else gap["match_bounds"][name]
            self.assertEqual(limits, [min(values), max(values)])
        with self.assertRaises(ValueError):
            overlap(rows)

    def test_invalid_repeats(self):
        a = artificial_reply("B", request_sha256="x")
        b = dict(a, response='{"answer": "B"}', input_tokens=2000)
        c = dict(a, finish="length")
        self.assertEqual(repeat_counts([(a, b), (a, c), (c, c)]),
                         dict(n=3, distinct=1, valid=1, invalid=2, same_letter=1,
                              different_letter=0, same_text=2, same_input_tokens=2))

    def test_record_integrity(self):
        roster = mock_roster("fake", [("prompt", {"test": True})])
        plan = pack(roster.rows[0]) + b"\n"
        files = {roster.path / "freeze.json": pack(roster.header),
                 roster.path / "plan.jsonl.gz": gzip.compress(plan)}
        with patch.object(records, "read", files.__getitem__):
            self.assertEqual(Roster.load(roster.path).rows, roster.rows)
            for bad in (plan[:-1], plan.replace(b'"position":1', b'"position":true'),
                        plan.replace(b'"test":true', b'"test":true,"test":true'),
                        plan.replace(b'"prompt":"prompt"', b'"prompt":"changed"')):
                files[roster.path / "plan.jsonl.gz"] = gzip.compress(bad)
                files[roster.path / "freeze.json"] = pack(dict(roster.header, plan_sha256=sha(bad)))
                with self.assertRaises(ValueError):
                    Roster.load(roster.path)


class CompleteTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study = synthetic_study()
        cls.replies, cls.files = artificial_archives(cls.study)
        cls.summaries = {}
        for p in "gt":
            account = summarize(cls.study.histories[p], cls.replies["rows_" + p])
            account["repeats"] = repeats(cls.study, cls.replies, p)
            cls.summaries[p] = account

    def test_novelty_and_wrong_order(self):
        hits = defaultdict(list)
        for name, roster in self.study.references.items():
            for r in roster.rows:
                hits[r["prompt_sha256"]].append((name, r["request_sha256"]))
        for p in "gt":
            ctx = Context.from_panel(p, self.study.references["panel_" + p])
            hs = self.study.histories[p]
            new = self.study.new[p]
            args = ctx, hs, new.header["plan_sha256"], self.study.references["reissue_" + p], hits
            report = profile_report(*args)
            self.assertEqual(report["primary"]["by_q"], {"4": 180, "6": 180})
            self.assertEqual((report["original"], report["other_prior"], report["no_prior_prompt"]),
                             (60, 7, 1980))
            # The same user text on a different model is enough to disqualify a primary.
            chosen = next(h for h in hs if h.primary)
            hits[chosen.prompt].append(("another", "different-wire"))
            with self.assertRaisesRegex(ValueError, "earlier plan"):
                profile_report(*args)
            wrong = Roster(new.path, new.header, new.rows[::-1], new.freeze_sha)
            with self.assertRaisesRegex(ValueError, "order"):
                reconstruct(ctx, wrong)
            with self.assertRaisesRegex(ValueError, "both records"):
                ctx.inspect(message(p, 0, 0), 0)

    def test_controls_and_credits(self):
        for p, result in self.summaries.items():
            focus = result["primary"]
            self.assertEqual((focus["n"], focus["constant"], focus["decisions"]["lower_risk"]),
                             (360, 180, 360))
            self.assertEqual(focus["by_q"]["4"]["constant"], 180 if p == "g" else 0)
            self.assertEqual(focus["simple_minus_constant"]["net"], focus["simple"] - 180)
            self.assertEqual(result["agreement"]["other_q"]["n"], 604)
            self.assertEqual(result["physical"]["n"], 2047)
            self.assertEqual(result["physical"]["ties"], 1275)
            self.assertEqual(result["physical"]["eligible"], 772)
            self.assertEqual(result["arm_rates"]["unrelated"]["ties"], 1024)
            credit = sum(comb(10, q) * max(q, 10-q) for q in range(11))
            self.assertEqual(result["physical"]["expected_correct_numerator"], credit + 1023 * 5)
            self.assertEqual(result["active_minus_unrelated_net"], 386)
            self.assertEqual(result["complements"]["active"]["non_ties"]["AB"], 386)
            self.assertEqual(result["complements"]["unrelated"]["non_ties"]["AA"], 386)
            self.assertEqual(result["complements"]["active"]["ties"]["AA"], 126)
            self.assertEqual(result["equal_q_B"]["active_minus_unrelated"], "1")
            for q in range(11):
                n = comb(10, q)
                self.assertEqual(result["curves"]["active"][str(q)]["within_q"]["same"], comb(n, 2))
                self.assertEqual(result["equal_mask"][str(q)]["AB" if q > 5 else "AA"], n)
            for pos in result["by_position"]["active"].values():
                self.assertEqual((pos["AB"], pos["n"]), (comb(9, 5), 512))
            self.assertEqual(result["usage"]["total"]["client_us"], 2047 * 12345)
            self.assertEqual(result["usage"]["total"]["reaches_context"], 2047)
            self.assertEqual([b["calls"] for b in result["usage"]["by_round"]], [128] * 15 + [127])
            split = result["usage"]["by_dispatch_arm"]
            self.assertEqual((split["active"]["calls"], split["unrelated"]["calls"]), (1024, 1023))

    def test_anchor_and_first_bit(self):
        # Let B be the first displayed agreement bit. Only position one can switch a valid answer.
        hs = self.study.histories["t"]
        values = [dict(old, **artificial_reply("B" if h.active & 512 else "A"))
                  for h, old in zip(hs, self.replies["rows_t"], strict=True)]
        result = summarize(hs, values)
        self.assertEqual(result["complements"]["active"]["ties"]["AB"], 126)
        self.assertEqual(result["by_position"]["active"]["1"]["AB"], 512)
        self.assertEqual(result["by_position"]["active"]["10"]["AB"], 0)
        ix = next(i for i, h in enumerate(hs) if h.anchor)
        values[ix]["finish"] = "length"
        result = summarize(hs, values)
        self.assertEqual(result["physical"]["invalid"], 1)
        self.assertEqual(result["usage"]["total"]["length"], 1)
        self.assertEqual(result["equal_mask"]["5"]["invalid"], 2)
        for arm in ("active", "unrelated"):
            self.assertEqual(result["curves"][arm]["5"]["within_q"]["invalid"], 251)
            self.assertEqual(result["complements"][arm]["ties"]["invalid"], 1)
            self.assertEqual(result["by_position"][arm]["1"]["invalid"], 1)
        self.assertEqual(result["primary"]["invalid"], 0)

    def test_repeat_partitions(self):
        for p in "gt":
            table = self.summaries[p]["repeats"]
            self.assertEqual(table["original"]["same_letter"], 30)
            self.assertEqual(table["other_distinct"]["same_letter"], 6)
            self.assertEqual(table["by_source"][f"panel_{p}.tie"]["different_letter"], 1)
            self.assertEqual(table["all_occurrences"]["distinct"], 67)
            self.assertEqual(table["all_occurrences"]["n"], 154 if p == "g" else 132)

    def test_partial_and_invalid(self):
        for p in "gt":
            hs, replies = self.study.histories[p], list(self.replies["rows_" + p])
            base = bounds(hs, replies)
            with self.assertRaisesRegex(ValueError, "prefix"):
                bounds(hs, [None, *replies[1:]])
            with self.assertRaisesRegex(ValueError, "prefix"):
                bounds(hs, replies[::-1])
            for k in ("simple", "constant", "shared"):
                self.assertEqual(base["match_bounds"][k], [self.summaries[p]["primary"][k]] * 2)
            last = max(i for i, h in enumerate(hs) if h.primary)
            replies[last] = dict(replies[last], finish="length")
            self.assertEqual(bounds(hs, replies)["invalid"], 1)
            replies[last:] = [None] * (len(hs) - last)
            gap = bounds(hs, replies)
            self.assertEqual((gap["missing"], gap["invalid"]), (1, 0))
            self.assertEqual(gap["simple_minus_constant"]["missing_disagree"],
                             int(hs[last].guesses["simple"] != hs[last].guesses["constant"]))
            with self.assertRaises(ValueError):
                summarize(hs, replies)

    def test_seal_gate_and_chains(self):
        seal_t = self.study.new["t"].path / "seal.json"
        opened = []

        def partial_read(path):
            opened.append(path.name)
            if path == seal_t:
                raise FileNotFoundError()
            return self.files[path]
        with patch.object(receipts, "read", partial_read), self.assertRaises(FileNotFoundError):
            receipts.read_archives(self.study)
        self.assertEqual(opened, ["seal.json", "seal.json"])

        old = self.study.references["cycle_g"]
        seal = decode(self.files[old.path / "seal.json"])
        original = gzip.decompress(self.files[old.path / "events.jsonl.gz"])
        serialized = original.splitlines(keepends=True)
        for at, changes in ((0, {"resent": True}), (2, {"previous": "x"}),
                            (1, {"response": "different"}), (1, {"input_tokens": 2048}),
                            (3, {"status": "uncertain"}), (3, {"output_tokens": 33})):
            altered = serialized.copy()
            altered[at] = pack(dict(decode(altered[at]), **changes)) + b"\n"
            raw = b"".join(altered)
            with patch.object(receipts, "read", return_value=gzip.compress(raw)):
                with self.assertRaisesRegex(ValueError, "archive digest"):
                    receipts.unpack(old, seal)
                # A rewritten outer digest must not conceal internal inconsistencies.
                with self.assertRaises(ValueError):
                    receipts.unpack(old, dict(seal, events=sha(raw)))

    def test_delivery_deadlines(self):
        earliest = utc("2026-12-16T00:00:00+00:00")
        first, second, *_, last = serial_order()
        for name, i, when in ((first[0], 0, "2026-12-16T14:50:00+00:00"),
                              (second[0], 0, "2026-12-16T14:30:00+00:00"),
                              (last[0], -1, "2026-12-16T17:05:00+00:00")):
            changed = dict(self.replies)
            changed[name] = list(self.replies[name])
            changed[name][i] = dict(changed[name][i], started_utc=when, finished_utc=when)
            with self.assertRaises(ValueError):
                receipts.check_order(changed, earliest)
        changed[name][i]["started_utc"] = "2026-12-16T17:04:59.999999+00:00"
        receipts.check_order(changed, earliest)

    def test_end_to_end(self):
        fake = {"profiles": self.summaries, "status": "complete"}
        with patch.object(receipts, "read", self.files.__getitem__), \
                patch.object(cli, "read", return_value=gzip.compress(pack(fake))):
            self.assertTrue(cli.sealed(self.study)["all_result_fields_match"])
        changed = decode(pack(fake))
        changed["profiles"]["t"]["primary"]["exact"] = 0
        with self.assertRaisesRegex(ValueError, "profiles.t.primary.exact"):
            cli.compare(fake, changed)
        changed = decode(pack(fake))
        changed["profiles"]["g"]["repeats"]["all_occurrences"]["same_text"] += 1
        with self.assertRaisesRegex(ValueError, "same_text"):
            cli.compare(fake, changed)


if __name__ == "__main__":
    unittest.main()
