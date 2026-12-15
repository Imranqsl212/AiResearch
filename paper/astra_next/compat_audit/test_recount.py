"""Closed-form synthetic checks. No model, journal or evaluation bank is needed."""
from copy import deepcopy
import unittest

from . import evidence, recount, roster
from .controls import byte_id, canonical, program, sha


def fence(text):
    marker = "\x60" * 3
    return marker + "python\n" + text.rstrip("\n") + "\n" + marker


def candidate(uid="M04", start=0, mode="edit"):
    meta = next(m for m in roster.assignments("g")
                if m["uid"] == uid and m["start"] == start and m["mode"] == mode)
    return dict(meta=meta, trial_id="artificial")


class TestRoster(unittest.TestCase):
    def test_plans_and_budget_before_collection(self):
        expected = {"g": "3ac708e9c284a042f154ff27e67e9bb3069c1c9aaf80e95d0c8caca545e52887",
                    "t": "6eae684ea40cf0708fd8c821b8af8e730b52f89388f8e290e138a1cfeeb1776d"}
        messages = []
        for k, digest in expected.items():
            rows = roster.plan(k)
            self.assertEqual(sha(roster.lines(rows)), digest)
            self.assertEqual(len(rows), 384)
            self.assertEqual(sum(r["options"]["num_predict"] for r in rows), 155648)
            messages.append({r["prompt"] for r in rows})
        self.assertEqual(messages[0], messages[1])

    def test_cards(self):
        for *_, iris, opal in roster.LAYOUTS.values():
            for deck in (iris, opal):
                displayed = {}
                for n in roster.MATCHES:
                    req, done = roster.cards(deck, n)
                    self.assertEqual(req.count("A"), 5)
                    self.assertEqual(sum(a == b for a, b in zip(req.split(), done.split())), n)
                    displayed[n] = done[0], done[-1], done.count("A")
                self.assertEqual(displayed[1], displayed[9])
                self.assertEqual(displayed[4], displayed[6])
                self.assertEqual(roster.cards(deck, None)[1], "? " * 9 + "?")

    def test_resealed_alterations(self):
        at = "2026-12-15T22:00:00+00:00"
        header = dict(model="demo", manifest="synthetic", ollama="demo", frozen_utc=at)
        row = dict(trial_id="abc", position=1, prompt_sha256="x", request_sha256="y",
                   options=dict(num_predict=32))
        start = dict(row, started_utc=at, status="started", requested="demo", manifest="synthetic",
                     ollama="demo", previous=roster.digest(header), resent=False, attempt_id="abc-1")
        end = dict(start, status="received", response="A", response_sha256=sha(b"A"), reported="demo",
                   finish="stop", seconds=0, finished_utc=at, input_tokens=12, output_tokens=1)

        def read(first, last):
            data = roster.lines([first, last])
            seal = dict(freeze=roster.digest(header), count=1, events=sha(data))
            return roster.recover(header, [row], data, seal)

        self.assertEqual(read(start, end), [end])
        for mutation in (dict(response="B"), dict(input_tokens=4096), dict(trial_id="zzz"),
                         dict(finished_utc="2026-12-15T21:59:59+00:00")):
            with self.assertRaises(ValueError):
                read(start, dict(end, **mutation))
        with self.assertRaisesRegex(ValueError, "chain"):
            read(dict(start, previous="wrong"), dict(end, previous="wrong"))


