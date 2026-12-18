"""Checkout-only tests for the author materials and both delivery formats."""
import json
import re
import unittest
from unittest.mock import patch

from ..distribution.packing import inventory, key, unpack
from ..distribution import bundle
from . import metadata, source, tex, upstream
from .source import ROOT, TEXT, HERE, OUTPUT


def read(path):
    return path.read_text(encoding="utf-8")


class ArticleSources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.meta = json.loads((TEXT/"metadata.json").read_bytes())
        cls.review = unpack((HERE/"sources-review.zip").read_bytes())

    def edited(self, before, after):
        body = self.review["review.tex"]
        self.assertIn(before, body)
        return {**self.review, "review.tex": body.replace(before, after)}

    def reject(self, changed, reason):
        with self.assertRaisesRegex(ValueError, reason):
            source.validate("review", changed, self.meta)

    def test_sources_are_complete(self):
        packets = {}
        for name, filename in source.SOURCES.items():
            packets[filename] = (HERE/filename).read_bytes()
            files = unpack(packets[filename])
            self.assertEqual(files, source.read_edition(name))
            self.assertEqual(len(files), 5)
        self.assertEqual(inventory(packets), (HERE/"SOURCES.sha256").read_bytes())
        self.assertEqual(len(tex.pins()), 403)

    def test_cannot_swap_figures(self):
        a, b = "figures/decision.pdf", "figures/tradeoff.pdf"
        self.reject({**self.review, a:self.review[b], b:self.review[a]}, "wrong figure content")
        self.reject(self.edited(a.encode(), b.encode()), "wrong figure paths")

    def test_missing_and_unlisted_reads(self):
        self.reject({k:v for k,v in self.review.items() if k != "VERA-NOTICE.txt"}, "roster")
        self.reject({**self.review, "draft.md":b"draft"}, "roster")
        self.reject(self.edited(b"\\end{document}", b"\\input{extra}\n\\end{document}"),
                    "external dependency")

    def test_review_pdf_fields_and_comments(self):
        self.reject(self.edited(b"pdfauthor={Anonymous authors}", b"pdfauthor={Staff}"),
                    "invalid author")
        for marker, reason in ((self.meta["authors"][0], "author identifiers"),
                               (self.meta["repository"], "author identifiers"),
                               ("user@example.org", "contact information"),
                               ("/home/example/draft.tex", "workstation path")):
            with self.subTest(reason=reason):
                tex = self.review["review.tex"] + b"\n% " + marker.encode()
                self.reject({**self.review, "review.tex":tex}, reason)

    def test_byline_cannot_move_into_review_sources(self):
        named = source.read_edition("article")
        self.reject({**self.review, "review.tex":named["article.tex"]}, "author identifiers")


