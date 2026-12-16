"""The eight reference pairs, exact receipt checks and failures of naive binding."""
import ast
import gzip
import json
from pathlib import Path
import tempfile
import unittest

from .bind import prepare
from .study import corpus,dump,IDS,RAW,score,summarize


class Binding(unittest.TestCase):
    def test_explicit_wins(self):
        def f(value,mode=1,strict=False):
            return (value,mode,strict)
        run = prepare(f,"strict",[False,True],"optin")
        kw = {"mode":2}
        self.assertEqual(run(1,[4],kw),((4,2,True),True))
        self.assertEqual(kw,{"mode":2})
        self.assertEqual(run(0,[4],{}),((4,1,False),False))
        self.assertEqual(run(1,[4,3,False],{}),((4,3,False),False))
        self.assertEqual(run(1,[4],{"strict":False}),((4,1,False),False))
        self.assertRaises(TypeError,run,1,[4,1,False],{"strict":False})
        self.assertRaises(ValueError,run,True,[4],{})
        self.assertRaises(ValueError,prepare,f,"strict",[0,1],"optin")

    def test_only_default_and_recursion(self):
        for uid in IDS:
            case,record = corpus()[uid]
            option = record["option"]
            bodies = []
            for side,source in enumerate(case["files"]):
                tree = ast.parse(source)
                fn = tree.body[-1]
                self.assertFalse(fn.decorator_list)
                self.assertEqual(fn.name,case["entry"])
                self.assertIsNotNone(ast.get_docstring(fn))
                del fn.body[0]
                index = [a.arg for a in fn.args.args].index(option["name"])-len(fn.args.args)
                self.assertGreaterEqual(index,-len(fn.args.defaults))
                self.assertEqual(dump(fn.args.defaults[index].value),dump(option["values"][side]))
                fn.args.defaults[index] = ast.Constant(option["values"][0])
                recursion = [n for n in ast.walk(fn) if isinstance(n,ast.Name) and n.id==fn.name]
                self.assertEqual(len(recursion),int(uid=="U03"))
                if uid=="U03" and side:
                    call, = [n for n in ast.walk(fn) if isinstance(n,ast.Call) and n.func in recursion]
                    self.assertIs(call.args.pop().value,True)
                bodies.append(ast.dump(tree))
            self.assertEqual(*bodies,uid)

    def test_typed_returns(self):
        pair = [{"status":"ok","output":0,"added":False},{"status":"error","error":"TypeError"}]
        row = score({"k":pair},{"k":[False,None]})
        self.assertEqual((row["legacy_errors"],row["new_errors"],row["exceptions"]),(1,1,1))

    def test_callback_changes_even_when_references_agree(self):
        rows = json.loads(gzip.decompress(RAW.read_bytes()))
        data = {(r["uid"],r["policy"],tag):[x["output"] for x in v] for r in rows if r["order"]==0
                for tag,v in r["stress"].items()}
        for policy in ("keep","global"):
            self.assertEqual(data["U04",policy,"outer"],[True,True])
        self.assertEqual(data["U04","optin","outer"],[True,False])
        self.assertEqual(data["U04","optin","forward"],[True,True])
        self.assertEqual(data["U10","optin","outer"],[[1],[[0,1]]])
        self.assertEqual(data["U10","compat","outer"],[[],[]])
        for policy in ("optin","compat"):
            self.assertEqual(data["U10",policy,"forward"],[[1],[]])

    def test_reversed_client_damage(self):
        rows = json.loads(gzip.decompress(RAW.read_bytes()))
        row = next(r for r in rows if r["order"]==1)
        pair = next(iter(row["pairs"].values()))
        pair[0]["output"] = ["changed"]
        with tempfile.TemporaryDirectory() as tmp:
            receipt = Path(tmp)/"corrupt.gz"
            receipt.write_bytes(gzip.compress(dump(rows).encode()))
            with self.assertRaisesRegex(ValueError,"order-sensitive"):
                summarize(receipt)