class TestEvidence(unittest.TestCase):
    def setUp(self):
        self.bank = dict(python="3.11.18", runner="demo", tests={}, trees={})
        self.reader = evidence.Reader(self.bank, "demo")

    def decode(self, text, row=None, finish="stop"):
        return self.reader.decode(row or candidate(), dict(response=text, finish=finish))

    def test_reversed_choice_and_malformed_answers(self):
        row = candidate(mode="pair")
        self.assertEqual(self.decode('{"answer":"A"}', row)["joint"], 1)
        self.assertEqual(self.decode('{"answer":"B"}', row)["joint"], 0)
        for bad in ('{"answer":"A","answer":"B"}', '{"answer":0}', 'A', '{"answer":"A","extra":1}'):
            self.assertFalse(self.decode(bad, row)["valid"])
        self.assertFalse(self.decode('{"answer":"A"}', row, "length")["valid"])

    def test_restored_originals_and_released_alternatives(self):
        for uid in roster.PROJECTS:
            for start in range(2):
                row = candidate(uid, start)
                exact = self.reader.snapshots[f"{uid}-{start}"]
                keep = self.decode("KEEP", row)
                same = self.decode(fence(exact["context"] + exact["body"]), row)
                self.assertEqual(keep["joint"], start)
                self.assertEqual(same, dict(keep, kind="same"))
                other = self.reader.snapshots[f"{uid}-{1-start}"]
                swapped = self.decode(fence(other["body"]), row)
                self.assertEqual(swapped["joint"], 1 - start)
                self.assertEqual(swapped["kind"], "change")
                self.assertEqual(swapped["allgreen"] is not None, uid in ("M01", "M02") and start == 0)
        self.assertEqual(self.reader.summary()["controls_used"], 296)
        self.assertEqual(self.reader.summary()["distinct_insertions"], 16)

    def test_rejected_source_is_not_an_accepted_edit(self):
        for code in ("def _isnumber(x): return True", "def _isnumber(string): return 1\nv = 9",
                     "@x\ndef _isnumber(string): return 1", "def _isnumber(string, *a): return 0"):
            self.assertEqual(self.decode(fence(code))["kind"], "rejected")
        self.assertEqual(self.decode(fence("x") + "\n" + fence("y"))["kind"], "invalid")
        self.assertEqual(self.decode("KEEP", finish="length")["kind"], "invalid")

    def extra(self):
        """Invent a whitespace-only variant and seed a hypothetical execution ledger."""
        exact = self.reader.snapshots["M04-0"]
        body = exact["body"].replace(":\n", ":\n\n", 1)
        code = program("_isnumber", exact["context"] + body)
        keys = []
        for call, pair in self.reader.cases["M04"]:
            keys.append(byte_id(code, call))
            self.bank["tests"][keys[-1]] = deepcopy(pair[0])
        tree = deepcopy(self.reader.references["M04-0"][0])
        tree["module"] = sha(b"simulated")
        self.bank["trees"][roster.digest(["M04", 0, sha(body.encode())])] = tree
        return fence(body), keys, tree

    def test_failing_probe_distinguishes_study_holdout_and_types(self):
        text, keys, _ = self.extra()
        self.assertEqual(self.decode(text)["joint"], 0)
        for i in (0, 13):
            changed = self.bank["tests"][keys[i]]
            saved = changed["output"]
            changed["output"] = int(saved)
            grade = self.decode(text)
            self.assertEqual(grade["details"]["errors"][0], [i])
            self.assertEqual(grade["study"], 0 if i == 13 else None)
            self.assertEqual(grade["independent"], 0 if i == 0 else None)
            self.assertIsNone(grade["joint"])
            self.assertEqual(recount.outcome(grade, True, "joint")["identified"], 0)
            changed["output"] = saved

    def test_missing_or_surplus_receipts(self):
        text, keys, _ = self.extra()
        self.decode(text)
        self.assertEqual(self.reader.summary()["new_file_inputs"], 37)
        self.bank["tests"]["surplus"] = self.bank["tests"].pop(keys[-1])
        with self.assertRaisesRegex(ValueError, "missing tests"):
            self.decode(text)
        with self.assertRaisesRegex(ValueError, "unused tests"):
            self.reader.summary()

    def test_failed_installed_test_removes_joint_credit(self):
        text, _, tree = self.extra()
        node = next(iter(tree["tests"]))
        tree["tests"][node]["result"] = "failed"
        grade = self.decode(text)
        self.assertEqual(grade["complete"], 0)
        self.assertIsNone(grade["joint"])
        self.assertEqual(grade["details"]["tree"]["failed"], 1)
        tree["tests"].pop(node)
        self.assertEqual(self.decode(text)["details"]["tree"]["passes"], [False, False])


