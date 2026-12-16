"""Cross-check the reported handoff bounds against different recorded projections."""
from copy import deepcopy
from fractions import Fraction
import unittest

from .handoff import points
from ..supplement.schema import read
from ..supplement.evidence import messages, private


class Handoff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = read("mailbox_control/results.json")

    def test_derived(self):
        actual = read("transfer/results.json")["by_profile"]
        tool = read("mechanical/results.json")["profiles"]
        for k in ("g", "t"):
            x = points(self.raw[k])
            a = actual[k]["interfaces"]["edit"]["guarded"]["confirmed"]
            m = tool[k]["one_with_tool"]["one"]["all"]["data"]["confirmed"]
            for r, p in ((a, "edit"), (m, "one")):
                self.assertEqual([z*10 for z in x[p]], [r["kept_mass"], r["repaired_mass"]])
            self.assertEqual(x["maximum"], 80-x["equal"])
            self.assertLess(sum(x["edit"]), x["maximum"])
            self.assertLess(x["maximum"], sum(x["one"]))
            self.assertEqual(sum(x["boundary"]), x["maximum"])
            self.assertEqual(x["client"], [40, 30])

    def test_corruption(self):
        for key in ("ceiling", "constant"):
            obj = deepcopy(self.raw["t"])
            obj["views"]["confirmed"]["replies"]["edit"][key] -= 1
            with self.assertRaisesRegex(ValueError, "response bound"):
                points(obj)
        for key in ("kept", "repaired"):
            obj = deepcopy(self.raw["g"])
            obj["views"]["confirmed"]["policies"]["one"]["unique"][key] += 1
            with self.assertRaisesRegex(ValueError, "client mass"):
                points(obj)

    def test_sheets(self):
        def cells(sheet, n):
            return [b["data"][1:] for b in sheet.blocks if b["kind"] == "table"][n]
        limits, prices, hidden, exceptions = messages()
        for m in cells(limits, 0):
            a, b, c, d = map(int, m[1:5])
            self.assertEqual(a+b+c, 40)
            self.assertEqual(a+b, d)
        for row in cells(limits, 1):
            p, r, total, cap = map(int, row[2:])
            self.assertEqual(p+r,total)
            if row[1] == "Edit limit at k":
                self.assertEqual(total, cap)
        for row in cells(prices, 0):
            n, c, a, b, lower, upper = map(Fraction, row[2:])
            self.assertLessEqual(c, n)
            self.assertLess(lower, 1)
            self.assertGreater(upper, 1)
            for r in (lower, upper):
                self.assertEqual(c*min(r,1),a*r+b)
        for row in cells(prices, 1):
            gap, slope, tie = map(Fraction, row[1:4])
            self.assertEqual(gap+(tie-1)*slope,0)
        for r in cells(hidden, 0):
            self.assertEqual(int(r[5])>int(r[4]), r[1] == "Posterior")
        for r in cells(exceptions, 0):
            self.assertEqual(sum(map(int, r[1:])), 720)
        for r in cells(exceptions, 1):
            self.assertEqual(int(r[1])+int(r[2]), 720)
            self.assertEqual(int(r[3])+int(r[4]), 720)

    def test_global_counterexample(self):
        sheet, = private()
        tests, examples = [b["data"][1:] for b in sheet.blocks if b["kind"]=="table"]
        for x, y in zip(tests, examples, strict=True):
            self.assertEqual(x[0], y[0])
            self.assertEqual(int(x[2]), int(x[4]))
            self.assertEqual(int(x[4]), int(y[-1]))
            self.assertLess(float(x[-1]), .025)
            self.assertEqual(int(y[-3]), 60)
