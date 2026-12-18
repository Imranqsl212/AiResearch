"""Check all two-output overlap types including those absent from the seven packages."""
from collections import Counter
from itertools import product
from unittest import TestCase

from ..analysis.projection import category, choice, count_loss
from .projection import classify


class Support(TestCase):
    def test_every_four_observation_pattern(self):
        tally = Counter()
        for cells in product(range(4),repeat=4):
            ref,dest = cells[:2],cells[2:]
            by_sets = category(set(ref),set(dest))
            by_cells = classify([[goal==v for v in dest] for goal in ref])
            self.assertEqual(by_cells,by_sets)
            tally[by_sets] += 1
            fixed = min(sum(goal!=v for goal in ref) for v in dest)
            oracle = sum(min(goal!=v for v in dest) for goal in ref)
            self.assertEqual(fixed>oracle,by_sets=="both")
        self.assertEqual(set(tally),{"same","file","setting","both","partial","disjoint"})

    def test_absent_file_never_scores(self):
        for selected in (0,1,None):
            same = {i:((5,5),(5,5)) for i in range(4)}
            self.assertEqual(count_loss(same,[9,1],selected),40 if selected is None else 0)

    def test_copying_most_likely_value_can_fail(self):
        calibration = [[2,0],[2,0]]
        requested = [10,0]
        a = choice("likely",None,0,1,requested,calibration)
        b = choice("calibration",None,0,1,requested,calibration)
        self.assertEqual((a,b),(0,1))
        repeat = {i:(("a","a"),("b","a")) for i in range(4)}
        self.assertEqual(count_loss(repeat,requested,a),40)
        self.assertEqual(count_loss(repeat,requested,b),0)

    def test_cost_weighting_and_binding_ties(self):
        self.assertEqual(choice("calibration",None,0,1,[9,1],[[1,0],[0,1]]),1)
        self.assertEqual(choice("calibration",None,0,1,[1,9],[[1,0],[0,1]]),0)
        for tag in ("calibration","likely"):
            for base in (0,1):
                self.assertEqual(choice(tag,None,base,1,[5,5],[[1,0],[0,1]]),0)
