"""Reconstruct all four possible answers and check release-level distinctions."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import combinations
import json
import unittest

from . import releases as r,suites as s,deliveries as d


def simulated(i):
    def table(_program,x):
        return dict(status="ok",output=r.interpret(x[0][0],i))
    return table


class Releases(unittest.TestCase):
    def test_ids(self):
        for i in range(4):
            bank = simulated(i)
            with self.subTest(i=i):
                x = d.compare("pass",bank,bank,True)
                self.assertEqual(x["all43"],[d.LABELS[i]])
                self.assertEqual(len(x["original"]),2 if i in (1,3) else 1)
                self.assertIsNone(d.compare("pass",bank,None,False)["all43"])
        bank = lambda *args:dict(status="process")
        self.assertEqual(d.compare("pass",bank,None,True),dict(original=[],all43=None))
        self.assertEqual(d.compare("pass",simulated(2),simulated(0),True)["all43"],[])

    def test_posterior(self):
        for k in range(2,6):
            for m in range(11):
                for h in range(1,k+1):
                    for ids in combinations(range(k),h):
                        post = r.posterior(k,m,ids)
                        shift = F(m,10)-F(10-m,10*(k-1))
                        self.assertEqual(sum(post),1)
                        for i,p in enumerate(post):
                            self.assertEqual(p,F(10-m,10*(k-1))+(shift/h if i in ids else 0))

    def test_matrix(self):
        original = json.loads(s.RECEIPTS.read_bytes())
        self.assertEqual(s.matrix(original["raw"]),original["summary"])
        x = deepcopy(original["raw"])
        x["trees"]["2.5.3"][3]["tests"].popitem()
        with self.assertRaises(ValueError):
            s.matrix(x)
        x = deepcopy(original["raw"])
        x["suites"]["2.8.1"].popitem()
        with self.assertRaises(ValueError):
            s.matrix(x)
        with self.assertRaises(ValueError):
            s.read_cases("2.8.1",b"")
        with self.assertRaises(ValueError):
            r.original(b"",r.pins()["2.6.4"])


if __name__=="__main__":
    unittest.main()
