"""Mutation checks for addresses in offline review packets."""
import tempfile
from pathlib import Path
import unittest
import zipfile
from .links import from_archive, inspect_links


class ReviewLinks(unittest.TestCase):
    def setUp(self):
        self.files = {"index.md":b"", "guide/note.md":b"# The guide\n<a id='item'></a>\n",
                      "guide/out.html":b'<h1 id="screen">Panel</h1>', "entry.py":b"1\n2\n3\n"}

    def check_link(self,link):
        self.files["index.md"] = f"[open]({link})".encode()
        return inspect_links(self.files,self.files.__getitem__)

    def test_relative(self):
        for link in ("guide/","guide/note.md","guide/../entry.py"):
            self.assertEqual(self.check_link(link),(1,0))
        for link in ("guide/note.md#the-guide","guide/note.md#item","guide/out.html#screen",
                     "entry.py#L2","entry.py#L1-L3","guide/note.md#%69tem"):
            self.assertEqual(self.check_link(link),(1,1))

    def test_stale(self):
        for link in ("guide/note.md#the-guides","guide/out.html#none","entry.py#L0",
                     "entry.py#L1-L4","entry.py#L2-L1","guide/#item","missing.py",
                     "Guide/note.md","../entry.py","%2ffolder","//host/foo","file:///example"):
            with self.subTest(link=link), self.assertRaises(ValueError):
                self.check_link(link)

    def test_zipped(self):
        self.files["guide/note.md"] += b"[Back](#item) [Info](https://example.org) ![A](../entry.py)"
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/"example.zip"
            with zipfile.ZipFile(path,"w") as z:
                for name,data in self.files.items():
                    z.writestr(name,data)
            self.assertEqual(from_archive(path),(2,1))
