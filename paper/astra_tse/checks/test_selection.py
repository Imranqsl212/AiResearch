"""Tiny examples for repeated deck pairs and selective package attendance."""
from collections import Counter
from fractions import Fraction
from itertools import combinations,product
from unittest import TestCase

from ..analysis.selection import attempted,weights
from .selection import ways


class Selection(TestCase):
    def test_repetition_changes_weights(self):
        rows = [dict(case=k,high="A",low=y,direct=int(y=="X"),evidence=0,exact=2,delta=0,one=0,two=0)
                for k,y in enumerate("XXY")]
        scores = weights(rows)
        self.assertEqual(scores["keys"],2)
        self.assertEqual(scores["per_site"]["direct"],str(Fraction(2,3)))
        self.assertEqual(scores["per_key"]["direct"],"1/2")
        self.assertEqual(scores["delete"][2]["direct"],2)
        with self.assertRaises(ValueError):
            weights(rows+[rows[0]])

    def test_which_seven_arrive_can_change_direction(self):
        table = dict(run=dict(a=1,b=0,c=0),pickrun=dict(a=0,b=1,c=0))
        totals = attempted(table,{"a","b"},{"b"})
        self.assertEqual(totals["marks"]["attempted"]["counts"],dict(run=1,pickrun=1))
        self.assertEqual(totals["marks"]["returning"]["counts"],dict(run=0,pickrun=1))
        self.assertEqual(totals["subsets"]["run"]["counts"],{"1":1,"-1":1})
        with self.assertRaises(ValueError):
            attempted(table,{"a","b"},{"c"})

    def test_enumeration_matches_multiplicities(self):
        for cells in product((-1,0,1),repeat=4):
            for n in range(len(cells)+1):
                counts = Counter(str(sum(x)) for x in combinations(cells,n))
                self.assertEqual(dict(counts),ways(cells,n))
