"""Synthetic arithmetic only. Never open the pilot summary or any run files."""
from contextlib import redirect_stdout
from fractions import Fraction as F
from io import StringIO
from itertools import combinations_with_replacement, product
import json
import unittest
from unittest.mock import patch

from . import tv
from .__main__ import main
from .report import describe, report


def grid(n, units):
    for prefix in product(range(units+1), repeat=n-1):
        last = units - sum(prefix)
        if last >= 0:
            w = tuple(F(i, units) for i in (*prefix, last))
            yield w, sum(abs(x-F(1, n)) for x in w)/2


def possible(cut, budget):
    return cut is not None and (budget > cut.radius or (budget == cut.radius and cut.attained))


class Geometry(unittest.TestCase):
    def test_each_scalar_knot_and_midpoint(self):
        distributions = list(grid(4, 8))
        for scores in product((-1, 0, 1), repeat=4):
            values = [(sum(x*y for x, y in zip(scores, w)), d) for w, d in distributions]
            knots = tv.upper(scores)
            for k in range(7):
                budget = F(k, 8)
                expected = max(v for v, d in values if d <= budget)
                self.assertEqual((knots[k//2]+knots[(k+1)//2])/2, expected)
                self.assertEqual(tv.mean(scores, tv.extreme(scores, budget)), expected)

    def test_exhaustive_three_project_joint_decisions(self):
        # For three projects, TV <= k/6 bounds each weight within k/6 of
        # 1/3. Edge endpoints are on sixths. Cutting an edge at P=0 divides
        # by a score difference of 1 or 2, so twelfths include every vertex.
        distributions = list(grid(3, 12))
        for points in combinations_with_replacement(product((-1, 0, 1), repeat=2), 3):
            yes = tv.meet(points, 0, 0)
            no, _ = tv.miss(points, 0, 0)
            samples = [(d, sum(x*p for x, (p, r) in zip(w, points)),
                        sum(x*r for x, (p, r) in zip(w, points))) for w, d in distributions]
            for k in range(5):
                budget = F(k, 6)
                cells = [(p, r) for d, p, r in samples if d <= budget]
                self.assertEqual(possible(yes, budget), any(p >= 0 and r > 0 for p, r in cells))
                self.assertEqual(possible(no, budget), any(p < 0 or r <= 0 for p, r in cells))
                best = max((r for p, r in cells if p >= 0), default=None)
                w = tv.frontier(points, budget, 0)
                if best is None:
                    self.assertIsNone(w)
                else:
                    self.assertGreaterEqual(min(w), 0)
                    self.assertEqual(sum(w), 1)
                    self.assertLessEqual(sum(abs(x-F(1, 3)) for x in w)/2, budget)
                    p, r = tv.pair(points, w)
                    self.assertGreaterEqual(p, 0)
                    self.assertEqual(r, best)

    def test_joint_open_boundary_costs_more_than_either_endpoint(self):
        points = [(0, 0), (1, 0), (0, 1)]
        target = F(3, 8)
        self.assertEqual(tv.crossing([0, 1, 0], target, False), tv.Cut(F(1, 24), True))
        self.assertEqual(tv.meet(points, target, target), tv.Cut(F(1, 12), False))
        self.assertEqual(tv.frontier(points, F(1, 12), target), (F(1, 4), target, target))
        self.assertEqual(tv.meet(points, target, F(-1)), tv.Cut(F(1, 24), True))

    def test_strictness_and_degeneracies(self):
        self.assertIsNone(tv.meet([(0, 1), (1, 0)], F(1, 2), F(1, 2)))
        self.assertIsNone(tv.meet([(1, 0)]*10, 0, 0))
        self.assertIsNone(tv.miss([(0, 1)]*10, 0, 0)[0])
        self.assertEqual(tv.miss([(0, 0), (1, 1)], F(1, 4), F(1, 4)), (tv.Cut(F(1, 4), True), 1))
        self.assertEqual(tv.crossing([1, -1], 0, True), tv.Cut(F(0), False))
        self.assertIsNone(tv.crossing([0, 0], 0, True))


def fixture():
    def rates(p, r):
        return dict(preservation=p, repair=r, success=(p+r)/2)

    def view(n, kept, repaired):
        mass = 5*n
        return dict(rows=n, working_mass=mass, faulty_mass=mass, kept_mass=kept,
                    repaired_mass=repaired, **rates(kept/mass, repaired/mass))

    def profile(sign):
        projects, deltas = {}, {}
        for i in range(1, 11):
            uid = f"U{i:02d}"
            effect = 25 if i in (2, 6) else 0
            projects[uid] = dict(masked=view(4, 5, 5), raw=view(20, 25+effect, 25+effect*sign))
            deltas[uid] = rates(effect/100, effect*sign/100)
        edit = dict(by_project=projects, raw_minus_masked=rates(.05, .05*sign),
                    guarded=dict(raw=view(200, 300, 250+50*sign), masked=view(40, 50, 50)),
                    sensitivity=dict(per_project=deltas, equal_organization=rates(1/36, sign/36)))
        usage = {k: dict(rows=720, seconds=1, generated_tokens=1) for k in ("edit", "one", "pair")}
        return dict(usage=usage, interfaces=dict(edit=edit))

    return dict(blocks=20, by_profile=dict(t=profile(-1), g=profile(0)))


class Summary(unittest.TestCase):
    def test_margins_and_witnesses_at_a_positive_distance(self):
        parts = fixture()["by_profile"]["t"]["interfaces"]["edit"]["by_project"]
        # Two opposing projects (.25, -.25) and (0, .25). Eight neutral.
        parts["U06"]["raw"].update(kept_mass=25, repaired_mass=50)
        d = describe(parts)
        for margin, attained in (("1/20", True), ("1/40", False)):
            event = d["joint"][margin]["meet"]
            self.assertEqual(event["radius"], F(1, 10))
            self.assertEqual(event["attained"], attained)
            w = event["boundary"]["weights"]
            self.assertEqual(sum(abs(x-F(1, 10)) for x in w)/2, event["radius"])
            self.assertEqual(w[1]/4, F(1, 20))
            self.assertEqual((w[5]-w[1])/4 > -F(margin), attained)
            if not attained:
                step = event["toward"]["weights"]
                near = [(999*x+y)/1000 for x, y in zip(w, step)]
                self.assertGreaterEqual(near[1]/4, F(1, 20))
                self.assertGreater((near[5]-near[1])/4, -F(margin))
        self.assertEqual(d["preservation"]["reversals"]["=0"]["radius"], F(1, 10))
        self.assertIsNone(d["preservation"]["reversals"]["<0"])

    def test_both_profiles_and_owner_weights(self):
        data = report(json.dumps(fixture()).encode())
        t, g = (data["profiles"][k] for k in ("t", "g"))
        self.assertIsNone(t["joint"]["1/20"]["meet"])
        self.assertEqual(g["equal_projects"]["absolute_repair"]["raw"], F(1, 4))
        self.assertEqual(g["equal_owners"]["tv"], F(4, 45))
        self.assertEqual(g["equal_owners"]["preservation"], F(1, 36))
        self.assertEqual(g["drop_two"]["worst"]["preservation"]["omitted"], ("U02", "U06"))
        self.assertEqual(g["drop_two"]["passing"], {"1/20": 28, "1/40": 28})
        event = g["joint"]["1/20"]["miss"]
        self.assertEqual(event["radius"], 0)
        self.assertFalse(event["attained"])
        self.assertTrue(event["boundary"]["meets"]["1/20"])
        self.assertFalse(event["toward"]["meets"]["1/20"])

    def test_refuse_incomplete_or_inconsistent_data(self):
        for key in ("t", "g"):
            data = fixture()
            data["by_profile"][key]["interfaces"]["edit"]["by_project"]["U01"]["raw"]["kept_mass"] += 1
            with self.assertRaises(ValueError):
                report(json.dumps(data).encode())
        for raw in (b'{"blocks":20,"blocks":20}', json.dumps(dict(fixture(), blocks=19)).encode()):
            with self.assertRaises(ValueError):
                report(raw)

    def test_cli_both_formats(self):
        def run(*args):
            out = StringIO()
            with patch("sys.argv", ["sensitivity", "synthetic", *args]), redirect_stdout(out), \
                    patch("pathlib.Path.read_bytes", return_value=json.dumps(fixture()).encode()):
                main()
            return out.getvalue()
        self.assertIn("Granite 4.0 Micro", run())
        self.assertEqual(run("--json"), run("--json"))
        self.assertEqual(json.loads(run("--json"))["profiles"]["t"]["equal_projects"]["repair"], "-1/20")


if __name__ == "__main__":
    unittest.main()
