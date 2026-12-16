"""Mutation checks on reference data. No network or separate archive cache required."""
from copy import deepcopy
import unittest

from . import verify as audit
from .history import fingerprint


class TestLineage(unittest.TestCase):
    def test_report_and_account_counts(self):
        data = audit.verify()
        self.assertEqual(data, audit.read("lineage/report.json"))
        self.assertEqual(len(data["tasks"]), 64)
        self.assertEqual(len(data["projects"]), 29)
        self.assertEqual(data["github_accounts"], {"User": 8, "Organization": 19})
        self.assertEqual(data["common_github_owners"], [["github.com/pallets/click", "github.com/pallets/jinja"]])
        self.assertEqual(data["sizes"]["examples"], [1140, 1131])
        self.assertEqual(data["duplicates"]["files"],
                         [["C37.1", "C38.1"], ["C47.1", "C48.1", "C49.1"]])
        self.assertEqual(data["duplicates"]["paired_table"], [])

    def test_all_locators_point_to_actual_data(self):
        records = audit.read("lineage/report.json")
        for uid, task in records["tasks"].items():
            for j, locator in enumerate(task["locators"]):
                filename, path = locator.split("#")
                self.assertTrue(filename.startswith("/paper/astra_next/"))
                value = audit.read(filename.removeprefix("/paper/astra_next/"))
                for key in path[1:].split("/"):
                    value = value[int(key)] if isinstance(value, list) else value[key]
                if uid.startswith("M"):
                    self.assertTrue(value["body"].startswith("def " + task["mechanism"] + "("))
                else:
                    self.assertIsInstance(value, str)
                    self.assertTrue(path.endswith(f"/files/{j}"))

    def test_repository_alias_and_path(self):
        clean = audit.normalized("https://github.com/Pallets/Click.git/")
        self.assertEqual(clean, audit.normalized("https://github.com/pallets/click"))
        with self.assertRaisesRegex(ValueError, "owner and repository"):
            audit.normalized("https://github.com/pallets/click/blob/main")
        self.assertEqual(audit.normalized("https://sqlite.org/src/"), "sqlite.org/src")

    def test_fork_or_repository_id_collision(self):
        data = audit.read("lineage/public.json")
        a, b = list(data)[:2]
        for field, value in (("fork", True), ("parent", b), ("id", data[b]["id"]), ("name", b)):
            changed = deepcopy(data)
            changed[a][field] = value
            with self.assertRaises(ValueError):
                audit.public_ids(changed)

    def test_historical_reuse_checks_body_label_and_order(self):
        history = audit.read("lineage/history.json")
        for key in ("files", "contracts", "examples"):
            tasks = audit.read("cases/initial.json")
            rows = tasks[0][key]
            if key == "examples":
                rows[0]["input"] = dict(reversed(list(rows[0]["input"].items())))
            else:
                rows.reverse()
            with self.assertRaisesRegex(ValueError, "pilot changed"):
                list(audit.prior(tasks, history))
        self.assertNotEqual(fingerprint([True]), fingerprint([1]))

    def test_definition_and_statement_comparisons_are_distinct(self):
        a = audit.signatures("def transform(x=True):\n    return x\n", "Python")
        b = audit.signatures('def transform(x=False):\n    """doc"""\n    return x\n', "Python")
        self.assertNotEqual(a[1], b[1])
        self.assertEqual(a[2:], b[2:])
        c = audit.signatures("def transform(x=False):\n    return not x\n", "Python")
        self.assertNotEqual(a[2], c[2])

    def test_braces_and_comment_markers_in_strings(self):
        source = 'export async function transform(x) {\n return "} // x";\n}\n'
        one = audit.signatures(source, "JS")
        changed = audit.signatures(source.replace("x\"", "y\""), "JS")
        self.assertNotEqual(one[2], changed[2])
        self.assertEqual(one[3], changed[3])
        with self.assertRaisesRegex(ValueError, "unbalanced"):
            audit.signatures(source[:-2], "JS")

    def test_archive_link_mutations(self):
        history = audit.read("lineage/history.json")
        receipts = audit.read("lineage/archives.json")
        receipts["python"]["releases"]["M03-1"]["license"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "archive links"):
            audit.archive_links(history, receipts)
        receipts["javascript"]["qs"]["license"] = "other"
        with self.assertRaisesRegex(ValueError, "npm release"):
            audit.archive_links(history, receipts)


if __name__ == "__main__":
    unittest.main()
