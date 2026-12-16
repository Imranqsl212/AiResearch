"""Examples and failure cases for the static test screen and index projection."""
import ast
import unittest

from ..test_usage import audit_tokens, scan, shard


class Examples(unittest.TestCase):
    def test_test_paths(self):
        for p in ("a/tests/ex1.py","a/TEST/z.py","b/c/foo_test.py","d/test_.py","k/test.py"):
            self.assertTrue(scan.is_test(p))
        for p in ("a/examples/txt.py","b/tests/doc.md","c/contest/helper.py","d/foo_tests.py"):
            self.assertFalse(scan.is_test(p))

    def test_constructor(self):
        site = dict(function="Widget.__init__",parameter="param",
                    old={"default":"True"},new={"default":"None"})
        source = (b"def Widget(param=None): pass\n"
                  b"Widget(param=True)\nOther(param=True)\nWidget(param=1)\n"
                  b"Widget(param=None)\nWidget(param=value)\nWidget(True)\n"
                  b"p.Widget(**mapping)\nx = 'Widget(param=None)'\n")
        rows = sorted(scan.calls(site,ast.parse(source)),key=lambda r:r["keyword"])
        self.assertEqual([r["choice"] for r in rows],["old","other","new","other"])
        found = audit_tokens.locate(source,dict(terminal="Widget",keyword="param"),site)
        self.assertEqual({tuple(r["keyword"][:2]):r["choice"] for r in rows},
                         {k:v[0] for k,v in found.items()})

    def test_shard(self):
        self.assertEqual(shard.indices(10,3,0,True),[0,1,2,3])
        self.assertEqual(shard.indices(10,3,0,False),[0,3,6,9])
        self.assertEqual(shard.indices(10,8,1,False),[1,9])
        self.assertEqual(shard.indices(10,8,1,True),[2,3])
        for args in ((0,0,0,False),(-1,3,0,False),(1,2,2,True),(2,1,0,1)):
            with self.assertRaises(ValueError):
                shard.indices(*args)

    def test_boundaries(self):
        for n in (0,1,3,7,30,100,1000):
            for s in (1,2,3,5,7,8,30,100):
                for i in range(s):
                    nrow = max(0,(n+s-1-i)//s)
                    a,b = (shard.indices(n,s,i,u) for u in (True,False))
                    self.assertEqual((len(a),len(b)),(nrow,nrow))
                    self.assertEqual(a==b,n<=s or s==1)
