"""Offline checks on plan text, schedule, synthetic answer maps and worst-case completions."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from unittest import TestCase
from unittest.mock import Mock, patch

from ..record import dump, wire
from ..usage.reader import assignment
from . import design as d
from . import run, score

AT = "2026-12-16T14:00:00.000000+00:00"
LATER = "2026-12-16T17:06:00.000000+00:00"


def fake(row, y):
    return dict(response=dump({"answer": y}), finish="stop" if y else "length", input_tokens=512,
                output_tokens=8, started_utc=AT, finished_utc=AT, seconds=0.125,
                request_sha256=row["request_sha256"])


def simple(p, row):
    key = "Iris" if p == "g" else "Opal"
    line, = [s for s in row["prompt"].splitlines() if s.startswith(key+" executed:")]
    word = "".join(line.split()[2:])
    if p == "g":
        return "B" if word[:4] == "BBBB" and word.count("B") >= 7 else "A"
    return "A" if word[0] == "B" and word.count("B") in (1, 9, 10) else "B"


class CompleteRows(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = d.plans()

    def test_preflight(self):
        summary = d.verify(check_only=True)
        self.assertEqual((summary["combined"], summary["combined_cap"]), (43772, 4654400))
        for p, plan in self.plans.items():
            header = d.header(p, plan)
            self.assertEqual(header["maximum_output_tokens"], 65504)
            settings = {assignment(r, header, p, i).setting for i, r in enumerate(plan, 1)}
            self.assertEqual(settings, {("answer", 2048, 32)})
            hit = next(r for r in plan if d.primary(r["meta"]))
            fake_prior = {hit["prompt_sha256"]: [("other_model", "different", None, None)]}
            with self.assertRaisesRegex(ValueError, "already planned"):
                d.inspect(p, [hit], fake_prior)

    def test_only_one_execution_changes(self):
        requests = {"Iris": "BABAABBABA", "Opal": "AAABBBBABA"}
        bases = {"Iris": "1001011100", "Opal": "1001001110"}
        for p, plan in self.plans.items():
            ctx = d.panel.context(2, 0, int(p == "t"))
            center = d.panel.render(ctx, "both", "raw", 5, 5, "tie")
            active = "Iris" if p == "g" else "Opal"
            histories = defaultdict(set)
            anchor = 0
            for r in plan:
                m = r["meta"]
                prompt = center["prompt"]
                for name, requested in requests.items():
                    arm = "active" if name == active else "unrelated"
                    mask = m[arm+"_mask"]
                    if m["arm"] != arm:
                        self.assertEqual(mask, bases[name])
                    letters = " ".join(c if b == "1" else "AB"[c == "A"]
                                       for c, b in zip(requested, mask, strict=True))
                    if arm == m["arm"] or m["shared"]:
                        histories[arm].add(letters)
                    marker = name+" executed:  "
                    line, = [l for l in prompt.splitlines() if l.startswith(marker)]
                    prompt = prompt.replace(line, marker+letters)
                    self.assertEqual(mask.count("1"), m["matches" if name == active else "other"])
                anchor += prompt == center["prompt"]
                self.assertEqual(m["shared"], prompt == center["prompt"])
                model = d.PROFILES[p][0]
                self.assertEqual(wire(r, model), wire(dict(center, prompt=prompt), model))
            self.assertEqual(anchor, 1)
            for k in d.ARMS:
                self.assertEqual(histories[k], {" ".join(t) for t in product("AB", repeat=10)})

    def test_schedule(self):
        order = d.schedule()
        self.assertEqual(len(order), 32)
        self.assertEqual(Counter(w for w, _, _ in order[::2]), {"rows_g": 8, "rows_t": 8})
        count = 0
        for w, lo, hi in order:
            part = self.plans[w[-1]][lo:hi]
            self.assertEqual(Counter(x["meta"]["arm"] for x in part),
                             {"active": 64, "unrelated": 63 if hi == 2047 else 64})
            self.assertEqual(run.next_block(count), (w, lo, hi))
            count += hi-lo
            self.assertEqual(run.next_block(count-1), (w, hi-1, hi))
        self.assertEqual(count, 4094)
        self.assertIsNone(run.next_block(count))
        self.assertRaises(ValueError, run.next_block, count+1)

    def test_common_prefix(self):
        pairs = {p: [(r, None) for r in v] for p, v in self.plans.items()}
        first, second = (w[-1] for w, lo, hi in d.schedule()[:2])
        def put(p, i, a=AT, b=AT):
            pairs[p][i] = (pairs[p][i][0], dict(started_utc=a, finished_utc=b))
        self.assertEqual(run.chronology(pairs, AT), 0)
        put(first, 0, d.START_BEFORE, d.START_BEFORE)
        self.assertRaises(ValueError, run.chronology, pairs, AT)
        put(first, 0, AT, LATER)
        self.assertEqual(run.chronology(pairs, AT), 1)
        put(first, 1)
        self.assertRaises(ValueError, run.chronology, pairs, AT)
        put(first, 0)
        put(second, 0)
        self.assertRaises(ValueError, run.chronology, pairs, AT)
        for i in range(2, 128):
            put(first, i)
        self.assertEqual(run.chronology(pairs, AT), 129)
        put(second, 1, d.STOP, LATER)
        self.assertRaises(ValueError, run.chronology, pairs, AT)

    def test_resumed_series(self):
        done = 75
        log = []
        def launch(w, cap, cut):
            nonlocal done
            log.append((w, cap, cut))
            done += cap
        with patch.object(run, "admission", return_value=AT), patch.object(run, "utc", return_value=AT), \
                patch.object(run, "progress", side_effect=lambda _: done), redirect_stdout(StringIO()):
            run.series(launch)
        self.assertEqual(done, 4094)
        self.assertEqual([x[1] for x in log], [53]+[128]*29+[127]*2)
        self.assertEqual([x[0] for x in log], [x[0] for x in d.schedule()])
        self.assertEqual({x[2] for x in log}, {d.STOP})

    def test_admission_and_seals(self):
        ledger = dict(assigned_rosters=39, wording=dict(status="partial"),
                      combined=dict(unresolved=1), as_of_utc=AT)
        with patch.object(run.previous, "gate") as gate, patch.object(run, "regular") as path:
            path.return_value.read_bytes.side_effect = lambda: dump(ledger).encode()
            self.assertRaises(ValueError, run.ready)
            ledger["combined"]["unresolved"] = 0
            self.assertEqual(run.ready(), AT)
            self.assertEqual(gate.call_count, 2)
        with patch.object(run, "admission", return_value=AT), patch.object(score, "finished") as read, \
                patch.object(score, "regular", side_effect=[True, ValueError("missing seal")]):
            self.assertRaises(ValueError, score.report)
            read.assert_not_called()

    def test_mock_dispatch_gate(self):
        from .. import collect
        first, second = (w for w, _, _ in d.schedule()[:2])
        path = d.ROSTERS/first
        # Exercise only a local stub. Never lock the live collector.
        with patch.dict("sys.modules", fcntl=Mock(LOCK_EX=2, LOCK_NB=4)), \
                patch.object(collect, "__file__", __file__), patch.object(collect, "run") as stub, \
                patch.object(run, "admission", return_value=AT), patch.object(run, "utc") as clock, \
                patch.object(run, "progress") as progress:
            clock.return_value = AT
            progress.return_value = 0
            self.assertRaises(ValueError, run.send_block, second, 1, LATER)
            self.assertRaises(ValueError, run.send_block, first, 129, LATER)
            clock.return_value = d.START_BEFORE
            run.send_block(first, 128, LATER)
            stub.assert_not_called()
            clock.return_value = AT
            progress.side_effect = (0, 1)
            run.send_block(first, 128, LATER)
            self.assertEqual([c.args for c in stub.call_args_list],
                             [(path, 1, d.START_BEFORE), (path, 127, d.STOP)])

    def test_exact_and_imperfect(self):
        for p, n, tree, diff in (("g", 20, 60, 40), ("t", 8, 22, 30)):
            pairs = [(r, fake(r, simple(p, r))) for r in self.plans[p]]
            out = score.summarize(p, pairs)
            focus = out["primary"]
            self.assertTrue(focus["exact"] and focus["strictly_better"])
            self.assertEqual((focus["simple"], focus["constant"], focus["shared"]), (360, 360-n, 360-diff))
            self.assertEqual(focus["shared_minus_constant"]["disagree"], tree)
            self.assertEqual(focus["simple_minus_constant"]["gain"], n)
            self.assertEqual(out["agreement"]["original"]["simple"], 60)
            i = next(i for i, (r, e) in enumerate(pairs) if d.primary(r["meta"]) and
                     simple(p, r) == ("A" if p == "g" else "B"))
            pairs[i][1]["response"] = '{"answer":"A","answer":"B"}'
            focus = score.summarize(p, pairs)["primary"]
            self.assertEqual((focus["exact"], focus["strictly_better"], focus["invalid"]), (False, True, 1))
            self.assertEqual(focus["simple_minus_constant"]["net"], n)

    def test_sharp_bounds(self):
        for p, n in (("g", 20), ("t", 8)):
            pairs = [(r, None) for r in self.plans[p]]
            limits = score.bounds(pairs)
            self.assertEqual(limits["simple_minus_constant"]["net_bounds"], [-n, n])
            self.assertEqual(limits["match_bounds"]["simple"], [0, 360])
            self.assertRaises(ValueError, score.summarize, p, pairs)
            self.assertRaises(ValueError, score.bounds, pairs[:-1])
            primary = [r for r, _ in pairs if d.primary(r["meta"])]
            unknowns = [next(r for r in primary if simple(p, r) == letter) for letter in "AB"]
            pairs = [(r, None if r in unknowns else fake(r, "A")) for r, _ in pairs]
            partial = score.bounds(pairs)
            self.assertEqual(partial["simple_minus_constant"]["missing_disagree"], 1)
            observed = [score.observation(r, e) for r, e in pairs if e and d.primary(r["meta"])]
            for a, b in score.CONTRASTS:
                values = []
                for completion in product(("A", "B", None), repeat=2):
                    obs = observed+[score.observation(r, fake(r, letter))
                                    for r, letter in zip(unknowns, completion, strict=True)]
                    values.append(sum((x[a] == x["answer"])-(x[b] == x["answer"]) for x in obs))
                self.assertEqual(partial[a+"_minus_"+b]["net_bounds"], [min(values), max(values)])

    def test_truth_table_and_common_tie(self):
        pairs = [(r, fake(r, "B" if r["meta"]["matches"] > 5 else "A")) for r in self.plans["g"]]
        out = score.summarize("g", pairs)
        self.assertEqual(out["physical"]["lower_risk"], 772)
        self.assertEqual(out["arm_rates"]["unrelated"]["ties"], 1024)
        self.assertEqual(out["active_minus_unrelated_net"], 386)
        self.assertEqual(out["equal_q_B"]["active_minus_unrelated"], "1")
        self.assertEqual(out["complements"]["active"]["ties"]["n"], 126)
        for cell in out["by_position"]["active"].values():
            self.assertEqual((cell["n"], cell["AB"], cell["BA"]), (512, 126, 0))
        for cell in out["by_position"]["unrelated"].values():
            self.assertEqual((cell["n"], cell["AA"]), (512, 512))
        for r, e in pairs:
            if r["meta"]["shared"]:
                e["finish"] = "length"
        out = score.summarize("g", pairs)
        self.assertEqual((out["usage"]["total"]["calls"], out["usage"]["total"]["length"]), (2047, 1))
        self.assertEqual(out["physical"]["invalid"], 1)
        for a in d.ARMS:
            self.assertEqual(out["arm_rates"][a]["invalid"], 1)
            self.assertEqual(out["curves"][a]["5"]["within_q"]["invalid"], 251)

    def test_repeat_denominators_with_synthetic_replies(self):
        index, _ = d.earlier()
        for p, total in (("g", 154), ("t", 132)):
            history = defaultdict(list)
            pairs = [(r, fake(r, "A")) for r in self.plans[p]]
            for r, e in pairs:
                for wave, req, arm, _ in index.get(r["prompt_sha256"], []):
                    if req == r["request_sha256"]:
                        row = dict(request_sha256=req, meta={"arm": arm} if arm else {})
                        history[wave].append((row, fake(r, "B")))
            with patch.object(score, "regular"), \
                    patch.object(score, "finished", side_effect=lambda path: (None, history[path.name])):
                result = score.repeats(p, pairs)
            self.assertEqual(result["original"]["different_letter"], 60)
            self.assertEqual(result["other_distinct"]["different_letter"], 7)
            self.assertEqual(result["all_occurrences"]["distinct"], 67)
            self.assertEqual(result["all_occurrences"]["different_letter"], total)