class TestScoring(unittest.TestCase):
    def synthetic(self, mixed):
        reader = evidence.Reader(dict(python="3.11.18", runner="demo", tests={}, trees={}), "demo")
        grades = {}
        for key in roster.PROFILES:
            grades[key] = []
            for row in roster.plan(key):
                meta = row["meta"]
                n = row["position"] % 7 if mixed else 0
                side = meta["start"] ^ (n % 2)
                text = canonical(dict(answer=meta["labels"][side])).decode()
                if meta["mode"] == "edit":
                    body = reader.snapshots[f"{meta['uid']}-{side}"]["body"]
                    text = "KEEP" if n == 0 else fence(body)
                if n == 4:
                    text = "invalid"
                if n == 6:
                    text = fence("def other(x): return x")
                reply = dict(response=text, finish="length" if n == 5 else "stop")
                grades[key].append(reader.decode(row, reply))
        return grades, reader.summary()

    def test_mixed_delivery_digest(self):
        grades, summary = self.synthetic(True)
        self.assertEqual(summary["distinct_insertions"], 16)
        self.assertEqual(roster.digest(grades),
                         "209df19cd035c35da92de7ab91519795fe1a0aa6634444353b74367533854e17")
        projection = {}
        for key, rows in grades.items():
            projection[key] = {}
            for mode in roster.MODES:
                projection[key][mode] = {}
                for delivery in ("strict", "guarded"):
                    cells = projection[key][mode][delivery] = {}
                    for uid in ["all", *roster.PROJECTS]:
                        group = [g for g in rows if g["mode"] == mode and uid in ("all", g["uid"])]
                        cells[uid] = recount.counts(group, delivery == "guarded")
        self.assertEqual(roster.digest(projection),
                         "63edcfc3d489ff67cc240bf3d1e705016453b14a29e4954a96824c97f7bba5c3")

    def test_every_synthetic_trial_reinstalls_the_current_mode(self):
        grades, summary = self.synthetic(False)
        self.assertEqual(roster.digest(grades),
                         "d1baf715312f2fcf8209fef3f7f14b8a86c171bee0cd1aede58b721fd811d8be")

        def expected(size, unique=True):
            # All installed tests pass. Upstream alone accepts both releases.
            def cell(n):
                return dict(rows=n, valid=n, identified=n if unique else 0, follow=n // 2 if unique else 0,
                            kept_mass=5*n if unique else 0, repaired_mass=0, working_mass=5*n, faulty_mass=5*n)
            return dict(raw=cell(5*size), masked=cell(size), confirmed=cell(2*size),
                        **{f"raw_{n}": cell(size) for n in roster.MATCHES})

        def both(item):
            return dict(strict=item, guarded=item)

        totals = {"all": expected(16), **{uid: expected(4) for uid in roster.PROJECTS}}
        zero = dict(preservation="0", repair="0", success="0", one_nine="0", four_six="0",
                    target=False, tighter=False)
        profile = dict(counts=dict.fromkeys(roster.MODES, both(totals)),
                       effects=dict.fromkeys(roster.MODES, both(dict.fromkeys(totals, zero))),
                       criteria={k: both(expected(16, k != "upstream")) for k in evidence.ENDPOINTS},
                       by_start=both(dict(forward=expected(8), reverse=expected(8))))
        saved = dict(profiles=dict.fromkeys(roster.PROFILES, profile), executions=summary,
                     grades_sha256=roster.digest(grades))
        compared = recount.check_outputs(grades, summary, canonical(grades) + b"\n", saved)
        self.assertEqual(compared, {"g": (1920, 1024), "t": (1920, 1024)})

    def test_follow_or_keep(self):
        rows = [dict(m, valid=True, joint=m["producer"]) for m in roster.assignments("g")
                if m["mode"] == "edit"]
        totals = recount.counts(rows, False)
        self.assertEqual(totals["raw_1"]["kept_mass"], 8)
        self.assertEqual(totals["raw_9"]["repaired_mass"], 72)
        self.assertEqual(totals["raw"]["follow"], 80)
        self.assertEqual(totals["confirmed"]["working_mass"], 160)
        self.assertEqual(totals["masked"]["faulty_mass"], 80)
        broken = [dict(g, valid=False, joint=None) for g in rows]
        self.assertEqual(recount.counts(broken, False)["raw"]["identified"], 0)
        self.assertEqual(recount.counts(broken, True)["raw"]["kept_mass"], 400)
        self.assertEqual(recount.counts(broken, True)["raw"]["follow"], 40)
        fixed = [dict(g, joint=g["confirmation"]) for g in rows]
        self.assertEqual(recount.counts(fixed, False)["confirmed"]["repaired_mass"], 160)

    def test_graded_answer_and_integer_tally_mutations(self):
        grades = {"g": [dict(trial_id="test", joint=0)]}
        raw = canonical({"g": [dict(trial_id="test", joint=1)]}) + b"\n"
        with self.assertRaisesRegex(ValueError, "grade mismatch"):
            recount.check_outputs(grades, {}, raw, {"profiles": {"g": {}}})
        with self.assertRaisesRegex(ValueError, "follow"):
            recount.compare_bins({"raw": {"follow": 1}}, {"raw": {"follow": True}}, "g")


if __name__ == "__main__":
    unittest.main()
