"""The authored selectors keep the same interface except for an omission marker."""
import ast
from collections import Counter
import unittest

from ..transfer.checks import corpus, excerpt
from ..upstream.splice import function
from .control import outcomes
from .selector import source
from .study import IDS


class KnownCalls(unittest.TestCase):
    def test_limits(self):
        for uid in IDS:
            a,b = (source(uid,rule) for rule in "AB")
            self.assertEqual(a==b,uid!="U06")
            case,meta = corpus()[uid]
            for snippet in {a,b}:
                parsed = function(ast.parse(excerpt(uid,0,snippet)),case["entry"])
                baseline = function(ast.parse(case["files"][1]),case["entry"])
                self.assertIs(ast.literal_eval(parsed.args.defaults[
                    [x.arg for x in parsed.args.args].index(meta["option"]["name"])-len(parsed.args.args)]),...)
                self.assertEqual(len(parsed.body),len(baseline.body)+1)
                gate = parsed.body.pop(1)
                self.assertIsInstance(gate,ast.If)
                parsed.args.defaults = baseline.args.defaults
                self.assertEqual(ast.dump(parsed),ast.dump(baseline))

    def test_disjoint_returns(self):
        pairs = [(True,1),(1.0,1),(-0.0,0.0),([],[])]
        x = outcomes([1,1.0,None,[]],pairs)
        self.assertEqual(x,Counter(calls=4,legacy_errors=2,new_errors=2,neither=1,disagreements=3))

    def test_counts(self):
        table = Counter((x%6==0,x%10 not in (0,x//10)) for x in range(10,100))
        self.assertEqual(table,{(1,0):4,(1,1):11,(0,1):61,(0,0):14})


if __name__=="__main__":
    unittest.main()
