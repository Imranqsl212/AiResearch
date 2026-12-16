"""Synthetic state, offer, constraint and integration checks."""

import unittest
from itertools import product

from .verify import STATES, Outcome, audit_cell, broker, conditional, integrate


class FeeAuditTests(unittest.TestCase):
    def test_six_states(self):
        for a, pct in product(range(11), range(101)):
            args = "ASK", 45, a, "A"
            gains = [conditional(*args, *s).loss - conditional(*args, *s, pct).loss
                     for s in STATES]
            # Working R/K/F, then faulty R/K/F.
            self.assertEqual(gains, [45 - pct, 45, 45 - pct,
                                     45 + pct - 10 * a, 45, 45])

    def test_optimal_continuous_value_and_ties(self):
        for a, label in product(range(11), "AB"):
            for fee in {0, max(0, 5 * a - 1), 5 * a, 5 * a + 1, 100}:
                with self.subTest(a=a, label=label, fee=fee):
                    expected = (5 * a, fee - 5 * a) if fee > 5 * a else (None, 0)
                    self.assertEqual(broker("ASK", fee, a, label), expected)
                    self.assertEqual(broker("LOG", fee, a, label),
                                     (0, fee) if fee else (None, 0))

    def test_constraints(self):
        for a in range(11):
            original = [conditional("ASK", 45, a, "B", *s) for s in STATES]
            eligible = {"deterministic": [], "preserve_repairs": [], "budget": []}
            equal_budget = []
            for pct in range(101):
                alt = [conditional("ASK", 45, a, "B", *s, pct) for s in STATES]
                paired = list(zip(original, alt))
                gain = min(x.loss - y.loss for x, y in paired)
                if pct in (0, 100):
                    eligible["deterministic"].append(gain)
                if all(y.repaired >= x.repaired for x, y in paired):
                    eligible["preserve_repairs"].append(gain)
                if all(y.orders <= x.orders for x, y in paired):
                    eligible["budget"].append(gain)
                if all(y.orders == x.orders for x, y in paired):
                    equal_budget.append(pct)
            for gains in eligible.values():
                self.assertEqual(max(gains), 45 - 10 * a)
            self.assertEqual(equal_budget, [] if a else [0])

    def test_direct_actions_and_invalid_fallback(self):
        for label, action in product("AB", ("A", "B", None)):
            self.assertEqual(broker(action, 45, 8, label), (None, 0))
            expected = 100 if action and action != label else 0
            for state in STATES:
                self.assertEqual(conditional(action, 45, 8, label, *state).orders, expected)

    def test_same_broker_different_posterior_and_delivery(self):
        row = dict(start=1, producer=1, labels="BA", price=45, availability=8, n=9)
        pct, guarantee = broker("ASK", 45, 8, "A")
        self.assertEqual((pct, guarantee), (40, 5))
        self.assertEqual(integrate(row, "ASK", "R"), Outcome(47, 90, 8, 8))
        self.assertEqual(integrate(row, "ASK", "R", pct), Outcome(42, 54, 4, 40))
        self.assertEqual(integrate(row, "ASK", "F", pct), Outcome(46, 54, 0, 40))
        self.assertEqual(integrate(row, "ASK", "K", pct), Outcome(10, 90, 0, 40))
        row["producer"] = 0
        self.assertEqual(integrate(row, "ASK", "R"), Outcome(63, 10, 72, 72))
        self.assertEqual(integrate(row, "ASK", "R", pct), Outcome(58, 6, 36, 40))
        self.assertEqual(integrate(row, "B", "R"), Outcome(10, 0, 90, 100))

    def test_cell_fees_and_baseline_mismatch(self):
        row = dict(start=0, producer=0, labels="AB", price=45, availability=8, n=5)
        items = [(row, "ASK", "F"), (row, "LOG", "K")]
        evidence = {
            "actions": {"ASK": 1, "LOG": 1},
            "selection": {"observed": dict(loss=150, kept=100, repaired=40, orders=40)},
            "implementation": {"observed": dict(loss=190, kept=100, repaired=0, orders=40)},
        }
        self.assertEqual(audit_cell(items, evidence), dict(
            guaranteed=50, ask_removed=1, log_removed=1, fees_saved=90, orders_delta=0,
            perfect_saved=50, perfect_kept_delta=-20, perfect_repaired_delta=-20,
            ticket_saved=70, ticket_kept_delta=-20, ticket_repaired_delta=0))
        evidence["selection"]["observed"]["orders"] = 0
        with self.assertRaisesRegex(ValueError, "baseline"):
            audit_cell(items, evidence)

    def test_invalid_offers(self):
        for price, availability in ((-1, 2), (0, -1), (20, 11), (45, 0.8)):
            with self.assertRaises(ValueError):
                broker("ASK", price, availability, "B")


if __name__ == "__main__":
    unittest.main()
