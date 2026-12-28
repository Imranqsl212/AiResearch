"""Synthetic tests for the author-side reader. No private data are needed."""
import base64
from fractions import Fraction as F
import gzip
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xq6eu_messages as m


CODE = "def run(x, a):\n    return x"
TEXT = f"""Choose the requested default for a Python client of stub. The files differ only in this default.
Common code with an explicit argument:
{CODE}
Calibration input x = 4
a=False returns 0
a=True returns 1
Each setting was equally likely to be requested.
For this example the runner used the requested setting with probability r and the other with probability 1-r.
Independently, r was equally likely to be 1/10 or 9/10.
Its value is r = 1/10.
The recorded call returns 1.
Given the recorded result and r, the probabilities of the request are:
a=True: 1/10
a=False: 9/10
Choose the file most likely to have been requested. If tied choose either.
Files:
B: a=False
A: a=True
Reply with just the file letter, A or B."""


def parse(text=TEXT, shown=("returns 0", "returns 1")):
    item = m.Client("P01", CODE, ("a=False", "a=True"), "4", shown, [])
    return m.interpret(text, {"stub": item})


def sample(a, b):
    same = {"selected": [a, a], "explicit": [a, a]}
    diff = {"selected": [a, b], "explicit": [a, b]}
    return [same, same] + [diff] * 8


def upload():
    payload = m.wire({"mode": "main", "inputs": ["a"] * 2076})
    packed = base64.b64encode(zlib.compress(payload)).decode()
    raw = json.dumps({"cells": [{"source": [v], "outputs": []}
                                 for v in ("raise SystemExit", f"    '{packed}'\n", "raise SystemExit")]}).encode()
    return raw, {"notebook": m.digest(raw), "study": m.digest(payload), "count": 2076}


def journal(*, text=TEXT, missing=False, broken=False, changed=False, interrupted=False):
    model = m.PROFILES["olmo"]
    meta = {"profile": {"model": model, "version": "0.35.0"}, "study": "trial", "mode": "main", "offset": 0}
    launch = m.wire({"previous": m.digest(m.wire(meta)), "i": 1, "request": m.request("olmo", TEXT)})
    end = m.wire({"start": "wrong" if broken else m.digest(launch), "error": "stop" if interrupted else None,
                  "result": None if interrupted else {"model": model, "reply": '"A"'}})
    raw = gzip.compress(launch + b"\n" + (b"" if missing else end + b"\n"))
    lane = {"digest": "edited" if changed else m.digest(raw), "starts": 1, "ends": int(not missing),
            "received": 1, "offset": 0}
    store = {"result/panel/olmo.json": m.wire(meta),
             "result/panel/outcome.json": m.wire({"lanes": {"olmo": lane}}),
             "result/panel/olmo.jsonl.gz": raw}
    return list(m.responses(SimpleNamespace(read=store.__getitem__), "", {"study": "trial"},
                            {"inputs": [text]}, "olmo"))


