"""Enumerate trees of small resamples without sharing the dynamic program."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from unittest import TestCase
from .bootstrap_audit import distribution, endpoints


class ExactDistributionTests(TestCase):
    def test_variable_block_size_and_ties(self):
        values=[F(-1,12),F(1,5),F(2,7),F(-2,5),F(-1,12)]
        for groups in (((0,),(1,2,3),(4,)),((0,4),(1,),(2,3)),tuple((i,) for i in range(5))):
            sample=[]
            for selection in product(groups,repeat=len(groups)):
                observed=[values[i] for g in selection for i in g]
                sample.append(sum(observed)/len(observed))
            self.assertEqual(distribution(values,groups),Counter(sample))
            expected=tuple(sorted(sample)[(len(sample)*k-1)//40] for k in (1,39))
            self.assertEqual(endpoints(distribution(values,groups)),expected)

    def test_identities_and_boundaries(self):
        self.assertEqual(endpoints({F(1):1,F(0):38,F(-1):1}),(F(-1),F(0)))
        self.assertEqual(endpoints(distribution([F(1,4)]*3,[(0,),(1,),(2,)])),(F(1,4),F(1,4)))