class EditorialRecord(unittest.TestCase):
    def test_no_unsupported_fields(self):
        meta, people, abstract = metadata.details()
        draft = json.loads((HERE/"deposit-draft.json").read_bytes())
        self.assertEqual(draft["creators"], people)
        self.assertEqual(draft["title"], meta["title"])
        self.assertEqual(draft["description"], abstract)
        self.assertIn("No deposit or DOI", draft["status"])
        self.assertEqual({k for p in people for k in p}, {"familyName","givenName"})
        self.assertFalse({"doi","affiliation","orcid","license","funding","publisher",
                          "contact","publicationDate"} & set(draft))
        citation = read(ROOT/"CITATION.cff")
        self.assertEqual(citation.encode(), metadata.cff(meta, people))
        self.assertFalse(re.search(r"(?m)^\s*(doi|orcid|affiliation|license|email):", citation))
        self.assertIn("Pending author confirmation", read(HERE/"DATASET.txt"))

    def test_inverted_authorship_fails(self):
        orig = read(metadata.WORKSPACE/"CITATION.cff")
        with patch.object(type(ROOT), "read_text", return_value=orig.replace(
                          "  - family-names:", "  - omitted:", 1)):
            with self.assertRaisesRegex(ValueError, "author record"):
                metadata.details()

    def test_draft_account_and_claims(self):
        authors = ROOT/"author"
        letter = read(authors/"COVER-LETTER.md")
        decision = read(authors/"DECISION.md")
        statement = read(authors/"NOVELTY.txt")
        self.assertEqual(len(statement.split()), 200)
        self.assertIn("pending", letter)
        self.assertIn("Hold the submission", decision)
        self.assertIn("after collection", letter)
        sheet = read(authors/"CONFIRMATIONS.md")
        people = metadata.details()[0]["authors"]
        self.assertEqual(sorted(people,key=sheet.index), people)
        claims = json.loads((TEXT/"claims.json").read_bytes())
        for name in ("q_pass","h_pass","h_equal"):
            value = claims[name]["value"]
            n = claims[name]["denominator"]
            self.assertIn(f"{value}/{n}", decision)
            self.assertRegex(letter, rf"(?<!\d){value} of {n}(?!\d)")
        self.assertRegex(metadata.details()[-1], r"(?<!\d)50 of 60(?!\d)")
        self.assertRegex(metadata.details()[-1], r"(?<!\d)0 of 60(?!\d)")

    def test_reported_endpoints_are_not_substrings_or_other_claims(self):
        def authored(filename):
            return read(ROOT/"author"/filename)
        values = dict(abstract=metadata.details()[-1],letter=authored("COVER-LETTER.md"),
                      decision=authored("DECISION.md"),journal=authored("JOURNALS.md"),
                      note=read(HERE/"DATASET.txt"),claims=json.loads(read(TEXT/"claims.json")))
        metadata.audit_numbers(**values)
        for field,old,new in [
                ("abstract","inferences at 0 of 60","inferences at 50 of 60"),
                ("abstract","50 of 60 orders","50 of 600 orders"),
                ("abstract","correctly in 6,","correctly in 16,"),
                ("letter","inferences at 0 of 60","inferences at 1 of 60"),
                ("letter","107 of 120","107 of 119"),("letter","14 of 56","14 of 55"),
                ("journal","199-word abstract","198-word abstract"),
                ("decision","versus 0/60","versus 50/60"),("decision","a loss in 11","a loss in 10"),
                ("decision","5 of 60 sites","15 of 60 sites"),
                ("decision","at least 95","at least 59"),
                ("decision","of the 240 visible","of the 120 visible"),
                ("note","inferences at 0/60","inferences at 20/60")]:
            with self.subTest(field=field,text=new):
                self.assertIn(old,values[field])
                changed = values[field].replace(old,new)
                with self.assertRaisesRegex(ValueError, "numeric statement|checklist"):
                    metadata.audit_numbers(**{**values,field:changed})

    def test_author_files_and_pilot_excluded(self):
        for blind in (False, True):
            agenda = bundle.roster(blind)
            for item in agenda:
                self.assertFalse(any(s in item for s in (
                    "/author/", "/review/internal/", "/future/", "/astra_tse/release/",
                    "/astra_tse/human/", "/astra_tse/planning/", "/review/verification/",
                    "/.git/", "/.research-state/")), item)
        draft = json.loads((HERE/"deposit-draft.json").read_bytes())
        self.assertEqual(draft["file"]["sha256"], key((OUTPUT/"study.zip").read_bytes()))
        self.assertEqual(draft["file"]["filename"], "study.zip")

    def test_upstream_pin_order_and_missing_data(self):
        rows = json.loads(upstream.FILES.read_bytes())
        pins = upstream.manifest()
        self.assertEqual(len(rows), 120)
        self.assertEqual(sum(bool(x["metadata"]) for x in rows), 120)
        self.assertEqual(sum(bool(x["notices"]) for x in rows), 116)
        self.assertEqual(sum(len(x["notices"]) for x in rows), 257)
        with self.assertRaisesRegex(ValueError, "per archive"):
            upstream.report(pins, rows[:-1])
        with self.assertRaisesRegex(ValueError, "wrong upstream"):
            upstream.report(pins, rows[1:]+rows[:1])
        rows[0]["notices"][0]["sha256"] = "broken"
        with self.assertRaisesRegex(ValueError, "invalid notice"):
            upstream.report(pins, rows)


if __name__ == "__main__":
    unittest.main()
