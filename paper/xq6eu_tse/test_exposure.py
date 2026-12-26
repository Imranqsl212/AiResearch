"""Stage separation, typed overlaps and the fixed-denominator loss partition."""
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import clients
from exposure import (classify, exposed_categories, items, message_test, source_literals,
                      summarize, visible_only)
from records import Source


class DisplayTests(unittest.TestCase):
    def test_type_and_projection(self):
        self.assertEqual(classify([0,0], {"code":[(0,0)]}), ("","code"))
        self.assertEqual(classify(True, {"option":[1]}), ("",""))
        self.assertEqual(classify(1.0, {"option":[1]}), ("",""))
        self.assertEqual(classify(0, {"code":[10]}), ("",""))
        self.assertEqual(classify("ab", {"shown":["abc"]}), ("",""))

    def test_order_matters(self):
        self.assertEqual(classify({"a":2,"b":1},{"shown":[{"b":1,"a":2}]}), ("",""))

    def test_source_literals_never_evaluate(self):
        terms = list(source_literals("x = f(0, (1,2), [1,2], {}, 1+2, 'hi')"))
        self.assertIn((1,2),terms)
        self.assertIn([1,2],terms)
        self.assertIn({},terms)
        self.assertNotIn(3,terms)


class SplitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with Source() as src:
            cls.data = clients(src)
            cls.grid, bank = message_test(src,cls.data)
            cls.rows = list(items(src,cls.data,bank))

    def test_no_access_to_tests(self):
        for c in self.data.values():
            q = visible_only(c)
            self.assertEqual(q.spec["inputs"], c.spec["inputs"][:1])
            self.assertFalse(q.checks or q.tests or q.trace or q.source_hashes)
        self.assertEqual(self.grid["main"]["requests"],6228)

    def test_harness_rejects_source_drift(self):
        c = self.data["P03"]
        with self.assertRaisesRegex(ValueError,"source depends on split"):
            visible_only(replace(c,code=c.code+"# extra evaluation input"))

    def test_literal_collision_is_retained(self):
        c = self.data["P13"]
        self.assertEqual(classify(c.spec["inputs"][4],exposed_categories(c)), ("shown","shown"))
        x, = [x for x in self.rows if x["project"]=="P13" and x["index"]==4]
        self.assertEqual(x["category"],"both")
        self.assertEqual(x["different"],0)

    def test_partition(self):
        result = summarize(self.rows,self.grid)
        self.assertEqual(result["requests"],14534)
        self.assertEqual(result["exact_delta"],"-3/400")
        self.assertEqual(result["withheld"]["exact_inputs"],3)
        self.assertEqual(result["withheld"]["projected_inputs"],4)
        self.assertEqual(result["withheld"]["individual_type_matches"],33)
        items = [r for r in self.rows if r["split"]=="withheld"]
        self.assertEqual(sum(F(x["contribution"]) for x in items), F(-3,400))
        with self.assertRaisesRegex(ValueError,"coverage"):
            summarize(self.rows[:-1],self.grid)
        with self.assertRaisesRegex(ValueError,"H1"):
            summarize([*self.rows[:-1],dict(self.rows[-1],contribution="1")],self.grid)


if __name__ == "__main__":
    unittest.main()
