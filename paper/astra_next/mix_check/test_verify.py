"""Artificial examples only. No study files are opened."""

from collections import Counter
from itertools import product
from math import comb
import unittest

if __package__:
    from .verify import changes, quantile, report, resample
else:
    from verify import changes, quantile, report, resample


def example():
    arms = [("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
    arms.extend(product(("raw", "posterior", "count"), (1, 4, 5, 6, 9), (None,)))
    roster = product("tg", range(1, 11), (0, 1), (0, 1), ("edit", "one", "pair"), arms)
    for i, (profile, u, s, p, mode, (view, n, reply)) in enumerate(roster):
        row = dict(trial_id=str(i), profile=profile, uid=f"U{u:02}", start=s, producer=p,
                   mode=mode, view=view, n=n, confirmation=reply)
        if mode == "edit" and view in ("raw", "masked"):
            weights = [5, 5]
            if n is not None:
                weights[p], weights[1 - p] = n, 10 - n
            if profile == "t":
                # Invalid Masked delivery. Raw picks the likelier goal, keeping ties.
                valid = n is not None
                joint = None if not valid else (s if n == 5 else p if n > 5 else 1 - p)
            else:
                # Masked switches. Raw submits an admissible edit satisfying neither goal.
                valid, joint = True, (1 - s if n is None else None)
            row.update(goal_tenths=weights, valid=valid, joint=joint,
                       guarded_joint=joint if valid else s)
        yield row


class ArtificialTests(unittest.TestCase):
    def test_changes(self):
        vectors = changes(example())
        self.assertEqual(len(vectors), 10)
        for vector in vectors.values():
            self.assertEqual(vector, [-20, 60, 0, -100])

    def test_incomplete_duplicate_and_inconsistent(self):
        rows = list(example())
        for bad, reason in ((rows[:-1], "incomplete"), ([rows[0], *rows], "duplicate"),
                            ([dict(rows[0], guarded_joint=None)], "guarded"),
                            ([dict(rows[0], goal_tenths=[6, 4])], "weights")):
            with self.assertRaisesRegex(ValueError, reason):
                changes(bad)

    def test_all_ordered_triples(self):
        groups = (("A",), ("B",), ("C", "D"))
        vectors = dict(A=(2, -3, 4, 5), B=(-7, 8, 9, 10), C=(12, 0, -2, 7), D=(1, 1, 1, 6))
        full, states = resample(vectors, groups)

        def direct(draw):
            names = sum(draw, ())
            projects = [sum(vectors[u][i] for u in names) for i in range(4)]
            owners = [sum(sum(vectors[u][i] for u in g) * (2 if len(g) == 1 else 1)
                          for g in draw) for i in range(4)]
            return len(names), *projects, *owners

        self.assertEqual(full, direct(groups))
        self.assertEqual(states, Counter(direct(d) for d in product(groups, repeat=3)))

    def test_nine_owner_binomial(self):
        vectors = {f"U{i:02}": [0, 0, 5, -4] for i in range(1, 11)}
        vectors["U02"] = [100, -50, 5, -4]
        result = report(vectors)
        # k draws of U02+U06. Only k=1 passes under owner weights. Under
        # project weights k=1 lands exactly on the excluded -5 repair boundary.
        inside = sum(comb(9, k) * 8 ** (9 - k) for k in range(4))
        self.assertEqual(result["t"]["project"], {
            "estimate": ["10", "-5"], "marginal": [["0", "25"], ["-25/2", "0"]],
            "radius": "15", "inside": inside, "pass": 0, "total": 9**9})
        self.assertEqual(result["t"]["owner"], {
            "estimate": ["50/9", "-25/9"], "marginal": [["0", "50/3"], ["-25/3", "0"]],
            "radius": "100/9", "inside": inside, "pass": 9 * 8**8, "total": 9**9})
        for weight in ("project", "owner"):
            self.assertEqual(result["g"][weight], {
                "estimate": ["5", "-4"], "marginal": [["5", "5"], ["-4", "-4"]],
                "radius": "0", "inside": 9**9, "pass": 9**9, "total": 9**9})

    def test_exact_cdf_edges(self):
        hist = Counter({2: 1, 0: 1, 1: 38})
        self.assertEqual(quantile(hist, 1, 40), (0, 1))
        self.assertEqual(quantile(hist, 39, 40), (1, 39))
        self.assertEqual(quantile(Counter({0: 19, 1: 1}), 19, 20), (0, 19))


if __name__ == "__main__":
    unittest.main()
