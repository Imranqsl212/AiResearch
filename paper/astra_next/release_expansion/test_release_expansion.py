"""Offline positive and negative checks for the release frame."""
import ast
import gzip
from io import BytesIO
import json
import tarfile
import unittest

from ..release_defaults import archive
from .acquire import HERE, endpoints, load
from .context import contrast, summarize
from .owners import SAVE, groups, proxy, repositories
from .scan import candidates, inventory, literal
from .verify import probes, reconstruct, replay, verify, verify_case


def package(files):
    buf = BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as out:
        for name, body in files.items():
            value = body.encode()
            path = tarfile.TarInfo("dist-1.0/" + name)
            path.size = len(value)
            out.addfile(path, BytesIO(value))
    return inventory(buf.getvalue())


class Expansion(unittest.TestCase):
    def test_coverage(self):
        counts = replay()
        self.assertEqual(counts["projects"], 240)
        self.assertEqual(counts["paired"], 202)
        self.assertEqual(counts["changed_parameters"], 297)
        self.assertEqual(counts["excluded_parameters"], 3)
        self.assertEqual(counts["changed_projects_before_exclusions"], 63)
        self.assertEqual(counts["selected"], 61)
        self.assertEqual(counts["owner_proxies"], 55)
        self.assertEqual(counts["binding_checks"], 732)
        self.assertEqual(counts["same_shape"], 38)
        self.assertEqual(counts["files"], 20294)
        self.assertEqual(counts["unreadable"], 51)

    def test_endpoints(self):
        a = dict(size=1, utc="2018", sha256="a")
        b = dict(size=1, utc="2025", sha256="b")
        large = dict(size=archive.LIMIT + 1)
        self.assertEqual(endpoints([a, large, b]), (a, b))
        self.assertEqual(endpoints([a, a, b]), (a, b))
        self.assertEqual(endpoints([None, a, a]), ())
        self.assertEqual(endpoints([None, large, None]), ())
        with self.assertRaises(ValueError):
            endpoints([b, a])

    def test_filter(self):
        records, counts = package({
            "src/mod.py": "def f(a=1): pass",
            "lib/mod.py": "def f(a=2): pass",
            "test/z.py": "def excluded(a=3): pass",
            "good.py": "def duplicate(a=1): pass\ndef duplicate(a=2): pass\ndef f(a=1): pass",
            "bad.py": "def broken"
        })
        self.assertEqual(list(records), [("good.py", "f")])
        self.assertEqual(counts["duplicate_path"], 1)
        self.assertEqual(counts["unreadable"], 1)

    def test_method(self):
        body = """class Box:
    @wrapper
    async def run(self, /, base: int=default(), *, size: int=-1):
        raise RuntimeError()
"""
        a, _ = package({"impl.py": body})
        b, _ = package({"src/impl.py": body.replace("=-1", "=3, extra=2")})
        pin = dict(name="dist-1.0.tar.gz", sha256="h", url="u")
        item, = candidates("dist", [pin, pin], a, b)
        self.assertEqual(item["function"], "Box.run")
        self.assertEqual(item["parameter"], "size")
        self.assertFalse(item["same_shape"])
        self.assertTrue(item["old"]["async_def"])
        self.assertTrue(item["old"]["decorated"])
        self.assertEqual(item["old"]["signature"], "(self, /, base=..., *, size=-1)")

    def test_literals(self):
        for text in ("factory()", "[]", "1+2", "b'bytes'", "1e999", "'ß'", repr("x" * 59)):
            self.assertIsNone(literal(ast.parse(text, mode="eval").body))
        self.assertEqual(literal(ast.parse("-5", mode="eval").body), "-5")
        self.assertEqual(literal(ast.parse("None", mode="eval").body), "None")

    def test_reconstruction(self):
        s = reconstruct("(a, /, value=True, *args, required, other=..., **kwargs)")
        self.assertEqual(probes(s, "value", True, [True, None]), ["True", "True", "None"])
        with self.assertRaises(ValueError):
            probes(s, "value", 1, [True, None])
        with self.assertRaises(ValueError):
            reconstruct("(x=side_effect())")
        with self.assertRaises(ValueError):
            reconstruct("(x=1): pass\ndef new()")

    def test_source_tampering(self):
        cases = json.loads((HERE / "cases.json").read_bytes())
        screen = json.loads(gzip.decompress((HERE / "screen.json.gz").read_bytes()))
        frame = load()
        sample = cases[0]
        pins = endpoints(frame[sample["project"]])
        for change in (dict(sha256="wrong"), dict(default="1"), dict(member="doc/missing.py")):
            with self.assertRaises(ValueError):
                verify_case(sample | {"old": sample["old"] | change}, pins)
        with self.assertRaises(ValueError):
            verify(cases[1:], frame, screen)
        with self.assertRaises(ValueError):
            verify(cases, frame, screen | {sample["project"]: screen[sample["project"]] | {"candidates":["0"]}})

    def test_metadata(self):
        fields = (b"Home-page: https://github.com/Org/Library.git\n"
                  b"Project-URL: Source, https://github.com/org/library/issues\n"
                  b"Project-URL: Fund, https://github.com/sponsors/someone\n"
                  b"Author: https://github.com/person/personal\n\n")
        self.assertEqual(repositories(fields), ["github.com/org/library"])
        self.assertEqual(proxy(["github.com/old/repo"], ["gitlab.com/new/repo"]), "gitlab.com/new")
        self.assertEqual(proxy(["github.com/old/repo"], []), "github.com/old")
        with self.assertRaises(ValueError):
            proxy([], ["github.com/one/repo", "github.com/two/other"])
        with self.assertRaises(ValueError):
            proxy([], [])

    def test_first_sixty(self):
        cases = json.loads((HERE / "cases.json").read_bytes())[:60]
        data = json.loads(SAVE.read_bytes())
        keys = {row["id"]: data[row["id"]] for row in cases}
        self.assertEqual(len(groups(cases, keys)), 54)
        self.assertEqual(sum(c["same_shape"] for c in cases), 37)
        self.assertEqual(sum("." in c["function"] for c in cases), 43)
        self.assertEqual(sum("None" in (c["old"]["default"], c["new"]["default"]) for c in cases), 36)
        self.assertEqual(sum(c["function"].endswith(".__init__") for c in cases), 24)

    def test_context(self):
        cases = json.loads((HERE / "cases.json").read_bytes())[:60]
        evidence = json.loads((HERE / "context.json").read_bytes())
        counts = summarize(cases, evidence)
        self.assertEqual(counts["same_body"], 7)
        self.assertEqual(counts["same_masked_function"], 7)
        self.assertEqual(counts["without_name_read"], 3)
        self.assertEqual(counts["none_default_with_comparison"], 17)
        self.assertEqual([key for key, row in evidence.items() if
                          row["old"]["masked"] == row["new"]["masked"]],
                         ["R005", "R011", "R018", "R030", "R032", "R049", "R058"])

    def test_context_mask(self):
        raw = "def fn(x: int=1):\n    'doc'\n    return x is None"
        entry = dict(def_line=1, line=1, default="1")
        ref = contrast(raw, "fn", "x", entry)
        changed = raw.replace("int=1", "str=None").replace("doc", "changed")
        self.assertEqual(ref, contrast(changed, "fn", "x", entry | {"default":"None"}))
        self.assertEqual(ref["none_comparisons"], [3])
        self.assertNotEqual(ref["body"], contrast(raw.replace("is", "is not"), "fn", "x", entry)["body"])
        with self.assertRaises(ValueError):
            contrast(changed, "fn", "x", entry)


if __name__ == "__main__":
    unittest.main()
