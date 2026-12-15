"""Mutation checks and fixed protocol examples. No source code is executed."""
from collections import Counter
import unittest

from . import controls as audit


class TestControls(unittest.TestCase):
    def test_real_ledger_and_two_fixed_byte_ids(self):
        rows = audit.verify()
        self.assertEqual(len(rows), 296)
        self.assertEqual(Counter(row["project"] for row in rows.values()),
                         {uid: 74 for uid in audit.EXPECTED})
        unicode_key = "15bce5fa68d272948102b63aeecc9c24e33984608bb56c62d777171e5f1ef9e7"
        self.assertEqual(rows[unicode_key], dict(project="M01", tag="3.2", index=8,
                         call=[[" -Йога--ям-"], {"allow_unicode": True}],
                         result={"status": "ok", "output": "йога-ям"}))
        holdout_key = "35bb873c4db4060d21bf6fb4857bfb03c4a5312f7f45b6538defbb586041617d"
        self.assertEqual(rows[holdout_key]["index"], 24)
        self.assertEqual(rows[holdout_key]["result"]["output"], "x[[λ🐝]]#3")

    def test_bytes_preserve_whitespace_and_input_option(self):
        call = [["Z"], {}]
        key = audit.byte_id("a\n", call)
        self.assertNotEqual(key, audit.byte_id("a", call))
        self.assertNotEqual(key, audit.byte_id("a\n", [["Z"], {"allow_unicode": False}]))

    def test_surplus_missing_and_duplicate_ids(self):
        data = dict(status="ok", output="x")
        rows = {"id": {"result": data}}
        for observed in ({}, {"id": data, "surplus": data}, {"other": data}):
            with self.assertRaisesRegex(ValueError, "missing or surplus"):
                audit.compare(rows, observed)
        with self.assertRaisesRegex(ValueError, "duplicate JSON"):
            audit.load('{"results":{"id":1,"id":1}}')

    def test_ambiguous_outputs_or_non_ok_status(self):
        for label in (True, False):
            row = dict(project="M04", tag="v0", index=7, result=dict(status="ok", output=label))
            for wrong in (int(label), str(label), not label, None):
                with self.assertRaisesRegex(ValueError, "receipt mismatch"):
                    audit.compare({"k": row}, {"k": dict(status="ok", output=wrong)})
            with self.assertRaisesRegex(ValueError, "receipt mismatch"):
                audit.compare({"k": row}, {"k": dict(status="error", output=label)})

    def test_oracle_rejects_wrong_supplied_output_and_option(self):
        study = [("2,7", True, False)] * 13
        row = dict(args=["25"], kwargs={}, outputs=[1, 1])
        with self.assertRaisesRegex(ValueError, "label mismatch"):
            list(audit.calls("M04", study, [row] * 24, "2,7"))
        with self.assertRaisesRegex(ValueError, "keyword shape"):
            list(audit.calls("M01", [("Q", "q", "q", 0)] * 13, [row] * 24, "Q"))

    def test_no_dynamic_study_expressions(self):
        with self.assertRaises(ValueError):
            audit.study_rows("ROWS = dict()")
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            audit.study_rows("ROWS = {}\nROWS = {}")
        self.assertEqual(audit.study_rows("raise RuntimeError()\nROWS = {'M': []}"), {"M": []})

    def test_literal_screen_reaches_doctest_calls(self):
        source = 'def f(x):\n    """\n    >>> f("q-9")\n    """\n    return "y-" "4"\n'
        self.assertNotIn("q-9", audit.exposed_literals(source))
        self.assertTrue({"q-9", "y-4"} <= audit.exposed_literals(source, "f"))

    def test_release_boundaries(self):
        self.assertEqual(audit.predict("M01", "\t-_ó-_-  ", {}), ["-_o-_-", "o"])
        self.assertEqual(audit.predict("M02", ".- \t\u2003", {}), ["__ \t\u2003", "___\t\u2003"])
        self.assertEqual(audit.predict("M03", r"\[]", {}), [r"\[[]]", r"\\[]"])
        for text in ("9e,999", "N,aN", "４,,２"):
            self.assertEqual(audit.predict("M04", text, {}), [True, False])
        for text in ("9e999", " inf", "+inf", "6,._"):
            self.assertEqual(audit.predict("M04", text, {}), [False, False])


if __name__ == "__main__":
    unittest.main()
