"""Print decisions checked against analytic losses at every displayed match count."""
from fractions import Fraction as F
from itertools import product
from unittest import TestCase
from .sheet import outcomes,verify


class Costs(TestCase):
    def test_branch_sums(self):
        for m,d,c in product(range(11),(0,25,50,80,100),(0,5,45,100)):
            b=F(m,10)
            v=F(d,100)
            self.assertEqual(outcomes(m,d,c),(100*b,100*(1-b*v),c+100*b*(1-F(4,5)*v)))

    def test_examples(self):
        data=verify()
        self.assertEqual([r[-1] for r in data["rows"]],["KEEP","SWITCH","ASK","KEEP"])
        self.assertEqual([r[-2] for r in data["rows"]],["53","57","17","81"])
        self.assertIn("0.20 × 0.60 × 100 = 17",data["example_cost"])

    def test_explicit_orders(self):
        text=verify()["measured"]
        self.assertIn("40 cases per model",text)
        self.assertIn("22 cases and Granite in 9",text)
        self.assertIn("neither delivered a single repair",text)

    def test_invalid(self):
        for bad in ((1,2,-1),(True,50,1),(11,100,1),(5,120,2)):
            with self.assertRaises(ValueError):
                outcomes(*bad)
