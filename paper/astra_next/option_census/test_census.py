"""Offline identities and synthetic static tests. No local archives required."""
import ast
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import unittest


def load_sibling(name):
    spec = spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


census = load_sibling("census")
other = load_sibling("crosscheck")


class SyntaxTests(unittest.TestCase):
    def test_packages_and_private_paths(self):
        self.assertTrue(census.inside("U08", "colour.py"))
        self.assertFalse(census.inside("U08", "colour.py.other.py"))
        self.assertFalse(census.inside("U02", "src/clicker/file.py"))
        self.assertFalse(census.inside("U02", "src/click/file.pyi"))
        self.assertTrue(census.inside("U02", "src/click/testing.py"))
        self.assertTrue(census.public_module("src/click/sub/__init__.py"))
        self.assertFalse(census.public_module("src/click/_sub/__init__.py"))
        self.assertFalse(census.public_module("src/click/sub/_file.py"))

    def test_constants_and_required_prefix(self):
        src = (b"def f(x, y, a=False, b=True, c=10, d=16, e=0x10, z=0, w=1,\n"
               b"      q=+10, t=10.0, n=None, s='True', v=2*5): pass\n")
        row, = census.module_record("m.py", src)["definitions"]
        self.assertEqual((row["required"], row["booleans"], row["integers"]), (2, 2, 3))
        self.assertEqual(other.candidates(ast.parse(src).body[0]), (2, 3, True))
        summary = census.population([row])["preserve"]
        self.assertEqual((summary["multiple"], summary["boolean_proposals"],
                          summary["integer_proposals"]), (1, 2, 3))

    def test_gate_priority_and_boolean_subset(self):
        src = (b"@decorator\nasync def f(a=False, /): pass\n"
               b"@decorator\ndef f(a=False, /): pass\n"
               b"def f(a=True, /, *args, **kwargs): pass\n"
               b"def f(*args, flag=False, **kwargs): pass\n"
               b"def f(a=False, *args, **kwargs): pass\n"
               b"def f(a=True, **kwargs): pass\n")
        rows = census.module_record("m.py", src)["definitions"]
        self.assertEqual([r["shape"] for r in rows], list(census.SHAPES))
        self.assertTrue(all(r["booleans"] == 1 for r in rows))
        self.assertEqual(census.population(rows)["literal"]["zero"], 6)

    def test_disjoint_holdout_and_nonmodule_definitions(self):
        src = (b"def held(a=False): pass\n"
               b"class C:\n    def method(self): pass\n"
               b"if TEST:\n    def guarded(): pass\n"
               b"def f(a=True):\n    def nested(): pass\n"
               b"@typing.overload\ndef f(a=True): ...\n"
               b"@overload\ndef _hidden(a=False): ...\n"
               b"def h(*, option=False): pass\n")
        name = "pydantic/__init__.py"
        pin = {"uid": "U01", "name": "held", "tree": {"python_files": 4},
               "source": {"path": name, "module_sha256": census.sha(src), "lines": [1, 1]}}
        files = [census.module_record(name, src),
                 census.module_record("pydantic/_private/a.py",
                                      b"def held(a=True): pass\ndef _both(): pass\n")]
        c, p = census.partition(pin, files)
        self.assertEqual(c, dict(package_files=2, outside_python_files=2, top_level_definitions=7,
                                other_function_nodes=3, held_task=1, held_other=1,
                                private_module=1, private_name=1, overload=1))
        self.assertEqual([len(p[k]) for k in census.POPULATIONS], [2, 5, 2])
        self.assertEqual(census.population(p["public"])["preserve"]["any"], 1)
        pin["source"]["lines"] = [1, 2]
        with self.assertRaisesRegex(ValueError, "missing task"):
            census.partition(pin, files)

    def test_encodings_and_failing_parse(self):
        raw = b"# coding: latin-1\r\ndef caf\xe9(x=True):\r\n    return x\r\n"
        row, = census.module_record("m.py", raw)["definitions"]
        self.assertEqual(row["name_sha256"], census.sha("café"))
        self.assertEqual(row["end"], 3)
        with self.assertRaises(SyntaxError):
            census.module_record("m.py", b"def broken(")
        with self.assertRaises(UnicodeDecodeError):
            census.module_record("m.py", b"def f(): pass\n\n# \xff\n")

    def test_direct_recursive_calls(self):
        source = "def f(é, a=False):\n    return f(é,) + f(é, True) + f(é, a=True)\n".encode()
        self.assertEqual(census.menu(source, True), (None, 1))
        self.assertEqual(census.menu(source, False), (None, 0))
        with self.assertRaisesRegex(ValueError, "needs a binding"):
            other.candidates(ast.parse(source).body[0])
        self.assertEqual(census.menu(b"def f(a=False, b=10): return f()\n", True), (None, 2))

    def test_whole_menu_rejections(self):
        for suffix, why in [(b"*x", "unknown_binding"), (b"**x", "unknown_binding"),
                            (b"t for t in x", "syntax")]:
            raw = b"def f(x, a=False, b=16): return f(" + suffix + b")\n"
            row, = census.module_record("m.py", raw)["definitions"]
            data = census.population([row])
            self.assertEqual(data["preserve"]["rejected"][why], 1)
            self.assertEqual(data["preserve"]["zero"], 1)
            self.assertEqual(data["literal"]["multiple"], 1)

    def test_empty_population(self):
        self.assertIsNone(census.population([])["preserve"]["any_share"])


class DataTests(unittest.TestCase):
    def test_replay_and_frame_identities(self):
        data = census.verify()
        self.assertEqual(len(data["projects"]), 12)
        for frame, totals in data["frames"].items():
            sources = totals["releases"]
            self.assertEqual((len(sources), len({k[:3] for k in sources})), (10, 10))
            self.assertEqual(sum(k.endswith("-1") for k in sources), 2 if frame == "alternate" else 0)
            self.assertEqual(totals["coverage"]["held_task"], 10)
            self.assertEqual(totals["coverage"]["held_other"], 0)
            for population in census.POPULATIONS:
                group = totals[population]
                self.assertEqual(group["preserve"], group["literal"])
                for key in ("zero", "one", "multiple", "any"):
                    self.assertEqual(group["preserve"][key],
                                     sum(data["projects"][k][population]["preserve"][key]
                                         for k in sources))
        primary = data["frames"]["primary"]
        self.assertEqual(primary["coverage"]["top_level_definitions"], 1271)
        self.assertEqual(primary["public"]["supported"], 664)
        self.assertEqual(primary["public"]["preserve"]["boolean_proposals"], 108)
        self.assertEqual(primary["public"]["integer_defaults"], 0)
        for kind, expected in zip(census.POPULATIONS, [(782, 60, 19), (1172, 66, 23), (46, 60, 19)],
                                  strict=True):
            self.assertEqual(tuple(primary[kind]["preserve"][k] for k in ("zero", "one", "multiple")),
                             expected)


if __name__ == "__main__":
    unittest.main()
