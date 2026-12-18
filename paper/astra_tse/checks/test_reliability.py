"""Boundary cases for the rate sensitivity exercise."""
from fractions import Fraction
import unittest

from ..analysis.reliability import identify, score
from .reliability import evaluate, panel


class ReliabilityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measured = identify()
        cls.calls = panel()

    def test_original_law(self):
        row = evaluate(self.calls, 10, 0)
        self.assertEqual((row["fixed"],row["informed"]), (Fraction(1,4),Fraction(3,20)))
        self.assertEqual(row["gain"],row["best_gain"])

    def test_wrong_law_can_be_inverted(self):
        row = evaluate(self.calls, 10, 20)
        self.assertEqual(row["gain"],Fraction(-1,10))
        self.assertEqual(row["best_gain"],Fraction(1,10))

    def test_rare_change(self):
        d = score(self.measured,Fraction(1,20),0)
        self.assertEqual(d["gain"],Fraction(-1,80))
        self.assertEqual(d["best_gain"],0)
        self.assertEqual(evaluate(self.calls,1,0)["gain"],d["gain"])

    def test_break_even_and_irrelevant_signal(self):
        self.assertEqual(score(self.measured,Fraction(1,10),0)["gain"],0)
        for k in range(21):
            self.assertEqual(evaluate(self.calls,k,10)["best_gain"],0)
            self.assertEqual(evaluate(self.calls,0,k)["best_gain"],0)
            self.assertEqual(evaluate(self.calls,20,k)["best_gain"],0)

    def test_invalid_parameters(self):
        for a,d in ((-1,0),(2,0),(0,-1),(0,2)):
            with self.assertRaises(ValueError):
                score(self.measured,a,d)
