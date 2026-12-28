"""Synthetic unit tests. No third-party packages, network or model calls."""
import ast
import io
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import upstream_extract as scan
from upstream import observed, pins
from records import Source
from upstream_verify import classify, selected, checked_item


class StaticTests(unittest.TestCase):
    def test_calls_and_aliases(self):
        text = """from json5 import dumps as encode
import json5 as j
import json
encode({'a': True})
j.dumps({'x': [0,1]})
json.dumps({'z': 42})
j.dumps(bad())
j.dumps({'k':1,'k':2})
"""
        rows = list(scan.candidates("P05",ast.parse(text)))
        self.assertEqual([x[3] for x in rows],[True,True,False,True,True])
        self.assertEqual([x[-1] for x in rows],[[{"a":True}],[{"x":[0,1]}],[{"z":42}],[],[]])

    def test_shapes(self):
        for pid,example,expect in [
             ("P12","haversine(unknown, (-1,179))",[[-1,179]]),
             ("P12","haversine(unknown, (-99,179))",[]),
             ("P03","dumps({'s':'x','t':'y','v':3})",["x","y"]),
             ("P16","dotenv_values(stream=StringIO('x'))",["x"]),
             ("P16","dotenv_values('name')",[]),
             ("P26","obj.add_row([0.125])",[0.125]),
             ("P25","obj.add_rows([[1],[0]])",[[1,0]]),
             ("P11","polyline.encode([(5.0,2)])",[[[5.0,2]]]),
             ("P02","format_size(True)",[]), ("P18","parse(x)",[])]:
            with self.subTest(example=example):
                x, = scan.candidates(pid,ast.parse(example))
                self.assertEqual(x[-1],expect)

    def test_never_evaluates_code_or_unsupported_literals(self):
        for text in ["x+1","f(2)","'x'*3","f'{x}'","b'abc'","{**x}","{42:1}","[1e300]",
                     "[[[[[0]]]]]","2147483648","'\\0'",repr("x"*513),repr(list(range(17)))]:
            with self.subTest(case=text), self.assertRaises(ValueError):
                scan.literal(ast.parse(text,mode="eval").body)

    def test_order_and_type(self):
        for left,right in [({"a":1,"b":2},{"b":2,"a":1}), (True,1), (0,0.0)]:
            self.assertNotEqual(scan.encode(left),scan.encode(right))

    def test_test_file_scope(self):
        for f in ("Tests/api.py","some/test_x.py","a/b/test.py","x_test.py","conftest.py"):
            self.assertTrue(scan.file_in_scope(f))
        for f in ("tests/release.toml","x/adapter.py","testing/tester.py"):
            self.assertFalse(scan.file_in_scope(f))

    def test_streaming_and_selection(self):
        with tempfile.TemporaryDirectory() as w:
            f = Path(w)/"source.tar.gz"
            calls = "\n".join("natsorted(["+str(i)+"])" for i in range(36))
            cases = {"tests/case.py":calls+"\nnatsorted([3])",
                     "tests/bad.py":"?", "setup.py":"raise AssertionError"}
            with tarfile.open(f,"w:gz") as z:
                for name,body in cases.items():
                    entry = tarfile.TarInfo("package/"+name)
                    entry.size = len(body)
                    z.addfile(entry,io.BytesIO(body.encode()))
            report = scan.parse(f,"P01",{scan.hash_bytes(b"[2]")})
            self.assertEqual(report["counts"]["tests"],2)
            self.assertEqual(report["counts"]["failed"],1)
            self.assertEqual(report["counts"]["overlap"],1)
            self.assertEqual(len(report["sites"]),35)
            self.assertEqual(len(report["sites"][scan.hash_bytes(b"[3]")]),2)
            self.assertEqual([x for x,_ in report["selected"]],sorted(report["sites"])[:32])

    def test_typed_values_and_exception_class(self):
        self.assertEqual(observed(int,["bad"],str,"P17"),["raises","ValueError"])
        tag = lambda x:[type(x).__name__,x]
        self.assertNotEqual(observed(int,[1],tag,"P01"),observed(float,[1],tag,"P01"))

    def test_pinned_catalog(self):
        with Source() as data:
            entries = pins(data)
            self.assertEqual(sum(x["size"] for x in entries.values()),9041208)

    def test_two_processes_and_explicit_reference(self):
        a, b = ["value","bool","a"*64], ["value","int","b"*64]
        good = [(a,a),(b,b)]
        bad = [(a,b),(b,b)]
        self.assertEqual(classify(good,good,[]), ("distinct_returns",True,True))
        self.assertEqual(classify(good,bad,[]), ("repeat_failure",False,False))
        self.assertEqual(classify(bad,bad,[]), ("reference_failure",False,False))

    def test_unanticipated_and_distinct_exceptions(self):
        a,b = ["raises","A"], ["raises","B"]
        r = [(a,a),(b,b)]
        self.assertEqual(classify(r,r,["A"]), ("distinct_exceptions",False,True))
        item = dict(imported=1, measured=1, supported=0)
        self.assertTrue(selected(item,"measured"))
        self.assertTrue(selected(item,"imported"))
        self.assertFalse(selected(item,"supported_imported"))
        self.assertFalse(selected(dict(item,measured=0),"imported"))

    def test_malformed_outcomes(self):
        for x in (None,[],["raises","a b"],["int","a"],["value","int","hash"]):
            with self.assertRaises(ValueError):
                checked_item(x)


if __name__=="__main__":
    unittest.main()
