"""Local synthetic tests for import resolution, literal validation, and archives."""
import ast
from collections import Counter
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

from . import acquire, extract as ex, literal_calls as lc


def calls(s):
    counts=Counter()
    tree=ast.parse(s)
    _,offsets=ex.source_data(s.encode())
    results=list(lc.scan(tree,offsets,counts))
    return [x for panel,n,x in results if panel=="C"],[x for panel,n,x in results if panel=="D"]


def archive(path,rows):
    with tarfile.open(path,"w:gz",format=tarfile.PAX_FORMAT,pax_headers={"comment":"2"*40}) as f:
        for name,data in rows:
            member=tarfile.TarInfo("repo-HEAD/"+name)
            if data is None:
                member.type=tarfile.SYMTYPE
                member.linkname="tests/main.py"
                f.addfile(member)
            else:
                member.size=len(data)
                f.addfile(member,io.BytesIO(data))


class LiteralTest(unittest.TestCase):
    def test_apis(self):
        source="""
import json as j
from html import escape as h
import base64, shlex
from urllib.parse import parse_qsl
from io import StringIO
import unicodedata as u
import itertools
import statistics as stats
j.dumps({"outer":["雪"]},ensure_ascii=False)
h('nothing')
base64.b64encode(b'normal')
shlex.split("a # comment")
parse_qsl(qs="key=&extra=4")
StringIO(initial_value="aa\\r\\nb")
sorted([4,5,0],reverse=True)
u.normalize("NFD","café")
itertools.accumulate((17,19),initial=None)
stats.quantiles([3,5,10],n=4)
"""
        c,d=calls(source)
        self.assertEqual(d,["False"])
        self.assertEqual(set(lc.APIS),{a for a,k,v in c})
        self.assertEqual([v for a,k,v in c],[1,0,0,1,1,1,1,1,1,1])

    def test_shadow(self):
        for extra in ("j=1","def f(j): pass","j.dumps=1","from x import *",
                      "import json as j","class j: pass","match x:\n    case [*j]: pass"):
            self.assertEqual(calls("import json as j\nj.dumps([1])\n"+extra),([],[]))
        for line in ("sorted=lambda x:x\nsorted([1])","import x as sorted\nsorted([1])",
                     "from .json import dumps\ndumps([1])","if flag: import json\njson.dumps([1])",
                     "sorted([False])","sorted([1,3.0])","sorted([3,2],key=foo)"):
            self.assertEqual(calls(line),([],[]))

    def test_literals(self):
        s="""import json
json.dumps(data,ensure_ascii=True)
json.dumps(data)
json.dumps(obj={"ab":2},ensure_ascii=False,sort_keys=True)
json.dumps(*args)
json.dumps(1,**extra)
json.dumps(1,ensure_ascii=x)
json.dumps(1,cls=Custom)
json.dumps(1,ensure_ascii=1)
json.dumps('é')
json.dumps({"x":1,"x":2})
json.dumps([1e999])
json.dumps([int(10)])
json.dumps([1],default=str)
json.dumps(obj=["abc"])
"""
        c,d=calls(s)
        self.assertEqual(len(c),1)
        self.assertEqual(Counter(d),{"True":1,"False":1,"omitted":7})
        self.assertEqual(calls("import json\njson.dumps('"+"á"*2100+"')"),([],["omitted"]))
        for op in lc.OPERATIONS.values():
            for item in (op.sample,*op.tests):
                with self.assertRaisesRegex(lc.Skip,"old_input"):
                    call=ast.parse("f("+repr(item)+")").body[0].value
                    lc.evaluate(op.api,call,call.args[0],{},[0])

    def test_tar(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"test.tar.gz"
            main=b"""raise Exception("never run")
import json
assert out.data==b'{"v": 1}'
assert b'{"v":1}'==out.get_data()
assert out.content=='{"v": 1}'
assert out.text=='{"x":1,"x":2}'
assertEqual(r.body, '[]')
assert r.text==computed()
client.post(url,json={"x":1})
client.put(url,json={"x":1})
client.put(url,json={"x":1,"x":2})
json.dumps(["a"])
"""
            archive(path,[("tests/main.py",main),("tests/skipped.py",None),
                          ("tests/large.py",b" "* (ex.MAX_PY+1)),("test_fail.py",b"???"),
                          ("helpers.py",b"import json\nassert r.data=='[3]'\njson.dumps(y)\n"),
                          ("not_python.md",b"")])
            entry=ex.extract(path)
            self.assertEqual(entry["commit"],"2"*40)
            t=entry["coverage"]["tests"]
            self.assertEqual((t["files"],t["files_oversize"],t["parse_failures"]),(2,1,1))
            self.assertEqual((t["A_candidates"],t["A_occurrences"],t["B_occurrences"]),(6,4,2))
            self.assertEqual((len(entry["A"]),len(entry["B"]),len(entry["C"])),(3,1,1))
            self.assertEqual(len({r["payload"] for r in entry["A"].values()}),2)
            self.assertEqual(entry["coverage"]["other"]["json_settings"],1)
            self.assertNotIn("never run",json.dumps(entry))
            with patch.dict(ex.LIMITS,{"other":1}):
                self.assertEqual(ex.extract(path)["coverage"]["other"],{"omitted":True})
            with patch.dict(ex.LIMITS,{"tests":5}):
                with self.assertRaises(ex.Oversize):
                    ex.extract(path)

    def test_network_validation(self):
        for name,ref in (("a/b?x","HEAD"),("a/..","HEAD"),("a/b","latest"),("foo/bar","..")):
            with self.assertRaises(ValueError):
                acquire.get(name,ref,Path("invalid"))


if __name__=="__main__":
    unittest.main()
