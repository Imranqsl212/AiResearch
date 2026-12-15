"""Validate machine-readable evidence and text exports with corruption controls."""
from copy import deepcopy
from pathlib import Path
import re
from unittest import TestCase

from . import catalog, crosswalk
from .__main__ import markdown
from .register import pointer
from ..record import ROOT, obj_hash
from ..consistency_edit.trace import read

HERE = Path(__file__).resolve().parent


class Claims(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = catalog()
        cls.index = read((ROOT/"article/index.json").read_bytes())

    def test_public_sources(self):
        with_paths = {}
        for name,item in self.rows.items():
            self.assertEqual(name,item["id"])
            self.assertTrue(item["command"].startswith("python3 -B -S -m paper.astra"))
            self.assertTrue(item["evidence"])
            self.assertGreater(item["denominator"],0)
            for e in item["evidence"]:
                path = ROOT.parents[1]/e["output"]
                self.assertTrue(path.is_file() and path.is_relative_to(ROOT.parent))
                if path not in with_paths:
                    with_paths[path] = read(path.read_bytes())
                self.assertEqual(obj_hash(pointer(with_paths[path],e["key"])),e["sha256"])
        links = re.findall(r"\]\(([^)]+)\)",markdown(self.rows))
        self.assertGreater(len(links),len(self.rows))
        for link in links:
            self.assertTrue((HERE/link).is_file(),link)

    def test_cell_coverage(self):
        order = self.index["order"]
        self.assertEqual(crosswalk(order),self.index["claims"])
        extra = deepcopy(order)
        extra["figure"].append("unused")
        with self.assertRaises(ValueError):
            crosswalk(extra,self.rows)
        with self.assertRaises(ValueError):
            crosswalk(order,{k:v for k,v in self.rows.items() if k!="histogram" and k!="four_reads"})

    def test_exact_export(self):
        self.assertEqual(markdown(self.rows).encode(),(HERE/"README.md").read_bytes())
        self.assertEqual(self.rows,read((HERE/"ledger.json").read_bytes()))

    def test_pointers(self):
        self.assertEqual(pointer({"a/":{"~":[0,3]}},"/a~1/~0/1"),3)
        with self.assertRaises(ValueError):
            pointer({"x":3},"x")
        with self.assertRaises(KeyError):
            pointer({"x":3},"/y")
