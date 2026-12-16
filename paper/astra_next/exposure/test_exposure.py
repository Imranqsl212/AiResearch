"""Injected examples and census checks. All program text remains inert."""
from copy import deepcopy
import unittest

from . import ROOT, parse
from .__main__ import SNAPSHOT, serialize
from .audit import build
from .fixtures import compare, examples, fixtures, function, rewrite, source_literals, typed
from .prompts import contrast, load_plan, verify_display


def snippet(call, result="False", default="False"):
    text = (f"def convert(value, strict={default}):\n"
            '    """Does the thing.\n'
            f"    >>> {call}\n"
            f"    {result}\n"
            '    """\n'
            '    raise RuntimeError("must not run")\n')
    node = function(text, "convert")
    ex, = examples(text, node)
    return ex, node


class StaticTests(unittest.TestCase):
    def test_injected_exact_and_value_only(self):
        ex, _ = snippet("convert(['a', 9], strict=True)")
        literal = ex.literal("convert")
        self.assertEqual((ex.first, ex.last), (3, 4))
        self.assertEqual(compare(literal, ([["a", 9]], {"strict": True}, [True, False])),
                         dict(match="typed", equal_value_sides=[1]))
        self.assertIsNone(compare(literal, ([["a", 8]], {"strict": True}, [True, False])))
        self.assertEqual(compare(literal, ([["a", 9]], {}, [True, False]))["match"],
                         "typed_different_options")
        self.assertEqual(compare(literal, ([["a", 9]], {"strict": True}, [0, 0.0]))["equal_value_sides"], [])

    def test_nonliteral_and_wrong_entry(self):
        for payload in ("convert(raise_if_called())", "different(3)", "convert(3, key=str.lower)"):
            self.assertIsNone(snippet(payload)[0].literal("convert"))
        self.assertEqual(examples("def f():\n    pass", function("def f():\n    pass", "f")), [])

    def test_typed_rgb_exception_is_narrow(self):
        demo = ([(0.23, 1., 1.)], {}, "#3bffff")
        test = ([[0.23, 1, 1]], {}, ["#3bffff", "#3bffff"])
        self.assertIsNone(compare(demo, test))
        self.assertEqual(compare(demo, test, True)["match"], "rgb_channels")
        for x in (True, 0.999999, "1"):
            self.assertIsNone(compare(demo, ([[0.23, 1, x]], {}, test[2]), True))

    def test_adjusted_call_requires_same_return_and_old_default(self):
        ex, node = snippet("convert(3)")
        option = dict(name="strict", values=[False, True])
        self.assertEqual(rewrite(ex, ex, node, option), "verbatim")
        for arg in ("False", "strict=False"):
            revised, _ = snippet(f"convert(3, {arg})", default="True")
            self.assertEqual(rewrite(ex, revised, node, option), "explicit_old_default")
        for other in (snippet("convert(3, True)")[0], snippet("convert(4, False)")[0],
                      snippet("convert(3, False)", "True")[0]):
            with self.assertRaises(ValueError):
                rewrite(ex, other, node, option)

    def test_whole_values_only(self):
        pool = source_literals('def f():\n    """caption"""\n    return "word", True, [2,3]\n')
        for x in ("caption", "wor", 1, 1.0, [2, 3, 4]):
            self.assertNotIn(typed(x), pool)
        for x in ("word", True, [2, 3]):
            self.assertIn(typed(x), pool)

    def test_integrity_guards(self):
        with self.assertRaises(ValueError):
            parse('{"a":0,"a":1}')
        with self.assertRaises(ValueError):
            fixtures(dict(examples=[dict(input="x", outputs=[1, 2])]), {},
                     [dict(args=["x"], kwargs={}, outputs=[1, 2])], {}, [])


class FrozenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = build()
        rows, _ = load_plan("transfer_g", cls.report["inputs"])
        cls.group = [r for r in rows.values() if r["meta"]["uid"] == "U08"
                     and r["meta"]["start"] == r["meta"]["producer"] == 0
                     and r["meta"]["mode"] == "edit"]
        cls.case, = [c for c in parse((ROOT / "upstream/cases.json").read_bytes()) if c["id"] == "U08"]

    def test_snapshot_and_counts(self):
        self.assertEqual(serialize(self.report).encode(), SNAPSHOT.read_bytes())
        self.assertEqual(self.report["references"], dict(nodes=680, called=97, different=26,
                        tested_doc_calls=9, differential_doc_calls=4, still_verbatim=5))
        counts = self.report["groups"]
        self.assertEqual([counts[k]["calls"] for k in ("shown", "hidden", "override", "independent", "extra")],
                         [10, 120, 208, 240, 68])
        self.assertEqual(counts["independent"]["separate"], 108)
        self.assertEqual(counts["independent"]["typed"], 0)
        self.assertEqual(counts["hidden"]["rgb_channels"], 1)
        self.assertEqual(counts["extra"]["typed"], 1)
        self.assertEqual(counts["override"]["args_as_shown"], 16)
        self.assertEqual(len(self.report["projects"]["U05"]["lowercase_rule"]), 22)
        self.assertEqual(self.report["plans"]["per_profile"]["transfer"]["edit"]["matched_groups"], 40)
        public = self.report["pytest"]
        self.assertEqual(sum(public["called"].values()), 88)
        self.assertEqual(sum(public["different"].values()), 22)
        self.assertEqual((public["called"]["direct"], public["different"]["direct"]), (52, 9))
        self.assertEqual(public["inventory"]["rows_with_typed_call"], 65)
        self.assertEqual(public["inventory"]["same_displayed_call_value"], 0)
        self.assertEqual(public["inventory"]["same_call_value_any_fixture_or_demo"], 0)

    def test_source_change_and_unmatched_prose(self):
        contrast(self.group, "transfer", "edit")
        altered = deepcopy(self.group)
        altered[0]["prompt"] = altered[0]["prompt"].replace("#3bffff", "#3bffee")
        with self.assertRaises(ValueError):
            verify_display("transfer", "edit", altered[0], self.case, {})
        with self.assertRaises(ValueError):
            contrast(altered, "transfer", "edit")
        altered = deepcopy(self.group)
        altered[0]["prompt"] += "\nHint"
        with self.assertRaises(ValueError):
            contrast(altered, "transfer", "edit")

    def test_changed_sample_schema_and_missing_arm(self):
        altered = deepcopy(self.group)
        altered[0]["prompt"] = altered[0]["prompt"].replace("[[1,0.2,0]]", "[[1,0.3,0]]")
        with self.assertRaises(ValueError):
            verify_display("transfer", "edit", altered[0], self.case, {})
        altered = deepcopy(self.group)
        altered[0]["schema"] = {"extra": True}
        with self.assertRaises(ValueError):
            contrast(altered, "transfer", "edit")
        with self.assertRaises(ValueError):
            contrast(self.group[1:], "transfer", "edit")


if __name__ == "__main__":
    unittest.main()
