"""Synthetic strings and event projections only. Never run the snippets."""
from hashlib import sha256
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import oracles as o

BEFORE = b"def clean(x):\n    return x\n"
AFTER = b"def clean(x):\n    return x.strip()\n"
IMPORT = b"from demo.core import clean\n"
OLD = b"def test_kept():\n    assert clean('abc') == 'abc'\n"
NEW = b"def test_space():\n    assert clean(' abc') == 'abc'\n"
PATH = "tests/unit/test_core.py"


def choose(**updates):
    args = dict(path="src/demo/core.py", before=BEFORE, after=AFTER,
                base_tests={PATH:IMPORT+OLD}, merged_tests={PATH:IMPORT+OLD+NEW},
                title="Handling of spaces", body="")
    return o.select(**(args | updates))


class Selection(unittest.TestCase):
    def test_assignment_and_preserved_function(self):
        prior = {"tests/test_prior.py": IMPORT+OLD}
        result = choose(base_tests=prior, merged_tests=prior | {PATH:IMPORT+OLD+NEW})
        primary, secondary = result["primary"], result["secondary"]
        self.assertEqual((primary["module"], primary["symbol"]), ("demo.core", "clean"))
        self.assertEqual((primary["name"], primary["line"], primary["assert_line"]),
                         ("test_space", 4, 5))
        self.assertEqual(primary["test_sha256"], sha256(NEW).hexdigest())
        self.assertEqual(primary["previous_sha256"], sha256(BEFORE).hexdigest())
        self.assertEqual(secondary["file_sha256"], sha256(IMPORT+OLD).hexdigest())
        self.assertIsNone(choose()["secondary"])  # old function in a changed file
        self.assertEqual(secondary["name"], "test_kept")
        self.assertFalse(any(result["signals"].values()))

    def test_issue_example_without_assertion(self):
        flags = choose(body="Example\n\n`demo.core.clean(' abc')` should drop spaces.")["signals"]
        self.assertEqual(flags, dict(symbol_named=True, qualified_named=True, call_overlap=True,
                                     literal_overlap=True, assertion_overlap=False, test_named=False))
        self.assertFalse(choose(title="unclean")["signals"]["symbol_named"])

    def test_first_test_fixed_before_overlap(self):
        second = NEW.replace(b"test_space", b"test_again").replace(b"abc", b"abc2")
        sources = {"tests/z_test.py":IMPORT+second, PATH:IMPORT+NEW}
        self.assertEqual(choose(merged_tests=sources)["primary"]["path"], PATH)
        for text in ("assert clean(' abc') == 'abc'", "See test_space for details"):
            with self.assertRaisesRegex(o.Ineligible, "primary test"):
                choose(merged_tests=sources, body=text)

    def test_import_forms_and_secondary_absence(self):
        for prefix, name in ((b"import demo.core", b"demo.core.clean"),
                             (b"from demo import core as k", b"k.clean"),
                             (b"import demo.core as k", b"k.clean"),
                             (b"from demo.core import clean as f", b"f")):
            code = prefix+b"\ndef test_z():\n    z = "+name+b"(x=' hi')\n    assert 'hi' == z\n"
            row = choose(base_tests={}, merged_tests={"test/test_core.py":code}, path="demo/core.py")
            self.assertIsNone(row["secondary"])
            self.assertEqual(row["primary"]["call_line"], 3)
            self.assertEqual(row["primary"]["assert_line"], 4)

    def test_changed_renamed_or_copied_tests_do_not_qualify(self):
        for source in (OLD, OLD.replace(b"test_kept", b"test_copy"), NEW.replace(b"space", b"kept")):
            with self.assertRaises(o.Ineligible):
                choose(merged_tests={PATH:IMPORT+source})

    def test_binding_and_syntax_restrictions(self):
        for code in (b"@pytest.mark.skip\n"+NEW, NEW.replace(b"():", b"(fixture):"),
                     NEW.replace(b"assert ", b""), NEW.replace(b"clean(", b"mock("),
                     NEW.replace(b"' abc'", b"helper()"), b"clean = other\n"+NEW,
                     b"pytestmark = marks\n"+NEW, NEW+NEW, NEW+b"    assert False\n",
                     NEW.replace(b"clean(", b"nested(clean(").replace(b" == ", b") == ")):
            with self.assertRaises(o.Ineligible):
                choose(merged_tests={PATH:IMPORT+code})
        with self.assertRaises(o.Ineligible):
            choose(merged_tests={PATH:IMPORT.replace(b"core", b"other")+NEW})

    def test_other_implementation_changes(self):
        for after in (BEFORE, AFTER+b"x=1\n", AFTER.replace(b"clean(x)", b"clean(x,y)"),
                      AFTER.replace(b"clean", b"renamed"), b"@decorator\n"+AFTER):
            with self.assertRaises(o.Ineligible):
                choose(after=after)

    def test_input_evidence(self):
        for update in (dict(body=None), dict(base_tests=None), dict(path="../demo.py"),
                       dict(merged_tests={"test_core.py":None})):
            with self.assertRaises(o.EvidenceGap):
                choose(**update)


class RepeatEvidence(unittest.TestCase):
    def setUp(self):
        self.test = choose()["primary"]

    def runs(self, previous="assertion", merged="pass"):
        rows = []
        for file in o.ORDER:
            status = previous if file == "previous" else merged
            evidence = {k:self.test[k] for k in o.PINNED}
            evidence.update(implementation_sha256=self.test[file+"_sha256"], phase="call",
                            hits=1, origin=o.ORIGIN[status], verified=True,
                            observation_sha256=sha256(status.encode()).hexdigest())
            rows.append((file, status, evidence))
        return rows

    def test_both_passing_failing_and_reversed_contrast(self):
        for a in ("pass", "assertion", "exception"):
            for b in ("pass", "assertion", "exception"):
                out = o.reduce_test(self.test, self.runs(a, b))
                self.assertEqual(out["outcomes"], (int(a != "pass"), int(b != "pass")))
                self.assertEqual(out["reasons"], (None, None))

    def test_wrong_origin_and_missing_evidence(self):
        mutations = dict(phase="setup", origin="target_exception", hits=0, call_line=1,
                         implementation_sha256=self.test["merged_sha256"], verified=1,
                         file_sha256="0"*64, observation_sha256=None, symbol="wrong")
        for field, value in mutations.items():
            rows = self.runs()
            rows[0][2][field] = value
            self.assertEqual(o.reduce_test(self.test, rows)["outcomes"], (None, 0))
        rows = self.runs()
        rows[0][2]["hits"] = True
        self.assertEqual(o.reduce_test(self.test, rows)["outcomes"], (None, 0))

    def test_unknown_and_divergent(self):
        for cause in o.UNKNOWN:
            rows = self.runs()
            rows[2] = ("merged", cause, None)
            out = o.reduce_test(self.test, rows)
            self.assertEqual(out["outcomes"], (1, None))
            self.assertEqual(out["reasons"], (None, cause))
        rows = self.runs()
        rows[3][2]["observation_sha256"] = "f"*64
        self.assertEqual(o.reduce_test(self.test, rows)["reasons"], ("divergent", None))

    def test_wrong_order_or_missing_position(self):
        rows = self.runs()
        for bad in (rows[:3], rows[:2]*2, [("previous", "fail", None), *rows[1:]]):
            with self.assertRaises(o.EvidenceGap):
                o.reduce_test(self.test, bad)


if __name__ == "__main__":
    unittest.main()
