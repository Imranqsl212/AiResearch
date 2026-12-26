"""Handmade examples for the narrow upstream expectation screen."""
import ast
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from assertion_extract import analyze, read_tests, FUNCTIONS, resolve, qualified
from assertions import groups, match, totals, paired_expectations
from records import Source, PANEL, sha
from upstream_extract import encode


class TestLiteralAssertions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as data:
            cls.panel = data.obj(PANEL)

    def run_text(self,pid,src):
        return analyze(ast.parse(src),pid,self.panel[pid])

    def test_all_imports(self):
        for pid,path in FUNCTIONS.items():
            spec = self.panel[pid]
            tree = ast.parse(spec["imports"]+"\n"+spec["body"])
            call, = [n for n in ast.walk(tree) if isinstance(n,ast.Call)]
            self.assertEqual(qualified(call.func,resolve(tree)),path)

    def test_positions_and_modes(self):
        counts,cases = self.run_text("P10",'''from w3lib.url import canonicalize_url as clean
assert "ok" == clean("a")
self.assertEqual(clean("b",keep_fragments=False), "ok")
assert clean("c",keep_fragments=True) == "different", "ignored"
assert clean("d",keep_fragments=1) == "ignored"
assert clean("e") == compute()
assert clean("f") == "bad" == "also"
''')
        self.assertEqual([counts[k] for k in ("equalities","entry_point","arguments","literal_expected")],
                         [5,5,4,3])
        self.assertEqual([r["mode"] for r in cases],["omitted","explicit0","explicit1"])
        self.assertEqual([r["line"] for r in cases],[2,3,4])
        self.assertEqual(cases[0]["expected_sha256"],sha(encode(["str","ok"])))
        self.assertEqual(cases[1]["input_sha256"],sha(b'"b"'))

    def test_shadows(self):
        root = "from json5 import dumps as f\nassert f({})=='{}'\n"
        for tail in ("f=fn", "f = 3", "def f(): pass", "import z as f", "from abc import *",
                     "def other(f): pass", "def g():\n import x as f", "f.attr = None",
                     "try: pass\nexcept Exception as f: pass", "match 1:\n case f: pass"):
            with self.subTest(tail=tail):
                self.assertFalse(self.run_text("P05",root+tail)[1])
        self.assertFalse(self.run_text("P05",root.replace("json5","json"))[1])
        self.assertFalse(self.run_text("P05",root.replace("json5","json5.submodule"))[1])

    def test_wrappers(self):
        for pid,expr,n in (
            ("P29","transpile('x')[0]",1),("P29","transpile('x')[False]",0),
            ("P29","transpile('x')",0),("P29","transpile('x',read='a')[0]",0),
            ("P13","sanitize_filename('x')",0),("P13","sanitize_filename('x',platform='universal')",1),
            ("P03","tomli_w.dumps({'s':'x','x':2})",0),("P03","tomli_w.dumps({'s':'x'})",1),
            ("P11","polyline.encode([(1,2)])",0),("P11","polyline.encode([[1,2]])",1),
            ("P01","natsorted(*[['a']])",0),("P01","natsorted(['a'],**{})",0)):
            with self.subTest(expr=expr):
                text = self.panel[pid]["imports"]+"\nassert "+expr+"=='answer'"
                self.assertEqual(len(self.run_text(pid,text)[1]),n)

    def test_inert_expected(self):
        for expr in ("(1,2)", "{'x':1}", "[{'k':3}]", "2+3", "open('f')", "'x'*3000", "b'x'",
                     "1e400",repr("x"*513),"[g()]"):
            with self.subTest(expr=expr):
                self.assertFalse(self.run_text("P05","import json5\nassert json5.dumps({})=="+expr)[1])

    def test_exact_results_and_missing(self):
        for pair,label in [(None,"unknown"),(("test","value:a","value:a"),"both"),
                           (("test","value:a","raises:ValueError"),"only0"),
                           (("test","raises:RuntimeError","value:a"),"only1"),
                           (("test","raises:EX","raises:EY"),"neither")]:
            self.assertEqual(match(pair,"a")[-1],label)

    def test_duplicates_and_conflicts(self):
        a = dict(project="P01",input_sha256="same",mode="explicit1",expected_sha256="a",match="only1")
        b = dict(a,expected_sha256="b",match="only0")
        c = dict(b,mode="omitted")
        rows = [a,a,b,c]
        self.assertEqual(totals(rows),dict(sites=4,distinct=3,conflicts=1,matched_projects=1))
        omitted,zero,one = groups(rows)
        self.assertEqual([omitted["specified"],zero["specified"],one["specified"]],[None,0,1])
        self.assertEqual(one["distinct"],2)

    def test_omitted_and_explicit_comparison(self):
        a = dict(project="P10",input_sha256="same",mode="omitted",expected_sha256="a",match="only0",
                 origin="release",source="tests/api.py",line=1,file0="value:a",file1="value:b")
        b = dict(a,expected_sha256="b",match="only1",line=2,mode="explicit1")
        c = dict(b,project="P05")
        row, = paired_expectations([a,b,c])
        self.assertEqual((row["different"],row["measured"],row["exclusive_opposites"]),(1,1,1))
        row, = paired_expectations([dict(x,origin="unmatched",file0="",file1="",match="unknown") for x in (a,b)])
        self.assertEqual((row["different"],row["measured"],row["exclusive_opposites"]),(1,0,None))
        with self.assertRaises(ValueError):
            list(paired_expectations([a,dict(b,file0="value:b")]))

    def test_streamed_file(self):
        name = "tests/test_example.py"
        source = b"import json5\nassert json5.dumps({})=='{}'"
        with tempfile.TemporaryDirectory() as w:
            f = Path(w)/"test.tar.gz"
            with tarfile.open(f,"w:gz") as z:
                h = tarfile.TarInfo("project/"+name)
                h.size=len(source)
                z.addfile(h,io.BytesIO(source))
            item = dict(bytes=len(source),sha256=sha(source),status="parsed")
            got = read_tests(f,"P05",self.panel["P05"],{name:item})
            self.assertEqual(got[name]["counts"]["literal_expected"],1)
            for wrong in ({},{name:dict(item,sha256="f"*64)},{name:dict(item,bytes=0)}):
                with self.assertRaises(ValueError):
                    read_tests(f,"P05",self.panel["P05"],wrong)


if __name__=="__main__":
    unittest.main()
