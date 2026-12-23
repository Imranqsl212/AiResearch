"""Synthetic tests only. No reviewer results or receipt files are needed."""
import csv
import io
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from . import packet as p


class PacketTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)/"response.csv"
        self.key = ("P01","S01")
        self.expected = {self.key:dict.fromkeys(p.LIMITS,0)}
        self.row = [*self.key,*self.expected[self.key].values()]

    def save(self,*rows):
        with self.path.open("w",newline="",encoding="utf8") as f:
            csv.writer(f).writerows([p.HEADER,*rows])

    def test_matching_and_different_counts(self):
        self.save(self.row)
        self.assertEqual(p.compare(self.path,self.expected),[])
        self.row[-1] = 1
        self.save(self.row)
        self.assertEqual(p.compare(self.path,self.expected),
                         [dict(profile="P01",site="S01",field="block_lost",returned=1,reference=0)])

    def test_missing_duplicates_and_formulas(self):
        for rows in [[], [self.row,self.row], [[*self.row[:-1],"=0"]],
                     [[*self.row[:-1],5]], [[*self.row[:-1],""]]]:
            self.save(*rows)
            with self.assertRaises(ValueError):
                p.compare(self.path,self.expected)

    def test_whitelist_and_no_results(self):
        q = dict(uid="U",site="S01",prompt="Test",values=["a","b"])
        r = dict(profile="P01",uid="U",finish="stop",raw='"B"')
        buf = p.package([q],[r],self.expected)
        with ZipFile(io.BytesIO(buf)) as z:
            self.assertEqual(set(z.namelist()),p.MEMBERS|{"SHA256SUMS"})
            row = z.read("return.csv").decode().splitlines()[1].split(",")
            self.assertEqual(row[2:],[""]*len(p.LIMITS))
            self.assertNotIn(b"gold",z.read("questions.jsonl"))
        with self.assertRaises(ValueError):
            p.package([dict(q,gold="A")],[r],self.expected)
        with self.assertRaises(ValueError):
            p.package([q],[dict(r,model="foo")],self.expected)
