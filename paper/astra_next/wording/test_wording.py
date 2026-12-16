"""Verify each instruction, response policy and balance on known surfaces."""
from collections import Counter
from itertools import product
from unittest import TestCase
from . import design as d
from .run import chronology
from .score import cube, effects, evaluate, pair, summarize


class Instructions(TestCase):
    def test_layout(self):
        a, b = d.rows("g"), d.rows("t")
        self.assertNotEqual(a, b)
        self.assertEqual({r["prompt"] for r in a}, {r["prompt"] for r in b})
        self.assertEqual(Counter(w for i, w in d.schedule()[::2]), {"wording_g": 5, "wording_t": 5})
        for rows in (a, b):
            self.assertEqual(len(rows), 320)
            for j in range(8):
                self.assertEqual(Counter(r["meta"]["arm"] for r in rows[j::8]), dict.fromkeys(d.CELLS, 5))
            for r in rows:
                m = r["meta"]
                u, s, y, code = m["uid"], m["start"], m["confirmation"], m["arm"]
                parent = d.ticket(u, s, y)
                prefix, order = r["prompt"].split("Implementation order. ")
                self.assertTrue(parent["prompt"].startswith(prefix))
                self.assertIsNone(r["schema"])
                self.assertEqual(r["options"], parent["options"])
                self.assertEqual(r["prompt"] == parent["prompt"], code == "000")
                expected = ("Required behavior: "+d.corpus()[u][0]["contracts"][y] if code[0] == "1"
                            else "Required mode: "+m["labels"][y]+".")
                self.assertEqual(order.splitlines()[0], expected)
                self.assertEqual("KEEP" in order, code[1] == "0")
                self.assertEqual("Default values may change" in order, code[2] == "1")

    def test_sequence(self):
        a = {p: [(r, None) for r in d.rows(p)] for p in "gt"}
        w = d.schedule()[0][1][-1]
        first = "2026-12-16T09:00:00+00:00"
        def settime(i, at):
            a[w][i] = (a[w][i][0], {"started_utc": at, "finished_utc": at})
        self.assertEqual(chronology(a, first), 0)
        settime(1, first)
        self.assertRaises(ValueError, chronology, a, first)
        settime(0, first)
        self.assertEqual(chronology(a, first), 2)
        settime(1, d.STOP)
        self.assertRaises(ValueError, chronology, a, first)
        settime(0, d.START_BEFORE)
        settime(1, d.START_BEFORE)
        self.assertRaises(ValueError, chronology, a, first)

    def test_guard(self):
        x = dict(start=0, confirmation=0, arm="111", joint=0, valid=True, kind="keep")
        out = evaluate(x)
        self.assertEqual((out["guarded"], out["strict"], out["kind"]), (1, 0, "prohibited_keep"))
        self.assertEqual(evaluate(dict(x, arm="101"))["strict"], 1)
        self.assertEqual(evaluate(dict(x, kind="change", joint=None))["guarded"], 0)
        self.assertIsNone(evaluate(None)["guarded"])

    def test_bounds(self):
        for a, b in product((None, 0, 1), repeat=2):
            x = pair([(a, b)])
            extent = [y-z for y, z in product((0, 1), repeat=2)
                      if b in (y, None) and a in (z, None)]
            self.assertEqual(x["net_bounds"], [min(extent), max(extent)])
        r = cube([dict.fromkeys(d.CELLS)], "strict")
        self.assertIsNone(r["interactions"])
        self.assertEqual(len(r["edges"]), 12)
        self.assertEqual(r["main"]["parameters"]["net_bounds"], [-4, 4])

    def test_contrasts(self):
        for cell in d.CELLS:
            counts = {c: int(c == cell) for c in d.CELLS}
            out = effects(counts)
            self.assertEqual(len(out), 7)
            self.assertEqual(out["xxx"], (-1)**cell.count("0"))
            self.assertEqual(out["xx0"]+out["xx1"], (-1)**cell[:2].count("0"))
        self.assertFalse(any(effects({c: c.count("0") for c in d.CELLS}).values()))

    def test_complete(self):
        items = {(u, s, y, c): dict(start=s, confirmation=y, arm=c, valid=True, kind="change",
                                     joint=(y if c == "111" else s))
                 for u, s, y, c in product(d.projects(), (0, 1), (0, 1), d.CELLS)}
        x = summarize(items)
        for k, n in (("release", 4), ("recursive", 2), ("ordinary", 14), ("all", 20),
                     ("U01", 2), ("omit_U01", 18)):
            for policy in ("guarded", "strict"):
                t = x[k]["repair"][policy]
                self.assertEqual(t["focus"]["gain"], n)
                self.assertEqual(t["interactions"]["xxx"], n)
                self.assertEqual(t["main"]["target"]["assigned"], 4*n)
                self.assertEqual(x[k]["preserve"][policy]["focus"]["both"], n)
