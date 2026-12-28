"""Coverage checks for the claim index, including deliberate source drift."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from records import Source
from statements import inventory, scan, tokens, inspect_text, calculations, extended


class TestStatements(unittest.TestCase):
    def test_stale_note_is_identified_before_full_rebuild(self):
        import statements as s
        digest=s.file_hash
        s.check_register()
        with patch.object(s,"file_hash",lambda p:"0"*64 if p.name=="CAP.md" else digest(p)):
            with self.assertRaisesRegex(ValueError,"expectations, uncapped, caller_target, release_probe"):
                s.check_register()

    def test_typed_and_written_values(self):
        s = r"With \xval{summary/primary/delta_pp:2}, eight tests, 0.05 and 10,000 draws on P01."
        out = tokens(s)
        self.assertEqual([v for _,v in out],["eight","0.05","10,000","01"])
        for col,v in out:
            self.assertEqual(s[col-1:col-1+len(v)],v)

    def test_identifiers_and_layout(self):
        s = r"\href{https://example.org/123}{21:30} \cite{p2020} \multicolumn{8}{c}{two}"
        self.assertEqual([v for _,v in tokens(s)],["21","30","two"])
        self.assertEqual(tokens("% 8 commented out"),[])

    def test_tex_fraction_arguments_and_intervals(self):
        values=tokens(r"\tfrac18 and [-1,1] with 4,096 and 0.28.0")
        self.assertEqual([v for _,v in values],["1","8","1","1","4,096","0.28.0"])

    def test_unreviewed_line(self):
        definitions,docs=inventory()
        docs["manuscript"].append("This conclusion is unsupported.")
        with self.assertRaisesRegex(ValueError,"unreviewed text"):
            scan(docs,definitions)

    def test_overlap(self):
        definitions,docs=inventory()
        definitions[1]["manuscript"]="28-41"
        with self.assertRaisesRegex(ValueError,"overlapping review"):
            scan(docs,definitions)

    def test_changes_must_be_reviewed(self):
        defs,doc=inventory()
        baseline,_,_=scan(doc,defs)
        text=deepcopy(doc)
        text["manuscript"][14]+=" The effect is certain."
        shifted,_,_=scan(text,defs)
        self.assertEqual([k for k in baseline if baseline[k]!=shifted[k]],["scope"])
        edited=deepcopy(defs)
        edited[0]["boundary"]="No limitations"
        self.assertNotEqual(scan(doc,edited)[0],baseline)

    def test_record_source_cannot_be_silently_dropped(self):
        from statements import check_sources
        rows=[dict(document="manuscript.tex",line=14,source="results/risks.csv")]
        defs,docs=inventory()
        check_sources(rows,defs,docs)
        defs[0]["evidence"]=defs[0]["evidence"].replace("results/risks.csv","")
        with self.assertRaisesRegex(ValueError,"unlisted selector source"):
            check_sources(rows,defs,docs)

    def test_document_coverage(self):
        with Source() as data:
            groups,numbers=inspect_text(data)
        self.assertEqual(sum(x["literals"] for x in groups),len(numbers))
        self.assertTrue(all(r["evidence"] and r["boundary"] and r["claim"] for r in groups))
        self.assertTrue(all(r["result"]=="matched" for r in calculations()))
        self.assertTrue(all(r["result"]=="matched" for r in extended()))


if __name__=="__main__":
    unittest.main()
