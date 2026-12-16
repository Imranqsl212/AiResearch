"""Extra assertions about the failed spellings and serialized output differences."""
import json
from itertools import product
import unittest

from ..record import dump
from .boundary import DIR,RAW,SUMMARY,run
from .boundary_cases import fresh,original
from .extended import integer,predict


class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = run(RAW,False)

    def test_existing(self):
        self.assertEqual(dump(self.data),dump(json.loads(SUMMARY.read_bytes())))
        self.assertEqual(self.data["totals"]["existing"],dict(pairs=646,original_refused=1))
        one, = self.data["cases"]["U01"]["exceptions"]
        self.assertEqual(one["call"],[[""],{}])
        self.assertEqual(one["expected"],["",""])
        self.assertEqual(self.data["totals"]["grid"],dict(pairs=12953,original_mismatch=830,original_values=130))
        self.assertEqual([k for k,r in self.data["cases"].items() if r["exceptions"]],["U01","U06","U10"])

    def test_signed_zero(self):
        e = self.data["cases"]["U10"]["exceptions"]
        observed = {dump(row["call"][0][0]) for row in e}
        # Count mixed signed-zero strings by inclusion and exclusion.
        expected = sum(4**k-2*3**k+2**k for k in range(6))
        self.assertEqual(len(e),expected)
        mixed = {dump(xs) for k in range(6) for xs in product((-1.,-0.,0.,1.),repeat=k)
                 if {"-0.0","0.0"} <= set(map(str,xs))}
        self.assertEqual(observed,mixed)
        self.assertTrue(all(r["expected"]==r["prediction"] and dump(r["expected"])!=dump(r["prediction"])
                            for r in e))
        self.assertEqual(dump(predict("U10",[[[-0.,0.]],{}])),"[[0.0],[[-0.0,0.0]]]")

    def test_numeric_text(self):
        # Independently use the actual built-in conversion operations for each finite case.
        def convert(x,base,default):
            try:
                return int(x,base) if isinstance(x,str) else int(x)
            except ValueError:
                try:
                    return int(float(x))
                except ValueError:
                    return default
        errors = {}
        inputs = [a for a,y in original("U06")]+list(fresh("U06"))
        for a in inputs:
            (x,),kw = a
            out = [convert(x,kw.get("base",b),kw.get("default",0)) for b in (10,16)]
            self.assertEqual(dump(out),dump(integer(x,kw)))
            if dump(out)!=dump(predict("U06",a,False)):
                errors[dump(a)] = out
        self.assertEqual(errors,{dump(w["call"]):w["expected"] for w in self.data["cases"]["U06"]["exceptions"]})
        self.assertEqual(len(errors),130)
        self.assertEqual(integer("0x_FF",{}),[0,255])
        self.assertEqual(integer("1__2",{}),[0,0])
        self.assertEqual(integer("+1e_2",{}),[0,482])
        self.assertEqual(integer("1\x1c",{}),[0,0])
        self.assertRaises(ValueError,integer,"9007199254740993.0",{})
        self.assertRaises(ValueError,integer,"1e10000",{})
        self.assertRaises(ValueError,integer,"nan",{})
