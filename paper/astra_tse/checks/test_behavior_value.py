"""Exhaust binary policies instead of assuming the sign of a value-of-information formula."""
from fractions import Fraction as F
from itertools import product
import unittest

from ..analysis.behavior_value import reduction


def enumerate_actions(old, new, distinct, hits):
    """Draw ten cards under two equally likely settings, without computing a posterior."""
    # Use units of quarter loss. The nonnegative offset keeps all losses in [0,4].
    cost = {0:(max(0,old),max(0,-old)),1:(max(0,new),max(0,-new))}
    available = {}
    for policy in product((0,1),repeat=2):
        total = 0
        for z,draw in product((0,1),range(10)):
            producer = z if draw<hits else 1-z
            action = policy[producer if distinct else 0]
            total += cost[z][action]
        available[policy] = total
    no_signal = min(available[0,0],available[1,1])
    return F(no_signal-min(available.values()),80)


class BehaviorValue(unittest.TestCase):
    def test_every_four_input_difference_and_deck(self):
        for old,new,different,hits in product(range(-4,5),range(-4,5),(False,True),range(11)):
            by_card = enumerate_actions(old,new,different,hits)
            claim = reduction(F(old,4),F(new,4),different,F(hits,10))
            self.assertEqual(claim,by_card,(old,new,different,hits))

    def test_distinct_observation_with_no_action_value(self):
        self.assertEqual(reduction(F(1),F(1,4),True,F(9,10)),0)
        self.assertEqual(reduction(F(1),F(-1,4),True,F(4,5)),0)
        self.assertEqual(reduction(F(1),F(-1,4),True,F(9,10)),F(1,16))

    def test_calibrated_rule_can_lose_to_fixed_choice(self):
        # Calibration says keep for the old setting and switch for the new one.
        # On the test set switching is always wrong, so a conditioned choice loses.
        best_gain = reduction(-1,-1,True,F(9,10))
        fixed_loss,signal_loss = F(0),F(1,2)
        self.assertEqual(best_gain,0)
        self.assertLess(fixed_loss-signal_loss,0)

    def test_calibrated_gain_can_exceed_the_fitted_difference(self):
        # Same calibration, now switching is always right on test.
        best_gain = reduction(1,1,True,F(9,10))
        fixed_loss,signal_loss = F(1),F(1,2)
        self.assertGreater(fixed_loss-signal_loss,best_gain)
        self.assertEqual(best_gain,0)


if __name__=="__main__":
    unittest.main()
