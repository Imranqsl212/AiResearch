"""Small spaces where it is feasible to enumerate every resampling index sequence."""
from collections import Counter
from fractions import Fraction
from itertools import product
from unittest import TestCase, main

from .bootstrap import band
from ..analysis import finite


class Enumerate(TestCase):
    def audit(self, groups):
        n = len(groups)
        enumerated = Counter()
        fractions = []
        for seq in product(groups, repeat=n):
            num, den = (sum(field) for field in zip(*seq))
            enumerated[num, den] += 1
            fractions.append(Fraction(num, den))
        fractions.sort()
        self.assertEqual(enumerated, finite.coefficients(groups))
        interval = finite.interval(groups)
        for cut, rank in enumerate((1, 39)):
            k = (rank*n**n - 1)//40
            expected = fractions[k]
            self.assertEqual(expected, Fraction(interval["fractions"][cut+1]))
            self.assertEqual(interval["bracket_counts"][cut],
                             [str(sum(x < expected for x in fractions)),
                              str(sum(x <= expected for x in fractions))])
        self.assertEqual(interval["support"], len(set(fractions)))

    def test_all_draws(self):
        for groups in (((0, 1),), ((-2, 4), (-1, 2)), ((1, 1), (0, 1), (1, 1)),
                       ((0, 1), (1, 2), (-1, 3)), ((2, 5), (0, 1), (1, 2), (-2, 2)),
                       ((1, 1), (2, 2), (-1, 5), (0, 1), (0, 1))):
            self.audit(groups)

    def test_group_and_project_weights(self):
        owners = {"a": "x", "b": "x", "c": "y"}
        scores = {"a": 1, "b": 0, "c": 1}
        for scheme, point in (("project", "2/3"), ("namespace", "2/3"), ("equal_namespace", "3/4")):
            groups = finite.grouping(owners, scheme, scores, base=1)
            self.audit(groups)
            self.assertEqual(finite.interval(groups)["fractions"][0], point)

    def test_no_interpolation(self):
        self.assertEqual(band(list(range(40)), [1]*40), [0, 95])
        self.assertEqual(band(list(range(-40, 1)), [2]*41), [-48.75, -1.25])

    def test_invalid(self):
        for support in ((), ((1, 0),), ((2, 1),), ((-4, 2),)):
            with self.assertRaises(ValueError):
                finite.coefficients(support)


if __name__ == "__main__":
    main()
