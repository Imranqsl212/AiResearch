"""Finite counterexamples and exact checks for the exploratory H1 analysis."""
from collections import Counter, defaultdict
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mechanism as m
from design import BITS, PROFILES, Client, Task, grid
from streams import Decision, INVALID, VALID


def example(shared=False, differing=4):
    return Client("P01", "example", "0", "owner", {}, {}, "",
                  ["x", "x" if shared else "y"], ("z", "z"),
                  tuple(("value:a", "raises:T" if i < differing else "value:a")
                        for i in range(8)), "", "", "")


def deterministic_optimum(client, reveal):
    # Enumerate every function of the visible outcome and, where supplied, rate.
    # Ten equally likely randomizer positions implement the two noise levels.
    paths = []
    for wanted, rate, draw in product(BITS, (1, 9), range(10)):
        used = wanted if draw < rate else 1-wanted
        key = (client.calibration[used], rate if reveal else None)
        paths.append((wanted, key))
    keys = sorted({key for _, key in paths})
    scores = []
    for table in product(BITS, repeat=len(keys)):
        choose = dict(zip(keys, table, strict=True))
        cost = sum(outcomes[choose[key]] != outcomes[target]
                   for target, key in paths for outcomes in client.tests)
        scores.append(F(cost, 320))
    return min(scores)


def ledger_counts(src):
    """Independent historical projection. Recover H/S files from letters and call records."""
    rows = {}
    for r in src.csv("Statistics/Prospective/main_ledger.csv"):
        if r["arm"] not in ("hidden", "stated"):
            continue
        key = (r["pid"], r["profile"], r["menu"], r["flip"], r["obs"], int(r["rate"]))
        if key in rows or r["state"] != "valid" or r["letter"] not in ("A", "B"):
            raise ValueError("archived H/S key or letter")
        rows[key] = int(r["letter"] == "B") ^ int(r["flip"])
    effects = Counter()
    calls = {pid: src.obj("Inputs/Executions/"+pid+"-0.json")["calls"]
             for pid in {k[0] for k in rows}}
    for (*layout, rate), stated in rows.items():
        if rate == -1:
            continue
        pid, _, _, _, obs = layout
        hidden = rows[(*layout, -1)]
        if hidden == stated:
            continue
        # A shared observation ties, a high rate favors the observation and
        # a low rate favors its opposite. Only test outcomes that differ count.
        group = "tied" if obs == "2" else (
            "improved" if ((int(obs) == stated) == (rate == 9)) else "worse")
        effects["switches"] += 1
        for case in calls[pid][2:]:
            a, b = case["selected"]
            effects[group+"_calls"] += json.dumps(a) != json.dumps(b)
    return effects


