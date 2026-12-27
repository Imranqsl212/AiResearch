"""Preserve author ordering, source roles and dates during offline reproduction."""
from copy import deepcopy
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

import registry as reg
from records import HERE, decode, sha, wire


class RegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bib = (HERE/"references.bib").read_text(encoding="utf8")
        cls.entries = reg.parse_entries(cls.bib)
        cls.rows = {r["key"]:r for r in map(decode,reg.RECEIPT.read_bytes().splitlines())}

    def test_coverage_and_old_discrepancy(self):
        result = reg.evaluate(self.entries,reg.RECEIPT)
        added = {"staats","maton","yin","liuorder"}
        latest = {"franc","defer","selcode"}
        earlier = set(self.entries)-added-latest
        self.assertEqual((len(earlier),sum(r["key"] not in added|latest for r in result)),(40,41))
        self.assertEqual(set(self.entries) & added,added)
        self.assertEqual(set(self.entries) & latest,latest)
        self.assertEqual([r["key"] for r in result if r["key"] in added|latest],list(reg.ADDITIONS))
        self.assertEqual((len(set(self.entries)-latest),sum(r["key"] not in latest for r in result)),(44,45))
        self.assertEqual((len(self.entries),len(result)),(47,46))
        self.assertEqual(self.entries["defer"]["doi"],"10.1145/3786582.3786845")
        self.assertEqual(self.entries["franc"]["number"],"11")
        self.assertEqual(self.entries["selcode"]["volume"],"306")
        before=[r for r in result if r["edition"]=="earlier"]
        self.assertEqual([(r["key"],r["checked_names"]) for r in before],
                         [("earlier_duplicates",6),("earlier_mining",6),("earlier_scam",5)])
        self.assertIn("differs",before[1]["scope"])

    def test_prior_receipts_are_unchanged(self):
        for path,n,pin in ((reg.RECEIPT,41,"09442aba12e320658d66caf0b328254a58b93b2ae4d9569c8bce77e52f428647"),
                           (reg.RECEIPT,45,"dd309c88f3a99ada8304ff6402e1e1e7a7c8f407c0973a2886949ff62c983d17"),
                           (reg.TITLE_CHECK,27,"3b179f71a9b65fec7a059aa196d517965fe65791ed1096788f526453a87ccb46"),
                           (HERE/"evidence/links.jsonl",88,"f3b30288ac519ce75630ac509a1deef568ded39f6ab96a789b8b0715c807a7d8"),
                           (HERE/"evidence/links.jsonl",80,"8850292226418e04662e86def9c11ebc4f1bcc7279cd9e16b45fae1e1bf7a58d")):
            self.assertEqual(sha(b"".join(path.read_bytes().splitlines(keepends=True)[:n])),pin)

    def test_dropped_subtitle_and_swapped_id(self):
        s=self.entries["staats"]
        self.assertEqual(s["title"],"Programs, tests, and oracles: the foundations of testing revisited")
        with self.assertRaisesRegex(ValueError,"title or year"):
            reg.evaluate(dict(self.entries,staats=dict(s,title=s["title"].split(":")[0])),reg.RECEIPT)
        records=list(self.rows.values())
        titles=reg.title_fields(records)
        self.assertEqual(len(set(titles)-{"defer"}),27)
        self.assertEqual(len(titles),28)
        self.assertEqual(titles["defer"],[])
        self.assertEqual({k for k,v in titles.items() if v},{"staats"})
        lines=list(map(decode,reg.TITLE_CHECK.read_bytes().splitlines()))
        with TemporaryDirectory() as td:
            bad=Path(td)/"mixed.jsonl"
            lines[0]["doi"]=lines[1]["doi"]
            bad.write_bytes(b"".join(wire(r)+b"\n" for r in lines))
            with self.assertRaisesRegex(ValueError,"title receipt"):
                reg.title_fields(records,bad)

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
