from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from .verify import OFFERS, certify, game, nominal, offer, one, shared


class QuestionBounds(TestCase):
    def test_grid_including_endpoints(self):
        for params in product([Q(i, 10) for i in range(11)], repeat=3):
            self.assertEqual(one(*params), shared([game(*params)])[0])
        self.assertEqual(one(Q(1, 2), Q(1, 2), Q(3)), 0)

    def test_exact_offers(self):
        rows = []
        for name, separate, common in (
                ("open", Q(137, 18), Q(31, 5)), ("cheap", Q(1277, 288), Q(31, 8)),
                ("standard", Q(137, 18), Q(31, 5)), ("expensive", Q(40, 9), Q(10, 3)),
                ("unavailable", Q(40, 9), Q(10, 3))):
            inputs = offer(name)
            games = [game(*args) for args in inputs]
            self.assertEqual(sum(one(*args) for args in inputs)*20, separate)
            self.assertEqual(shared(games)[0]*100, common)
            self.assertLess(common, separate)
            rows.extend(games)
        self.assertEqual(shared(rows)[0]*100, Q(106, 25))

    def test_common_certificate_and_corruption(self):
        rows = [game(*args) for name in OFFERS for args in offer(name)]
        loss, t, policies = shared(rows)
        self.assertEqual(t, Q(1, 2))
        self.assertEqual(certify(rows, policies, t), loss)
        with self.assertRaises(ValueError):
            certify(rows, policies, Q(0))
        policies[0] = (Q(0), Q(1), Q(0))
        with self.assertRaises(ValueError):
            certify(rows, policies, t)

    def test_nominal_and_shared_fixed_rule(self):
        self.assertEqual([100*nominal([game(*args) for args in offer(k)]) for k in OFFERS],
                         [14, 6, 14, 10, 10])
        rows = [game(*args) for args in offer("standard")]
        keep, ask, switch = (1, 0, 0), (0, 0, 1), (0, 1, 0)
        policies = [keep, keep, (Q(19, 20), 0, Q(1, 20)), ask, switch]
        self.assertEqual(certify(rows, policies, Q(1, 2)), Q(31, 500))

    def test_silence_constraint(self):
        b, a, c = offer("cheap")[-1]
        self.assertGreater(a*min(b, 1-b), c)
        keep, switch, ask = game(b, a, c)
        self.assertEqual(switch, (Q(0), Q(1, 10)))
        self.assertEqual(ask, (Q(13, 100), Q(5, 100)))
        self.assertEqual(keep, (Q(4, 5), Q(0)))
        self.assertEqual(one(b, a, c), Q(13, 180))

    def test_prices_and_infeasible_inputs(self):
        for args in ((-1, 0, 1), (2, 0, 1), (1, -1, 1), (1, 2, 1), (1, 1, -1)):
            with self.assertRaises(ValueError):
                game(*args)
        with self.assertRaises(ValueError):
            certify([game(*offer("open")[0])], [(2, 0, -1)], Q(1))
