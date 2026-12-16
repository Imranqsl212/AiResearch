"""Static pytest extraction, comparison and integrity guards."""
import ast
from copy import deepcopy
from io import BytesIO
import tarfile
import unittest
from unittest.mock import MagicMock, patch

from . import ROOT, digest, parse
from .archive import functions, parameter, public_files
from .fixtures import Example
from .public import check_binding, inspect_public


class PublicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.facts = parse((ROOT / "exposure/public_facts.json").read_bytes())
        cls.refs = parse((ROOT / "trees/references.json").read_bytes())
        cls.trees = parse((ROOT / "trees/tree_index.json").read_bytes())
        cls.cases = {c["id"]: c for c in parse((ROOT / "upstream/cases.json").read_bytes())}

    def test_missing_node_or_revision_hash(self):
        revision = "U03-0"
        for field in ("tree_sha256", "nodes_sha256", "called", "spans", "files"):
            raw = deepcopy(self.facts[revision])
            raw[field] = {} if isinstance(raw[field], dict) else ""
            with self.assertRaises(ValueError):
                check_binding(raw, revision, self.refs[revision], self.trees[revision])

    def test_injected_example_changes_only_exact_typed_call_and_value(self):
        for source, answer, expected in [
            ('camelize("Camel_Case")', "'CamelCase'", 1),
            ('camelize("Camel_Case", True)', "'CamelCase'", 0),
            ('camelize("Camel_Case")', "'camelCase'", 0),
            ('camelize("CamelCase")', "'CamelCase'", 0),
            ('camelize(other())', "'CamelCase'", 0),
        ]:
            docs = [[Example(1, 1, 2, source, answer)], []]
            report = inspect_public(self.cases["U03"], docs, {}, self.facts, self.refs, self.trees)
            stats = report["revisions"]["U03-0"]["counts"]
            self.assertEqual(stats["result_doc_word"], 1)
            self.assertEqual(stats["same_displayed_call_value"], expected)

    def test_iterator_and_wrapper_are_never_direct(self):
        for uid, kind, n in [("U04", "iterator", 1), ("U07", "wrapper", 1), ("U09", "wrapper", 13),
                             ("U06", "template", 9), ("U05", "raises", 1)]:
            rows = [d for k, d in self.facts[uid + "-0"]["called"].values() if k == kind]
            self.assertEqual(len(rows), n)
            self.assertFalse(any("call" in item for data in rows for item in data))

    def test_qualified_names_and_dynamic_params(self):
        raw = b"class A:\n def test_basic(self): pass\nclass B:\n def test_basic(self): pass\n"
        self.assertEqual(set(functions(raw)), {"A::test_basic", "B::test_basic"})
        node = ast.parse("@pytest.mark.parametrize('p', [(run(), 1)])\ndef test_p(p): pass").body[0]
        with self.assertRaises(ValueError):
            parameter(node, "x-1")

    def test_memory_only_tar_guards(self):
        commit = "0" * 40
        body = b"raise AssertionError('never execute file')\n"
        module = "sample.py"
        folder = MagicMock()
        path = folder.__truediv__.return_value
        path.is_file.return_value = True
        path.is_symlink.return_value = False
        tree = dict(commit=commit, path=module, module_sha256=digest(body),
                    tree_sha256=digest(f"{digest(body)}  {module}\n"))

        def read(names, pin):
            memory = BytesIO()
            with tarfile.open(fileobj=memory, mode="w:gz") as writer:
                for name in names:
                    item = tarfile.TarInfo(f"sample-{commit}/{name}")
                    item.size = len(body)
                    writer.addfile(item, BytesIO(body))
            memory.seek(0)
            with tarfile.open(fileobj=memory, mode="r:gz") as archive:
                with patch("tarfile.open", return_value=archive):
                    return public_files(folder, pin, {module})

        self.assertEqual(read([module], tree), {module: body})
        for names, pin in [([module, module], tree), (["../sample.py"], tree),
                           ([module], dict(tree, tree_sha256="wrong"))]:
            with self.assertRaises(ValueError):
                read(names, pin)


if __name__ == "__main__":
    unittest.main()
