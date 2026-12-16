"""Independent vote and utility calculations on the fixed extreme assignments."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import factorial
from unittest import TestCase

from .dispatch import action, audit, visible, visible_calls
from ..js_transfer.plan import plan


class Dispatch(TestCase):
    def test_uniform_reordering(self):
        # Classify a common permutation by which original column becomes visible.
        actual = audit()
        self.assertEqual(actual["optimal_counts"],{"56":2,"112":8})
        m = actual["choices"]
        self.assertEqual(actual["triples"],120)
        # 23 of 28 installations can change. Two producers per installation.
        self.assertEqual(m["success"],2*(23*(9+9)+5*(1+9)))
        self.assertEqual(m["preserved"],2*(23*9+5*(1+9)))
        self.assertEqual(m["repaired"],2*23*9)
        samples = sum(q["success"]*factorial(9) for q in actual["single"])
        self.assertEqual(F(samples,factorial(10)*1120),F(267,350))
        optimal = sum(q["optimal"]*factorial(9) for q in actual["single"])
        self.assertEqual(F(optimal,factorial(10)*112),F(9,10))

    def test_every_ordering(self):
        low = [tuple(i==j for i in range(10)) for j in range(10)]
        high = [tuple(not x for x in v) for v in low]
        for subset in combinations(range(10),3):
            for v in low:
                self.assertTrue(action(v,subset,True))
                self.assertFalse(action(v,subset,False))
            for v in high:
                self.assertFalse(action(v,subset,True))
                self.assertTrue(action(v,subset,False))
        # First bit zero, second one. Even if the second query is chosen on the fly,
        # both classes can give this transcript.
        for first in range(10):
            for next_after_zero in set(range(10))-{first}:
                for v in [low[next_after_zero],high[first]]:
                    self.assertEqual((v[first],v[next_after_zero]),(False,True))

    def test_active_runner(self):
        label = Counter()
        for uid,(s,x,d,bits),m in visible_calls():
            self.assertEqual(sum(bits),m["n"])
            label[uid,m["n"]] += 1
        self.assertEqual(Counter(label.values()),{4:28})
        for entry in plan("g"):
            m,p = entry["meta"],entry["prompt"]
            if m["view"]!="raw" or m["mode"]!="edit":
                continue
            other = p.replace("Today Iris ","Today X ").replace(
                "Today Opal ","Today Iris ").replace("Today X ","Today Opal ")
            self.assertNotEqual(other,p)
            self.assertEqual(sum(visible(other)[-1]),5)
