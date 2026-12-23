"""Synthetic protocol checks. No downloaded archives, model calls or network."""
import ast
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tarfile
import tempfile
import unittest

from . import external as e


def expression(text):
    return ast.parse(text, mode="eval").body


def project(repo, *fixtures):
    _, result = e.score_a({fixture: [None] for fixture in fixtures})
    return dict(repo=repo, **result)


class SourceRules(unittest.TestCase):
    def test_paths(self):
        for path in ("test/abc.py", "app/tests/nested/item.py", "abc/test_json.py", "api_test.py"):
            self.assertTrue(e.file_ok(path), path)
        for path in ("tests.py", "testing/a.py", "tests/data.txt", "test_a.py.bak", "app/a.py"):
            self.assertFalse(e.file_ok(path), path)

    def test_comparisons(self):
        source = """
assert r.content == b'[' b'1]'
assert '[2]' == r.body
self.assertEqual('[]', r.get_data(), "diagnostic")
assertEquals(r.data, '{}')
assert r.text == '[3]', 'msg'
assert r.get_data(as_text=True) == '[]'
assert r.body != '[]'
assert r.body == '[]' == other
assert r.text.strip() == '[]'
assert r.response == '[1]'
assertEqual(ignore, ignore, r.body)
"""
        accepted = {(kind, e.expected(node)) for k, kind, node in e.candidates(ast.parse(source))
                    if k == "A"}
        self.assertEqual(accepted, {("content", b"[1]"), ("body", b"[2]"),
                                    ("get_data", b"[]"), ("data", b"{}"), ("text", b"[3]")})

    def test_expectations_preserve_bytes(self):
        raw = '  {"a":"é"}\n'.encode()
        self.assertEqual(e.expected(ast.Constant(raw)), raw)
        self.assertEqual(e.expected(ast.Constant(raw.decode())), raw)
        for value in (b"\xff", b'"scalar"', b'{"k":{"v":1,"v":2}}', b'[NaN]',
                      b'[1e500]', b'["\\ud800"]', b"{", b"[] trailing"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                e.expected(ast.Constant(value))
        for text in ("payload", "f'[]'", "'[' + ']'"):
            with self.assertRaises(ValueError):
                e.expected(expression(text))

    def test_size_is_utf8_bytes(self):
        obj = ["é" * 2046]  # array delimiters and two quotes add four bytes
        raw = e.compact(obj)
        self.assertEqual(len(raw), 4096)
        self.assertEqual(e.request(expression(repr(obj))), raw)
        self.assertEqual(e.expected(ast.Constant(raw)), raw)
        with self.assertRaises(ValueError):
            e.request(expression(repr([obj[0] + "x"])))
        with self.assertRaises(ValueError):
            e.expected(ast.Constant(b" " + raw))

    def test_literal_json_keyword(self):
        tree = ast.parse("""
client.post('/', json={'b': [True, None], 'a': -1})
client.options(json=[])
client.get(data=[])
post(json=[])
client.send(json=[])
""")
        found = [(name, e.request(expr)) for k, name, expr in e.candidates(tree) if k == "B"]
        self.assertCountEqual(found, [("post", b'{"b":[true,null],"a":-1}'), ("options", b"[]")])
        for value in ("1", "None", "[b'x']", "[('x',)]", "[{1}]", "[1e500]", "{1: 2}",
                      "[{'a': 1, 'a': 2}]", "{**x}", "[*x]", "[value]", r"['\udfff']"):
            with self.subTest(value=value), self.assertRaises((ValueError, TypeError)):
                e.request(expression(value))

    def test_archive_metadata_and_deduplication(self):
        source = b"raise RuntimeError()\nassert r.body == b'[]'\nclient.post(json=[2])\n"
        files = {"tests/a.py": source, "test_b.py": source, "app/api.py": source,
                 "test/bad.py": b"def \n", "tests/huge.py": b" " * (512 * 1024 + 1)}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fixture.tar.gz"
            with tarfile.open(path, "w:gz", format=tarfile.PAX_FORMAT,
                              pax_headers={"comment": "a" * 40}) as archive:
                for name, data in files.items():
                    item = tarfile.TarInfo("project-tag/" + name)
                    item.size = len(data)
                    archive.addfile(item, BytesIO(data))
                link = tarfile.TarInfo("project-tag/tests/link.py")
                link.type = tarfile.SYMTYPE
                link.linkname = "a.py"
                archive.addfile(link)
            info, recovered, failures = e.extract(path, "example/project", "tag")
        self.assertEqual(info["commit"], "a" * 40)
        self.assertEqual((info["files"], info["files_oversize"], info["files_parse_failed"]), (3, 1, 1))
        self.assertEqual(failures[0]["path"], "test/bad.py")
        for panel, payload, line in (("A", b"[]", 2), ("B", b"[2]", 3)):
            self.assertEqual((info[panel+"_occurrences"], info[panel+"_unique"]), (2, 1))
            for record in recovered[panel][payload]:
                self.assertEqual(record[1], line)
                self.assertEqual(record[-1], sha256(source).hexdigest())


class GroupedDecision(unittest.TestCase):
    def test_key_order_group_held_out_together(self):
        a, b, c = b'{"a": 1, "b": 2}', b'{"b": 2, "a": 1}', b'[1,2]'
        rows, stats = e.score_a({a: [1], b: [1], c: [1]})
        self.assertEqual((stats["n"], stats["groups"]), (3, 2))
        for row in rows:
            if row["fixture"] == e.sha(c):
                self.assertEqual((row["train_L_errors"], row["train_C_errors"], row["choice"]), (0, 2, "L"))
            else:
                self.assertEqual((row["train_L_errors"], row["train_C_errors"], row["choice"]), (1, 0, "C"))
        self.assertEqual((stats["lost"], stats["gained"], stats["oracle_errors"]), (1, 0, 0))
        self.assertNotEqual(e.group([1, 2]), e.group([2, 1]))

    def test_ties_and_occurrences(self):
        rows, r = e.score_a({b"[1, 2]": [0] * 50, b"[2, 3]": [0], b"[3,4]": [0]})
        self.assertEqual((r["n"], r["train_ties"], r["compact_selected"]), (3, 2, 2))
        self.assertEqual((r["adaptive_errors"], r["tie_L_errors"]), (3, 1))
        self.assertEqual(sum(x["occurrences"] for x in rows), 52)
        self.assertEqual(project("x", b" [] ", b"[1,2]")["both_candidates_fail"], 1)

    def test_ineligible_and_zero_gain(self):
        small = project("single", b"[]", b" [] ")
        self.assertFalse(small["eligible"])
        self.assertIsNone(small["reduction_pp"])
        self.assertEqual(e.aggregate_a([small])["decision"], "inconclusive")
        first, second = (project(name, b"[]", b"{}") for name in ("a", "b"))
        self.assertEqual(e.aggregate_a([first, small])["decision"], "inconclusive")
        self.assertEqual(e.aggregate_a([first, second, small])["decision"], "not met")

    def test_equal_project_weight_and_deletion(self):
        a = project("a", b"[1, 2]", b"[3, 4]")
        b = project("b", b'{"a": 1, "b": 2}', b'{"b": 2, "a": 1}', b"[1,2]")
        out = e.aggregate_a([a, b])
        self.assertEqual(out["decision"], "met")
        self.assertAlmostEqual(out["mean_reduction_pp"], 100/3)
        self.assertEqual(out["pooled_reduction_pp"], 20)
        self.assertAlmostEqual(out["deletion"]["a"], -100/3)
        self.assertEqual(out["deletion"]["b"], 100)
        self.assertAlmostEqual(out["q025_pp"], -100/3)
        self.assertEqual(out["q975_pp"], 100)


class RequestPanel(unittest.TestCase):
    def test_round_robin_digest_order_and_cap(self):
        many = {str([i]).encode(): [] for i in range(201)}
        projects = {"z": many, "b": {b"[]": []}, "a": {}}
        order = sorted(many, key=lambda raw: sha256(raw).digest())
        self.assertEqual(e.select_b(projects), [("b", b"[]")] + [("z", v) for v in order[:199]])
        self.assertEqual(e.select_b(projects, 1), [("b", b"[]")])
        self.assertEqual(e.select_b({}), [])

    def test_ablation_and_overlap(self):
        raw = [b"[1,2]", '["é"]'.encode(), b'{"a":1,"b":2}', b'{"b":2,"a":1}', b"[]"]
        rows = [e.score_b(str(i), r, 1) for i, r in enumerate(raw)]
        totals = e.aggregate_b(rows)
        self.assertEqual((totals["n"], totals["distinct_sorted"]), (5, 4))
        self.assertEqual((totals["byte_diff"], totals["decoded_diff"]), (4, 0))
        self.assertEqual((totals["space_diff"], totals["escape_diff"]), (3, 1))
        self.assertEqual(rows[1]["legacy_bytes"] - rows[1]["compact_bytes"], 4)


if __name__ == "__main__":
    unittest.main()