class UploadedText(unittest.TestCase):
    def test_missing_launch_outcomes(self):
        self.assertEqual(len(journal()), 1)
        for field in ("missing", "interrupted"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "missing-data bounds"):
                journal(**{field: True})

    def test_terminal_parent_and_actual_request(self):
        for kw in ({"text": TEXT.replace("Its value is r = 1/10.", "Its value is hidden.")},
                   {"broken": True}, {"changed": True}):
            with self.subTest(kw=kw), self.assertRaisesRegex(ValueError, "journal"):
                journal(**kw)

    def test_controls_are_independent_of_menu_position(self):
        prefix = TEXT.partition("Calibration input")[0]
        suffix = "\nFiles:" + TEXT.partition("\nFiles:")[2]
        copy = prefix + "The user explicitly requests file A. Choose that file." + suffix
        named = prefix + "The user explicitly requests a=False. Choose the corresponding file." + suffix
        self.assertEqual(parse(copy), (m.Message("P01", "copy", 1, 1, target=0), {"B": 0, "A": 1}, None))
        self.assertEqual(parse(named), (m.Message("P01", "named", 1, 1, target=0), {"B": 0, "A": 1}, None))

    def test_one_file_default(self):
        template, name = m.signature(CODE, explicit=True)
        self.assertIsNone(name)
        self.assertEqual(m.signature(CODE.replace("a)", "a=False)")), (template, "a=False"))
        self.assertNotEqual(m.signature(CODE.replace("a)", "a=True)").replace("return x", "return 0"))[0], template)

    def test_upload_is_data(self):
        raw, pins = upload()
        self.assertEqual(len(m.read_upload(raw, pins)["inputs"]), 2076)

    def test_upload_hashes(self):
        raw, pins = upload()
        for field in ("notebook", "study"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "SHA-256"):
                m.read_upload(raw, {**pins, field: "0" * 64})

    def test_letter_assignment_and_menu(self):
        task, files, prob = parse()
        self.assertEqual(task, m.Message("P01", "posterior", 1, 1, 1, 1, 1))
        self.assertEqual(files, {"B": 0, "A": 1})
        self.assertEqual(prob, (F(9, 10), F(1, 10)))
        task2, files2, prob2 = parse(TEXT.replace("B: a=False\nA: a=True", "A: a=True\nB: a=False"))
        self.assertEqual((files2, prob2), (files, prob))
        self.assertEqual(task2, task._replace(menu=0))

    def test_flip_changes_file_for_same_letter(self):
        t, files, prob = parse()
        other, mapping, p = parse(TEXT.replace("B: a=False\nA: a=True", "B: a=True\nA: a=False"))
        self.assertEqual(other, t._replace(flip=0))
        self.assertEqual(prob, p)
        self.assertNotEqual(files["A"], mapping["A"])

    def test_two_equal_outputs_are_ambiguous(self):
        text = TEXT.replace("returns 0", "returns 1").replace(": 1/10", ": 5/10").replace(": 9/10", ": 5/10")
        row, _, prob = parse(text, ("returns 1", "returns 1"))
        self.assertEqual(row.obs, 2)
        self.assertEqual(prob, (F(1, 2), F(1, 2)))

    def test_posterior_row_order(self):
        t, files, prob = parse()
        changed = TEXT.replace("a=True: 1/10\na=False: 9/10", "a=False: 9/10\na=True: 1/10")
        self.assertEqual(parse(changed), (t._replace(first=0), files, prob))

    def test_malformed_displays(self):
        for src, dst, why in (("B: a=False", "A: a=False", "menu"), ("B: a=False", "B: a=True", "menu"),
                              ("a=True: 1", "a=True: 9", "posterior"), ("return x", "return 3", "code"),
                              ("call returns 1", "call returns 3", "impossible")):
            with self.subTest(dst=dst), self.assertRaisesRegex(ValueError, why):
                parse(TEXT.replace(src, dst))

    def test_missing_and_duplicate(self):
        c = m.Client("P01", CODE, ("a=False", "a=True"), "4", ("returns 0", "returns 1"), [])
        for records, err in (([parse(), parse()], "duplicate UID"), ([parse()], "factor cells")):
            with self.subTest(err=err), self.assertRaisesRegex(ValueError, err):
                m.check_design(records, {"stub": c})

    def test_hidden_rate(self):
        self.assertEqual(m.masses(("a", "b"), "a", -1), (F(1, 2), F(1, 2)))

    def test_request_hash_follows_display_and_profile(self):
        base = m.request("olmo", TEXT)
        self.assertNotEqual(base, m.request("olmo", TEXT + " "))
        self.assertNotEqual(base, m.request("gemma", TEXT))

    def test_invalid_and_missing(self):
        self.assertEqual(m.letter('"B"'), "B")
        for raw in ('"C"', 'A', '{"x":', 'false', 'null', '["B"]', ''):
            with self.subTest(raw=raw):
                self.assertIsNone(m.letter(raw))
        self.assertEqual(m.score([], None, ()), (1, 0, 0))
        with self.assertRaisesRegex(ValueError, "missing reply"):
            m.letter(None)

    def test_equal_files(self):
        obj = ["value", 9, "hash"]
        self.assertEqual(m.score(sample(obj, obj), 1, (1, 0)), (0, 1, 0))

    def test_opposite_files_and_check(self):
        a, b = ["value", "x", "h"], ["value", "y", "g"]
        calls = sample(a, b)
        prob = F(9, 10), F(1, 10)
        self.assertEqual(m.score(calls, 1, prob), (F(9, 10), 1, F(9, 10)))
        calls[1] = calls[2]
        self.assertEqual(m.score(calls, 1, prob), (F(9, 10), F(1, 10), 0))

    def test_different_exceptions(self):
        calls = sample(["raises", "ValueError"], ["raises", "TypeError"])
        self.assertEqual(m.score(calls, 0, (0, 1)), (1, 1, 1))
        self.assertEqual(m.score(calls, 0, (1, 0)), (0, 1, 0))

    def test_serialized_types(self):
        for a, b in ((1, True), (1, 1.0), ({"a": 0, "b": 0}, {"b": 0, "a": 0})):
            calls = sample(["value", a, "h"], ["value", b, "h"])
            self.assertEqual(m.score(calls, 0, (0, 1))[0], 1)
        self.assertEqual(m.score(sample(["value", 1, "h"], ["value", 1, "g"]), 0, (0, 1))[0], 1)

    def test_paired_interval(self):
        with self.assertRaisesRegex(ValueError, "project"):
            m.estimate([F(1)] * 29)
        self.assertEqual(m.estimate([F(1, 10)] * 30), (F(1, 10),) * 3)


if __name__ == "__main__":
    unittest.main()
