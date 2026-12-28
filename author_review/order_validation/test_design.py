"""SYNTHETIC DATA ONLY. Check prospective probability-row arithmetic offline."""
from collections import Counter
from fractions import Fraction
from itertools import product
import unittest


def risk_bounds(d, posterior0, choice):
    """Endpoints in eightieths. Physical file indices are distinct from letters."""
    if (type(d) is not int or not 0 <= d <= 8 or
            type(posterior0) is not int or posterior0 not in (1, 5, 9)):
        raise ValueError("invalid design cell")
    if choice == "missing":
        return 0, 80
    if choice == "invalid":
        return 80, 80
    if type(choice) is not int or choice not in (0, 1):
        raise ValueError("unclassified status")
    loss = d * (posterior0 if choice else 10 - posterior0)
    return loss, loss


def spread_bounds(d, posterior0, small, large):
    s, l = (risk_bounds(d, posterior0, reply) for reply in (small, large))
    if posterior0 == 5:
        return 0, 0
    return s[0] - l[1], s[1] - l[0]


def sharp_p(block_sums):
    """Flip whole blocks only, conditional on all other design draws."""
    counts = Counter({0: 1})
    for value in block_sums:
        if type(value) is not int or abs(value) > 160:
            raise ValueError("need complete block sums in eightieths")
        new = Counter()
        for total, n in counts.items():
            new[total + value] += n
            new[total - value] += n
        counts = new
    obs = abs(sum(block_sums))
    return Fraction(sum(n for k, n in counts.items() if abs(k) >= obs),
                    2 ** len(block_sums))


class SyntheticDesign(unittest.TestCase):
    def test_risk_matches_every_request_and_call(self):
        for d, p0, file in product(range(9), (1, 5, 9), (0, 1)):
            outcomes = [tuple(range(8)), tuple(i + (i < d) for i in range(8))]
            loss = sum(outcomes[file][i] != outcomes[int(ticket >= p0)][i]
                       for ticket in range(10) for i in range(8))
            self.assertEqual((loss, loss), risk_bounds(d, p0, file))

    def test_switches_and_ties(self):
        self.assertEqual((64, 64), spread_bounds(8, 9, 1, 0))
        self.assertEqual((-64, -64), spread_bounds(8, 1, 1, 0))
        self.assertEqual((0, 0), spread_bounds(0, 9, 1, 0))
        self.assertEqual((0, 0), spread_bounds(8, 5, 1, 0))
        self.assertEqual((0, 0), spread_bounds(8, 5, "missing", "invalid"))

    def test_invalid_and_unknown_are_different(self):
        self.assertEqual((72, 72), spread_bounds(8, 9, "invalid", 0))
        self.assertEqual((-8, 72), spread_bounds(8, 9, "missing", 0))
        self.assertEqual((-80, 80), spread_bounds(8, 9, "missing", "missing"))
        with self.assertRaises(ValueError):
            sharp_p([None])

    def test_slot_randomization_by_exhaustion(self):
        # Arbitrary fixed slot losses under the sharp null (including drift).
        slots = [(0, 10, 20, 30), (1, 9, 1, 1), (80, 0, 24, 0),
                 (4, 36, 36, 4), (15, 15, 15, 15)]
        totals = Counter()
        for bits in product((0, 1), repeat=len(slots)):
            small, large = 0, 0
            for row, b in zip(slots, bits):
                small += row[b] + row[3 - b]
                large += row[1 - b] + row[2 + b]
            totals[small - large] += 1
        for signs in product((-1, 1), repeat=len(slots)):
            blocks = [s * (a - b - c + d) for (a, b, c, d), s in zip(slots, signs)]
            tail = sum(n for k, n in totals.items() if abs(k) >= abs(sum(blocks)))
            self.assertEqual(Fraction(tail, sum(totals.values())), sharp_p(blocks))

    def test_reject_invalid_cell_types(self):
        for args in [(True, 1, 0), (2, True, 1), (2, 9, False), (3, 9.0, 1)]:
            with self.assertRaises(ValueError):
                risk_bounds(*args)

    def test_exact_resolution(self):
        self.assertEqual(1, sharp_p([]))
        self.assertEqual(1, sharp_p([0] * 256))
        self.assertEqual(Fraction(1, 16), sharp_p([8] * 5))
        self.assertEqual(Fraction(1, 32), sharp_p([-8] * 6 + [0] * 250))
        self.assertEqual(1, sharp_p([64, -64]))

    def test_schedule_with_shared_calibration(self):
        def sizes(shared):
            observations = (2,) if shared else (0, 1)
            blocks = list(product(observations, (1, 9), (0, 1), (0, 1)))
            controls = list(product(("copy", "named"), (0, 1), (0, 1), (0, 1)))
            return len(blocks) * 4 + len(controls)

        self.assertEqual(48, sizes(True))
        self.assertEqual(1280, 16 * sizes(False))
        # Eight informative and eight shared clients retain equal weights.
        project_means = [Fraction(64, 80)] * 8 + [Fraction(0)] * 8
        self.assertEqual(Fraction(2, 5), sum(project_means) / 16)
        self.assertNotEqual(Fraction(2, 5), Fraction(32 * 64, (32 + 16) * 80))


if __name__ == "__main__":
    unittest.main()
