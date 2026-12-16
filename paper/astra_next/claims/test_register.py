"""Validate machine-readable evidence and text exports with corruption controls."""
from copy import deepcopy
import gzip
from pathlib import Path
import re
from urllib.parse import unquote
from unittest import TestCase

from . import catalog, crosswalk
from .__main__ import markdown
from .browser import reader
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
                    opener = gzip.open if path.name.endswith(".json.gz") else open
                    with opener(path,"rb") as fp:
                        with_paths[path] = read(fp.read())
                self.assertEqual(obj_hash(pointer(with_paths[path],e["key"])),e["sha256"])
        links = re.findall(r"\]\(([^)]+)\)",markdown(self.rows))
        self.assertGreater(len(links),len(self.rows))
        for link in links:
            self.assertTrue((HERE/link).is_file(),link)

    def test_searchable_edition(self):
        markup = reader(self.rows,self.index["order"])
        self.assertEqual(markup.encode(), (HERE/"index.html").read_bytes())
        ids = re.findall(r'\bid="([^"]+)"',markup)
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual({k[6:] for k in ids if k.startswith("claim-")},set(self.rows))
        for link in re.findall(r'href="([^"]+)"',markup):
            if link.startswith("#"):
                self.assertIn(link[1:],ids)
            else:
                path = (HERE/unquote(link)).resolve()
                self.assertTrue(path.is_relative_to(ROOT.parent) and path.is_file(),link)
        for row in self.rows.values():
            for e in row["evidence"]:
                self.assertIn(e["sha256"],markup)
        bad = deepcopy(self.rows)
        bad["display"]["evidence"][0]["output"] = "paper/astra/../../hidden.txt"
        with self.assertRaises(ValueError):
            reader(bad,self.index["order"])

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
