import collections
import io
import tarfile
import unittest

from .scan import compare, definitions, interval, inventory, syntax, read_function


def module(value):
    return definitions("main.py",value.encode(),collections.Counter())


def both(s, t):
    return compare(module(s),module(t))


class Cases(unittest.TestCase):
    def test_chain(self):
        prior = "def f(x, a=True):\n    'old'\n    return x+a\n"
        after = "def f(x:int,a=False) -> int:\n    'new'\n    return x+a"
        changed = both(prior,after)[1][0]
        self.assertEqual(changed["changed"], {"a":[["bool",True],["bool",False]]})
        a,b = changed["versions"]
        offer, = a["offers"]
        self.assertEqual(offer["target"][:2], b["target"][:2])
        self.assertNotEqual(offer["target"][2], b["target"][2])
        self.assertEqual(offer["target"], syntax(read_function(prior.replace("True","False"))))
        other = syntax(read_function(after.replace("x+a","x-a")))
        self.assertEqual(offer["target"][0], other[0])
        self.assertNotEqual(offer["target"][1], other[1])

    def test_matching(self):
        old = "def f(a=None, b=1, c=-3, *, d='s'): return 1"
        new = "def f(a=None, b=True, c=+3, *, d='t'): return 1"
        c,rows = both(old,new)
        self.assertEqual(c["comparable"],1)
        self.assertEqual(list(rows[0]["changed"]), ["b","c","d"])
        self.assertEqual(rows[0]["versions"][1]["offers"],[])
        self.assertEqual(both(old,new.replace("*, ",""))[0]["aligned"],0)
        self.assertEqual(both(old,new.replace("d=","e="))[0]["aligned"],0)
        self.assertEqual(both(old, new+"\n"+new)[0]["common"],0)
        self.assertEqual(both(old.replace(" f("," _f("), new.replace(" f("," _f("))[0]["common"],0)
        self.assertEqual(both(old,old.replace("-3","CALL()"))[0]["changes"],0)
        self.assertEqual(both(old,old.replace("-3","-3.0"))[0]["changes"],1)

    def test_recursive_call_and_decorator(self):
        args = "def f(x,a=True):return f(x)"
        rev = args.replace("True","False")
        self.assertEqual(both(args,rev)[1][0]["versions"][0]["offers"][0]["recursion"],1)
        dec = "@wrapper\n"+rev
        self.assertEqual(both(args,dec)[1][0]["versions"][1]["offers"],[])

    def test_selection(self):
        obj = dict(size=10,sha256="same")
        self.assertEqual(interval(obj,obj), "same")
        self.assertEqual(interval(None,obj), "absent-available")
        self.assertEqual(interval(obj,obj|dict(sha256="other")), "include")
        buff = io.BytesIO()
        with tarfile.open(fileobj=buff,mode="w:gz") as out:
            for p in ("lib/m.py","src/m.py","bad.py","docs/d.py","a.py"):
                body = b"def" if p=="bad.py" else b"def f(x): return x"
                node = tarfile.TarInfo("abc-1.0/"+p)
                node.size = len(body)
                out.addfile(node,io.BytesIO(body))
        functions,c = inventory(buff.getvalue())
        self.assertEqual(list(functions),[("a.py","f")])
        self.assertEqual([c["duplicate_path"],c["unreadable"]],[1,1])