class MechanismTests(unittest.TestCase):
    def test_optima_over_all_policies(self):
        for shared, d in product((False, True), range(9)):
            c = example(shared, d)
            mass, _, opt, full = m.enumerate_paths(c)
            self.assertEqual(sum(mass.values()), 40)
            self.assertEqual(full, 0)
            self.assertEqual(opt, tuple(deterministic_optimum(c, reveal) for reveal in BITS))
            self.assertEqual(opt[0]-opt[1], 0 if shared else F(d, 20))

    def test_same_and_different_exceptions(self):
        c = replace(example(), tests=(("raises:A", "raises:B"), ("raises:A", "raises:A"))*4)
        self.assertEqual(m.enumerate_paths(c)[2], (F(1, 4), F(1, 20)))

    def test_visible_policies(self):
        for flip, menu, rate, obs in product(BITS, BITS, (1, 9), (0, 1, 2)):
            a = m.action_rules(Task("P01", "stated", flip, menu, obs, rate))
            self.assertEqual((a["first_menu"], a["second_menu"]),
                             (a["AB"[menu]], a["AB"[1-menu]]))
            self.assertEqual(a["rate_rule"], a["observe"] if rate == 9 else a["opposite"])
            self.assertEqual(m.conditional(obs, rate, a["rate_rule"], F(1)),
                             F(1, 2) if obs == 2 else F(1, 10))

    def test_invalid_unknown_and_double_use_of_hidden(self):
        c = example(differing=8)
        panel = {c.pid: c}
        bank = {("main", name): {t: Decision("s", 0, t, "", state=VALID, choice=0)
                                 for t in grid(c.pid, False)} for name in PROFILES}
        self.assertEqual(m.status_limits(panel, bank, "registered"), (0, 0))
        self.assertEqual(m.status_limits(panel, bank, "unadapted_loader"), (-F(1, 3), F(1, 3)))
        lane = bank["main", "olmo"]
        t = Task(c.pid, "hidden", 0, 0, 0)
        lane[t] = replace(lane[t], state=INVALID, choice=None)
        # One of 3*8 hidden decisions changes loss from one half to one.
        self.assertEqual(m.status_limits(panel, bank, "registered"), (F(1, 48), F(1, 48)))
        unknown = (-F(1, 48), F(1, 48))
        self.assertEqual(m.status_limits(panel, bank, "invalid_as_unknown"), unknown)
        for state in ("unknown", "interrupted", "unlaunched"):
            lane[t] = replace(lane[t], state=state)
            self.assertEqual(m.status_limits(panel, bank, "registered"), unknown)
        del lane[t]
        self.assertEqual(m.status_limits(panel, bank, "registered"), unknown)
        with self.assertRaises(ValueError):
            m.interval("pending", None)

    def test_invalid_stated_uses_common_request_weight(self):
        c = example(differing=8)
        t = Task(c.pid, "stated", 1, 0, 0, 1)
        lane = {k: Decision("s", 0, k, "", state=VALID, choice=0) for k in grid(c.pid, False)}
        bank = {("main", name): lane for name in PROFILES}
        lane[t] = replace(lane[t], state=INVALID, choice=None)
        # File 0 has loss 0.9 here. A terminal invalid response carries 1.
        self.assertEqual(m.status_limits({c.pid: c}, bank, "registered"), (-F(1, 160), -F(1, 160)))

    def test_weight_extremes_all_vertices(self):
        for xs in ((1, 1, 1), (-3, -1, 0, 1), (-1, 2, 2, 5, 8)):
            for k in (1, 2, F(13, 4)):
                all_means = [F(sum(w*x for w, x in zip(ws, xs)), sum(ws))
                             for ws in product((1, k), repeat=len(xs))]
                self.assertEqual(m.weight_extremes(xs, k), (min(all_means), max(all_means)))
        with self.assertRaises(ValueError):
            m.weight_extremes([0, 1], F(1, 2))

    def test_product_weights_match_every_joint_vertex(self):
        for grid in ([[2]], [[-1, 1], [1, -1]], [[-5, 6, -7], [1, 2, 8], [-1, 0, -4]]):
            for a, b in ((1, 1), (2, 1), (1, 2), (2, 2), (F(3, 2), F(5, 3))):
                scores = [F(sum(row[i]*x*y for x, row in zip(wx, grid)
                                for i, y in enumerate(wy)), sum(wx)*sum(wy))
                          for wx in product((1, a), repeat=len(grid))
                          for wy in product((1, b), repeat=len(grid[0]))]
                self.assertEqual(m.product_extremes(grid, a, b), (min(scores), max(scores)))
        for grid in ([], [[]], [[1], [2, 3]]):
            with self.assertRaises(ValueError):
                m.product_extremes(grid, 2, 2)

    def test_exact_removal_counts(self):
        xs = (F(1, 9), F(-1, 6), F(-1, 6), 0, F(-1, 5), F(1, 18))
        for row in m.removal_distribution(xs):
            means = [m.avg(v) for v in combinations(xs, len(xs)-row["omitted"])]
            self.assertEqual(row["sets"], len(means))
            self.assertEqual(row["positive"], sum(x > 0 for x in means))
            self.assertEqual(row["zero"], means.count(0))
            self.assertEqual(row["min_pp"], m.pp(min(means)))
            self.assertEqual(row["max_pp"], m.pp(max(means)))
        self.assertEqual(m.concentration(xs)["ratio_exact"], "16/5")

    def test_symmetric_accounting(self):
        a = dict(pairs=3, changed_calls=9)
        b = dict(pairs=2, changed_calls=8)
        t = m.switch_terms(a, b, F(1, 100))
        self.assertEqual((t["count_pp"], t["reach_pp"]), (3.5, -2.5))
        self.assertEqual(m.switch_terms(b, a, F(1, 100))["count_pp"], -3.5)
        with self.assertRaises(ValueError):
            m.switch_terms(a, dict(pairs=0, changed_calls=0), F(1))

    def test_whole_family_denominators_and_ties(self):
        same = {p:F(1,10) for p in m.PIDS}
        r = m.operation_stress(same)
        self.assertEqual((r["draws"], r["nonnegative"], r["tied"]), (3125,3125,0))
        self.assertEqual((r["low_exact"], r["high_exact"]), ("1/10","1/10"))
        self.assertEqual(r["nonnegative_with_encode"], 3125-4**5)
        zeros = m.operation_stress(dict.fromkeys(same,F(0)))
        self.assertEqual(zeros["tied"], 3125)
        with self.assertRaisesRegex(ValueError, "all projects"):
            m.operation_stress({"P01": F(0)})

    def test_operation_summary_from_reported_family_sums(self):
        # A draw containing encode cannot reach zero. Without encode or
        # display all draws do. One display needs at least three positives.
        values = (-106,-14,0,6,6)
        effects = {f"P{i:02}": F(value,480*len(group))
                   for group,value in zip(m.FAMILIES.values(), values, strict=True) for i in group}
        r = m.operation_stress(effects)
        self.assertEqual(r["nonnegative"], 3**5+5*(4*2**3+2**4))
        self.assertEqual((r["nonnegative_with_encode"],r["tied"]), (0,1))
        self.assertEqual((r["low_exact"],r["high_exact"]), ("-13/760","1/480"))

    def test_release_partitions_and_headroom(self):
        tables, summary = m.analysis()
        m.reconcile(tables)
        stress, = tables["operation_stress"]
        self.assertEqual([480*F(stress[k+"_sum_exact"]) for k in m.FAMILIES],
                         [-106,-14,0,6,6])
        self.assertEqual((stress["nonnegative"], stress["tied"],
                          stress["nonnegative_with_encode"]), (483,1,0))
        with m.Source() as src:
            counts = ledger_counts(src)
        self.assertEqual(set(counts), {"switches", "tied_calls", "improved_calls", "worse_calls"})
        self.assertEqual(counts, {key: summary[key] for key in counts})
        parts = defaultdict(list)
        for row in tables["h1_decomposition"]:
            parts[row["axis"]].append(row)
        for rows in parts.values():
            self.assertEqual(sum(F(r["mass_exact"]) for r in rows), 1)
            self.assertEqual(sum(F(r["contribution_exact"]) for r in rows), -F(3, 400))
            self.assertEqual(sum(r["calls"] for r in rows), 10944)
            self.assertEqual(sum(r["changed_calls"] for r in rows), 840)
        self.assertEqual((summary["improved_calls"], summary["worse_calls"],
                          summary["tied_calls"]), (341, 449, 50))
        self.assertEqual((summary["invalid"], summary["missing"]), (0, 0))
        for r in tables["theoretical_headroom"]:
            self.assertEqual(F(r["gap_exact"]), F(r["available_exact"])-F(r["realized_exact"]))
        self.assertEqual(summary["concentration"]["first_positive"]["omitted"], 8)


if __name__ == "__main__":
    unittest.main()
