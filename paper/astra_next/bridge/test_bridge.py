"""Synthetic tests. No service and no received messages."""
from itertools import product
from unittest import TestCase

from .design import (ARMS, CELLS, KEYS, N, PROFILES, START_BEFORE, STOP, build,
                     question, quartets, rows, schedule)
from .score import chronology, compare, evaluate, program, summarize


def fake(answer, finish="stop"):
    return dict(response=answer, finish=finish)


class Texts(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q = quartets()
        cls.plan = {k: build("bridge_"+k, PROFILES[k][0], rows(k, cls.q)) for k in KEYS}

    def test_original(self):
        self.assertEqual(len(self.q), 76)
        for texts in self.q.values():
            for x, y in [("C1", "C9"), ("O1", "O9")]:
                self.assertEqual(sum(a != b for a, b in zip(texts[x], texts[y], strict=True)), 8)
                for t in (texts[x], texts[y]):
                    self.assertEqual(question(t, "KS_literal"), (t, None))
                    for vocab in ("KS", "AB"):
                        s, schema = question(t, vocab+"_schema")
                        self.assertEqual(question(t, vocab+"_json"), (s, None))
                        self.assertEqual(schema["required"], ["answer"])
                        self.assertEqual(s.rsplit("\n", 1)[0], t.rsplit("\n", 1)[0])

    def test_balanced(self):
        self.assertEqual(len(schedule()), 76)
        self.assertEqual(sum(w == "bridge_g" for i, w in schedule()[::2]), 19)
        for k in KEYS:
            self.assertEqual(len({r["request_sha256"] for r in self.plan[k]}), 1824)
            self.assertEqual(len({r["prompt_sha256"] for r in self.plan[k]}), 1216)
        for i in range(38):
            period = [r["meta"] for k in KEYS for r in self.plan[k][i*N:(i+1)*N]]
            self.assertEqual(len({(m["task"], m["history"]) for m in period}), 1)
            self.assertEqual({r["block"] for r in period}, {i})

    def test_retain(self):
        def hold(m):
            v = "KEEP" if m["arm"].startswith("KS") else m["start"]
            return fake(v if m["arm"].endswith("literal") else '{"answer":"'+v+'"}')
        data = [(r, hold(r["meta"])) for r in self.plan["t"]]
        result = evaluate(data)
        self.assertEqual(len(result["changes"]), 7)
        for v in result["arms"].values():
            s = v["all"]
            self.assertEqual([s[k] for k in ("kept", "valid", "correct", "both", "chosen_A")],
                             [304, 304, 76, 0, 152])
            self.assertEqual(s["contrast"]["signed"], 0)
            self.assertEqual(len(v["omit_history"]), 38)
        self.assertTrue(all(x["paired_programs"]["same"] == 304 for x in result["changes"].values()))
        with self.assertRaises(ValueError):
            evaluate(data+[data[-1]])

    def test_partial(self):
        result = evaluate([(r, None) for r in self.plan["g"]], True)
        for v in result["incomplete"].values():
            self.assertEqual(v["bounds"]["contrast"], [-152, 152])
            self.assertEqual((v["absent"], v["invalid"]), (304, 0))

    def test_timings(self):
        def stamp(event):
            return dict(started_utc=event, finished_utc=event)
        time = "2026-12-16T02:59:00+00:00"
        profiles = {k: [(r, stamp(time)) for r in self.plan[k]] for k in KEYS}
        self.assertEqual(chronology(profiles, time), 76)
        _, wave = schedule()[0]
        seq = profiles[wave[-1]]
        previous = seq[0]
        for error in (None, stamp(START_BEFORE), stamp(STOP)):
            seq[0] = (previous[0], error)
            with self.assertRaises(ValueError):
                chronology(profiles, time)
        seq[0] = previous
        with self.assertRaises(ValueError):
            chronology(profiles, START_BEFORE)


class Choices(TestCase):
    def test_strict(self):
        for mode in ("json", "schema"):
            self.assertEqual(program("KS_"+mode, "B", fake(' {"answer":"SWITCH"} ')), "A")
            for bad in ('{"answer":"A","answer":"B"}', 'A', '{"answer": "a"}', '{"answer":"A","p":1}'):
                self.assertIsNone(program("AB_"+mode, "B", fake(bad)))
        for v in ("a", "A.", "KEEP", "A B", ""):
            self.assertIsNone(program("AB_literal", "A", fake(v)))
        self.assertIsNone(program("KS_literal", "A", fake("KEEP", "length")))
        self.assertEqual(program("KS_literal", "A", fake("  SWITCH\n")), "B")

    def test_exact_bounds(self):
        k = ("toy", 1, "A", "B")
        for choices in product(("A", "B", None), repeat=4):
            d = {k: dict(zip(CELLS, choices))}
            obs = summarize(d)
            feasible = [[0, 1] if x is None else [int(x == "B")] for x in choices]
            vals = [b-a-d+c for a, b, c, d in product(*feasible)]
            self.assertEqual([obs["contrast"][f] for f in ("lo", "hi")], [min(vals), max(vals)])
        a = {k: dict(zip(CELLS, "ABBA"))}
        b = {k: dict(zip(CELLS, "BAAB"))}
        self.assertEqual(compare(a, b)["contrast"]["signed"], 4)
        self.assertEqual(compare(a, b)["paired_programs"]["different"], 4)


class Controller(TestCase):
    def test_resume(self):
        from unittest.mock import patch
        from . import run
        order = schedule()
        first = order[0][1]
        n = {"bridge_g": 0, "bridge_t": 0}
        n[first] = 2
        calls = []
        def run_fake(wave, size, cut):
            self.assertEqual(cut, STOP)
            calls.append((wave, size))
            n[wave] += size
        with patch.object(run, "verify"), patch.object(run, "predecessor_end"), \
                patch.object(run, "chronology", return_value=0), patch.object(run, "collect_prefix"), \
                patch.object(run, "utc", return_value="2026-12-16T05:30:00+00:00"), \
                patch.object(run, "closed", side_effect=n.__getitem__), patch("builtins.print"):
            run.series(run_fake)
            self.assertEqual(calls[0], (first, N-2))
            self.assertEqual([w for w, c in calls], [w for i, w in order])
            self.assertEqual(list(n.values()), [1824, 1824])
            n.update(bridge_g=0, bridge_t=0)
            calls.clear()
            run.series(run_fake)
            self.assertFalse(calls)
