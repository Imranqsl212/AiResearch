"""Offline position-map controls. No TeX installation or PDF reader required."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from claims import typeset
import print_map as m
from records import decode, file_hash, tabulate


class TestAbstract(unittest.TestCase):
    def text(self, n):
        return r"\begin{abstract}" + " word"*(n-1) + r" \xval{risk/all:2}\%\end{abstract}"

    def test_both_word_counts(self):
        for n in (150, 200):
            m.check_abstract(self.text(n), "word "*n)
        for n in (149, 201):
            with self.assertRaisesRegex(ValueError, "source abstract length"):
                m.check_abstract(self.text(n))
            with self.assertRaisesRegex(ValueError, "PDF abstract length"):
                m.check_abstract(self.text(180), "word "*n)

    def test_structure_and_prose(self):
        text = self.text(180)
        for extra in ("\n \n", r" \par ", " $1+1$ ", r"\cite{a}", r"\[a\]", "% comment"):
            with self.subTest(extra=extra), self.assertRaisesRegex(ValueError, "single paragraph"):
                m.check_abstract(text.replace("word", "word"+extra, 1))
        for bad in ("", text*2, text[:-1], r"\end{abstract}\begin{abstract}"):
            with self.assertRaisesRegex(ValueError, "missing or duplicate"):
                m.check_abstract(bad)


class TestPrintMap(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=m.values()
        cls.proof=decode(m.FILE.read_bytes())

    def test_occurrence_order_and_table(self):
        records=m.ledger(self.rows,self.proof)
        self.assertEqual([r["occurrence"] for r in records],list(range(1,len(records)+1)))
        self.assertEqual(Counter(r["pdf"] for r in records),{"manuscript.pdf":376,"appendix.pdf":1774})
        before_endpoint=[r for r in records if not r["key"].startswith("loader_endpoint/")]
        self.assertEqual(Counter(r["pdf"] for r in before_endpoint),{"manuscript.pdf":375,"appendix.pdf":1770})
        prior_scope=[r for r in before_endpoint if r["claim"]!="caller_scope"]
        self.assertEqual(Counter(r["pdf"] for r in prior_scope),{"manuscript.pdf":370,"appendix.pdf":1766})
        before=[r for r in prior_scope if r["claim"]!="release_probe"]
        self.assertEqual(Counter(r["pdf"] for r in before),{"manuscript.pdf":367,"appendix.pdf":1762})
        previous=[r for r in before if r["claim"]!="operation_stress"]
        self.assertEqual(Counter(r["pdf"] for r in previous),{"manuscript.pdf":364,"appendix.pdf":1757})
        prior=[r for r in previous if r["claim"]!="caller_target"]
        self.assertEqual(Counter(r["pdf"] for r in prior),{"manuscript.pdf":357,"appendix.pdf":1750})
        self.assertEqual(Counter(r["pdf"] for r in prior if r["claim"]!="response"),
                         {"manuscript.pdf":353,"appendix.pdf":1741})
        self.assertEqual(Counter(r["pdf"] for r in prior if r["claim"] not in ("response","referral")),
                         {"manuscript.pdf":353,"appendix.pdf":1695})
        self.assertEqual(Counter(r["pdf"] for r in prior if
                         r["claim"] not in ("sorting","reader_bound","historical_link","referral","response")),
                         {"manuscript.pdf":345,"appendix.pdf":1625})
        cells=[r for r in records if r["source"]==m.TABLE]
        self.assertEqual(len(cells),360)
        self.assertEqual({(r["claim"],r["page"]) for r in cells},{("roster",3)})
        self.assertEqual(tabulate(records),m.CSV.read_bytes())

    def test_review_counts_include_unmarked_pages(self):
        for name, size in (("manuscript", 12), ("appendix", 17)):
            m.check_review_pages(name, size)
            for wrong in (size-1, size+1):
                with self.assertRaisesRegex(ValueError, "PDF page count"):
                    m.check_review_pages(name, wrong)

    def test_stale_or_conflicting_author_note(self):
        original=(m.HERE/"AUTHOR_REVIEW.md").read_text(encoding="utf8")
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"note.md"
            for bad in ("", original*2, original.replace("with 17 pages", "with 16 pages"),
                        original.replace("with 17 pages", "with zero pages")):
                path.write_text(bad, encoding="utf8")
                with self.assertRaises(ValueError):
                    m.check_review_pages("appendix", 17, note=path)

    def test_only_scratch_instrumented(self):
        with TemporaryDirectory() as tmp:
            p=Path(tmp)
            before=m.identities()
            m.instrument(p,self.rows)
            self.assertEqual(before,m.identities())
            self.assertEqual(sum((p/n).read_text().count(r"\locateval{") for n in m.TEX),len(self.rows))
            self.assertEqual(file_hash(p/"results/values.tex"),before["results/values.tex"])

    def test_shipout_is_not_source_order(self):
        log="XBEGIN2:4,5,6. XEND2:7,5,6.\nXBEGIN1:2,3,8. XEND1:4,3,8."
        self.assertEqual(list(m.positions(log)),[(1,[8,2,3,4]),(2,[6,4,5,7])])
        for broken in (log+log, log.replace("END1","END3"), log.replace("4,3,8","4,3,9"),
                       log.replace("4,3,8","4,4,8"), log.replace("4,3,8","1,3,8")):
            with self.assertRaises(ValueError):
                list(m.positions(broken))

    def test_tampered_layout(self):
        for problem in ("duplicate","missing","negative","transform","changed pdf"):
            bad=deepcopy(self.proof)
            if problem=="duplicate":
                bad["positions"][1]=bad["positions"][0]
            elif problem=="missing":
                bad["positions"].pop()
            elif problem=="negative":
                bad["positions"][0][2]=-1
            elif problem=="transform":
                bad["resize"][1][1]="1"
            else:
                bad["pins"]["output/pdf/appendix.pdf"]="0"*64
            with self.assertRaises(ValueError):
                m.ledger(self.rows,bad)

    def test_grouping_requires_integer(self):
        self.assertEqual(typeset(10000,"g"),"10,000")
        for x in ("1.5","1,200",0.5):
            with self.assertRaisesRegex(ValueError,"integer"):
                typeset(x,"g")

    def test_printed_strings(self):
        for x,expected in (("-1.25","-1.25"), ("a_b","a_b"), ("''","''"),("5/16","5/16")):
            self.assertEqual(m.visible(typeset(x,"")),expected)


if __name__=="__main__":
    unittest.main()
