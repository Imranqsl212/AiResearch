"""Preserve author ordering, source roles and dates during offline reproduction."""
from copy import deepcopy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

import registry as reg
from records import HERE, decode, wire


class RegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bib = (HERE/"references.bib").read_text(encoding="utf8")
        cls.entries = reg.parse_entries(cls.bib)
        cls.rows = {r["key"]:r for r in map(decode,reg.RECEIPT.read_bytes().splitlines())}

    def test_coverage_and_old_discrepancy(self):
        result = reg.evaluate(self.entries,reg.RECEIPT)
        self.assertEqual((len(self.entries),len(result)),(33,34))
        before=[r for r in result if r["edition"]=="earlier"]
        self.assertEqual([(r["key"],r["checked_names"]) for r in before],
                         [("earlier_duplicates",6),("earlier_mining",6),("earlier_scam",5)])
        self.assertIn("differs",before[1]["scope"])

    def test_reordered_authors_and_pages(self):
        for k in ("barr","noisylaw"):
            row=self.entries[k]
            authors=" and ".join(reversed(row["author"].split(" and ")))
            with self.assertRaisesRegex(ValueError,"author order"):
                reg.check_fields(k,dict(row,author=authors),self.rows[k])
        with self.assertRaisesRegex(ValueError,"pages"):
            reg.check_fields("corrupt",dict(self.entries["corrupt"],pages="87--96"),self.rows["corrupt"])

    def test_preprint_date_does_not_overwrite_conference(self):
        key="ambig"
        row=self.entries[key]
        _,_,date=reg.check_fields(key,row,self.rows[key])
        self.assertEqual((date,row["year"]),(2025,"2026"))
        with self.assertRaisesRegex(ValueError,"proceedings"):
            reg.check_fields(key,dict(row,year=str(date)),self.rows[key])
        with self.assertRaisesRegex(ValueError,"version"):
            reg.check_fields(key,dict(row,url=row["url"][:-1]+"1"),self.rows[key])

    def test_duplicate_citations(self):
        with self.assertRaisesRegex(ValueError,"duplicate entry"):
            reg.parse_entries(self.bib.strip()+"\n\n"+self.bib)
        with self.assertRaisesRegex(ValueError,"duplicate field"):
            reg.parse_entries(self.bib.replace("  author =", '  year = {1990},\n  author =',1))
        with TemporaryDirectory() as tmp:
            data=list(self.rows.values())
            file=Path(tmp)/"registry.jsonl"
            file.write_bytes(b"".join(wire(d)+b"\n" for d in [data[1], *data[1:]]))
            with self.assertRaisesRegex(ValueError,"coverage"):
                reg.evaluate(self.entries,file)

    def test_doi_projection(self):
        entry=self.rows["corrupt"]
        source=deepcopy(entry["fields"])
        source["abstract"]="unused"
        source["author"][0]["affiliation"]=["unused"]
        self.assertEqual(reg.project(wire({"message":source}),entry["doi"]),entry["fields"])
        with self.assertRaisesRegex(ValueError,"resolved DOI"):
            reg.project(wire({"message":source}),self.rows["barr"]["doi"])


if __name__=="__main__":
    unittest.main()
