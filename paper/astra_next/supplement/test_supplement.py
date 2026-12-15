"""Validate claims across facing tables, section links and saved content."""
import json
import re
from unittest import TestCase

from .compose import compose, markdown
from .schema import HERE, Sheet, read


class SupplementTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sheets = compose()
        cls.index = {p["id"]:p for p in cls.sheets}
        cls.markdown = markdown(cls.sheets)

    def table(self, key, pos=0):
        tables = [b["data"] for b in self.index[key]["blocks"] if b["kind"]=="table"]
        return tables[pos][1:]

    def test_archived(self):
        self.assertEqual(self.markdown.encode(), (HERE/"notes.md").read_bytes())
        self.assertEqual(self.sheets, json.loads((HERE/"pages.json").read_bytes()))

    def test_guide(self):
        ix = [r["page"] for r in self.sheets]
        self.assertEqual(ix,list(range(1, len(ix)+1)))
        anchors = re.findall(r'<a id="s-([^"]+)"></a>', self.markdown)
        self.assertEqual(anchors, list(self.index))
        pages = []
        for block in self.index["guide"]["blocks"]:
            for key, start, end, label, _ in block.get("rows", []):
                self.assertEqual(self.index[key]["page"], start)
                self.assertIn("](#s-"+key+")",self.markdown)
                for n in range(start,end+1):
                    self.assertEqual(self.sheets[n-1]["label"], label)
                    pages.append(n)
        self.assertEqual(ix[1:],pages)

    def test_pairing(self):
        for x,y in zip(self.table("panel"),self.table("contexts")):
            self.assertEqual(x[:2], y[:2])
            self.assertEqual(int(x[2]), 480+int(x[4])-int(x[3]))
            self.assertEqual(int(x[2]), sum(map(int,y[2:6])))
            self.assertEqual(int(x[2]), int(y[6])+int(y[7]))
            omitted = [int(x[2])-int(v) for v in y[2:6]]
            self.assertEqual(y[-1],f"{min(omitted)}–{max(omitted)}")
        for p in self.table("producer"):
            self.assertEqual(int(p[7].replace("−","-")),int(p[4])-int(p[3])+int(p[5])-int(p[6]))
        for p in self.table("producer",1):
            self.assertEqual(int(p[2])+int(p[3]), int(p[4])+int(p[5]))
            self.assertEqual(int(p[4])-int(p[5]),int(p[6].replace("−","-")))

    def test_inventory(self):
        observed = [sum(int(n) for row in self.table("exposure") for n in row[i].split(" + "))
                    for i in range(1,6)]
        self.assertEqual(observed,[63,108,680,97,26])
        rows = self.table("faults")
        self.assertEqual([sum(int(r[k]) for r in rows[:-1]) for k in range(1,6)],
                         list(map(int,rows[-1][1:])))
        self.assertEqual(sum(int(x[-1])>0 for x in rows[:-1]),9)

    def test_mass(self):
        for row in self.table("delivery"):
            self.assertEqual(int(row[3]), 2*int(row[4]))
        self.assertEqual(sum(int(row[3]) for row in self.table("delivery")),720)
        for row in self.table("mass"):
            self.assertEqual(int(row[1])+int(row[2]),2*int(row[3]))

    def test_bad_shape(self):
        p = Sheet("x","audit","Example","Lead",["Makefile","replay.py"])
        with self.assertRaises(ValueError):
            p.table("Bad",["a","b"],[(1,)])
        with self.assertRaises(ValueError):
            p.record(1)
