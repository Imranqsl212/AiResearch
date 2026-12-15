"""Small literal reshuffles without packing, centering or taking complements."""
from collections import Counter
from itertools import combinations,product
import unittest

from .lottery import distribution,measure


def small(k,n):
    outcomes = Counter()
    for ix in combinations(range(18),k):
        x = sum(a for i,a in enumerate((1,4,5,6,9,-25)) if i in ix)
        y = sum(a for i,a in enumerate((9,6,5,4,1,-25)) if i not in ix)
        outcomes[x,y] += 1
    table = {(0,0):1}
    for _ in range(n):
        combined = Counter()
        for ((l,r),w),((x,y),c) in product(outcomes.items(),table.items()):
            combined[x+l,y+r] += w*c
        table = combined
    return table


class Allocation(unittest.TestCase):
    def test_exact(self):
        for k in range(19):
            n = 3
            observed = small(k,n)
            self.assertEqual(observed,dict(distribution(k,n)))
            pair = measure(k,n)[0]
            self.assertEqual(pair,[sum(p for (x,y),p in observed.items() if 4*x>=5*n and d*y> -5*n)
                                   for d in (4,8)])

    def test_fortieth(self):
        for k in [1,17]:
            self.assertEqual(small(k,40),dict(distribution(k,40)))
