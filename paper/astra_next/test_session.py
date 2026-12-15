"""Model-free regression checks for the local experiment boundary."""
import json
from pathlib import Path
import tempfile
import unittest
from . import calibrate, record, interfaces
from .record import build, check_pair, digest, obj_hash, started, lines, recover, wire


class SessionTests(unittest.TestCase):
    def setUp(self):
        self.model = "model:tag"
        self.items = build("a", self.model, calibrate.plan("q")[:3])
        self.h = dict(model=self.model, ollama="0.0.0", count=3,
                      manifest="1"*64, frozen_utc="2026-01-01T00:00:00+00:00")
        self.events = []
        prev = obj_hash(self.h)
        for row in self.items:
            a = started(self.h, row, prev)
            b = dict(a, status="received", reported=self.model, response="ok",
                     response_sha256=digest("ok"), seconds=1, input_tokens=2, output_tokens=1,
                     finish="stop", finished_utc=record.utc())
            self.events.extend([a, b])
            prev = obj_hash(b)

    def test_order(self):
        self.assertEqual(len(recover(self.h, self.items, lines(self.events), True)), 3)
        self.assertEqual(len(recover(self.h, self.items, lines(self.events[:2]))), 1)
        for v in [self.events[2:], self.events[:1], self.events[:2] * 2,
                  self.events[:4] + self.events[:2]]:
            with self.assertRaises(ValueError):
                recover(self.h, self.items, lines(v))
        with self.assertRaises(ValueError):
            recover(self.h, self.items, lines(self.events[:-2]), True)
        with self.assertRaises(ValueError):
            recover(self.h, self.items, lines(self.events)[:-1])

    def test_corruption(self):
        for i, k in [(0,"request_sha256"), (1,"response"), (1,"status"),
                     (1,"requested"), (2,"previous"), (2,"prompt_sha256"), (5,"reported")]:
            copy = [dict(row) for row in self.events]
            copy[i][k] = "corruption"
            with self.assertRaises(ValueError):
                recover(self.h, self.items, lines(copy))

    def test_unexpected_and_duplicate(self):
        row = calibrate.plan("q")[0]
        with self.assertRaises(ValueError):
            build("a", self.model, [row, row])
        with self.assertRaises(ValueError):
            build("a", self.model, [dict(row, secret_target=1)])
        changed_meta = dict(row, meta={"required": "do not send"})
        self.assertEqual(wire(changed_meta, "x"), wire(row, "x"))

    def test_binding(self):
        with tempfile.TemporaryDirectory() as tmp:
            top = Path(tmp)
            (top/"x").write_text("abc")
            record.freeze("cal", self.model, "3"*64, calibrate.plan("g"), ["x"], "test", top)
            self.assertEqual(len(record.frozen(top/"runs/cal", top)[1]), 48)
            (top/"x").write_text("b")
            with self.assertRaises(ValueError):
                record.frozen(top/"runs/cal", top)

    def test_reference(self):
        for case in calibrate.CASES:
            for mode in range(2):
                namespace = {}
                exec(calibrate.code(case, mode), namespace)  # Fixed, authored code only
                for x in calibrate.INPUTS:
                    self.assertEqual(namespace["transform"](x), calibrate.reference(case, x)[mode])
        for k in ("q","g"):
            plan = calibrate.plan(k)
            self.assertEqual(len({v["prompt"] for v in plan}), 48)

    def test_transports(self):
        def parse(value, mode="choice", finish="stop"):
            return interfaces.parse({"response":value,"finish":finish}, mode)
        self.assertIsNone(parse('{"answer":"A","answer":"B"}'))
        self.assertIsNone(parse('{"answer":"B"}', finish="length"))
        self.assertEqual(parse('{"answer":"B"}'), "B")
        self.assertEqual(parse('{"file":"KEEP"}', "json"), "KEEP")
        self.assertEqual(parse('```python\nf()\n```', "fence"), "f()\n")
        self.assertIsNone(parse('text\n```python\nf()\n```', "fence"))
        self.assertIsNone(parse('```python\nf()\n```\n```python\ng()\n```', "fence"))
