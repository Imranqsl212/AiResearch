"""Check orientation under reassignment and the distinction between None and a string."""
from fractions import Fraction
from itertools import product
from unittest import TestCase

from ..analysis.archive import Answer, Block
from ..analysis.menus import classify, crossing, row
from ..analysis.pairs import ARMS


def menu(a, b):
    return {"id":"demo","old":{"default":a},"new":{"default":b}}


class TypePairTests(TestCase):
    def test_none_is_not_its_spelling(self):
        self.assertEqual(classify(menu("'None'","False")), ("without_none","bool+str"))
        self.assertEqual(classify(menu("None","'None'")), ("with_none","None+str"))
        self.assertEqual(classify(menu("True","None")), classify(menu("None","True")))

    def test_original_target_in_all_positions(self):
        for installed, shown, task, answer in product(range(2), range(2), ARMS, (-1,0,1)):
            block = Block("demo","demo", installed, shown, {}, {})
            for flip, arm in product(range(2), ARMS[task]):
                block.answers[flip, arm] = Answer("", answer, block.target(arm), "stop",1,"",1)
            for code in ("release_t","release_t_read"):
                r = row(menu("False","None"), block, task, code)
                for release, label in product(("old","new"), "AB"):
                    expect = "H" if code.endswith("_read") else (
                        "X" if answer < 0 else "H" if answer == int(release=="new") else "W")
                    self.assertEqual(r[release+"_"+label], expect)
                self.assertEqual(r["passed"], int(code.endswith("_read")))

    def test_mixture_boundaries_and_polarity(self):
        for a,b in product(range(-3,4), repeat=2):
            w = crossing(a,b)
            if a*b >= 0:
                self.assertIsNone(w)
            else:
                self.assertEqual(a*Fraction(w) + b*(1-Fraction(w)), 0)
                self.assertEqual(Fraction(crossing(b,a)), 1-Fraction(w))
