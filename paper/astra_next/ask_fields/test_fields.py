"""Regression checks for the public design, including nonuniform balanced weights."""
from fractions import Fraction as F
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import sys
import unittest

if __package__:
    from . import verify as v
    from . import printed
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import verify as v
    import printed


class Fields(unittest.TestCase):
    def test_frozen_design(self):
        self.assertEqual(v.verify()["open"]["hand"]["correct"], 176)

    def test_both_plans(self):
        report = printed.verify()
        self.assertEqual((report["decisions_checked"], report["distinct_prompts"]), (2000, 1000))
        expected = v.verify()
        for key in ("posterior", "ask_gate"):
            self.assertEqual(report["per_profile"][key], expected[key])
        self.assertEqual(report["per_profile"]["ceilings"], expected["fitted"])
        for old, name in zip(("always_ask", "fixed_guess", "hand", "batch", "swap_hand", "shared_hand"),
                             ("always", "fixed", "hand", "batch", "swap", "shared"), strict=True):
            self.assertEqual(report["per_profile"]["open"][name], expected["open"][old])

    def test_printed_mutations(self):
        rows = list(printed.decisions("g"))
        raw = next(r for r in rows if r["meta"]["arm"] == "open")
        text = raw["prompt"]
        view = printed.parse(text)[1]
        self.assertIsNone(view.tally)
        self.assertIsNone(view.prob_a)
        for a, b in (("A=?/10", "A=4/10"), ("Client confirmation: ?", "Client confirmation: A"),
                     ("is equally likely", "is very likely"),
                     ("a mode. Its true", "a mode. Its false"),
                     (", ".join(view.order), ", ".join(reversed(view.order)))):
            self.assertIn(a, text)
            with self.assertRaises(ValueError):
                printed.parse(text.replace(a, b))
        raw["schema"]["properties"]["answer"]["enum"].reverse()
        with self.assertRaises(ValueError):
            printed.decode(raw)
        known = next(r for r in rows if r["meta"]["arm"] == "standard" and r["meta"]["n"] == 9)
        known["meta"]["producer"] ^= 1
        with self.assertRaises(ValueError):
            printed.decode(known)

    def test_worlds_and_validity(self):
        ties = 0
        for arm in v.OFFERS:
            for row in v.menu(arm):
                x = row.view
                other = "A" if row.producer == "B" else "B"
                losses = {}
                for action in (*v.ACTIONS, None):
                    total = 0
                    for match, slot in product(x.matches, range(10)):
                        target = row.producer if match else other
                        deployed = x.installed
                        if action in ("ASK", "LOG"):
                            total += x.fee
                            if action == "ASK" and slot < x.timely:
                                deployed = target
                        elif action in ("A", "B"):
                            deployed = action
                        total += 100*(deployed != target)
                    losses[action] = F(total, 100)
                for action, loss in losses.items():
                    valid_hit = int(action is not None and loss == min(losses.values()))
                    self.assertEqual(v.score(row, action), (valid_hit, loss))
                ties += v.score(row, "A")[0] and v.score(row, "B")[0]
        self.assertEqual(ties, 80)

    def test_weights(self):
        rows = list(v.menu("open"))

        def weight(r):
            return F(int(r.project[-2:])*(sum(r.view.matches)-1), 1+int(r.view.installed == "B"))

        optimum = v.weighted(rows, weight)
        self.assertEqual(optimum["hits"], sum(weight(r)*v.score(r, v.raw(r.view, "B"))[0] for r in rows))
        for bad in (lambda r: 0, lambda r: -1, lambda r: 1+(r.producer == "A")):
            with self.assertRaises(ValueError):
                v.weighted(rows, bad)
        with self.assertRaises(ValueError):
            v.weighted(rows[1:], weight)

    def test_weighted_fit_brute_force(self):
        rows = [r for r in v.menu("open") if sum(r.view.matches) in (1, 4)]
        values = []
        for lo, mid in product(v.ACTIONS, repeat=2):
            hits = loss = total = 0
            for row in rows:
                p = F(1 if row.producer == "A" else 5, 7)
                h, cost = v.score(row, lo if sum(row.view.matches) == 1 else mid)
                hits += p*h
                loss += p*cost
                total += p
            values.append((hits, -loss/total))
        actual = v.fit(rows, lambda x: sum(x.matches), lambda r: F(1 if r.producer == "A" else 5, 7))
        self.assertEqual(max(values), (actual["hits"], -F(actual["loss_at_max"])))
        self.assertEqual(min(-m for _, m in values), F(actual["best_loss"]))

    def test_batch_and_missing_peers(self):
        views = [r.view for r in v.menu("standard")]
        policy = v.batch(reversed(views))
        self.assertEqual(v.summary(list(v.menu("open")), policy)["correct"], 200)
        with self.assertRaises(ValueError):
            v.batch([x for x in views if x.tally != 9])
        with self.assertRaises(ValueError):
            v.batch([r.view for r in v.menu("standard", "shared")])

    def test_fresh_subsets(self):
        for k in range(9):
            hist = defaultdict(Counter)
            for subset in combinations(range(1, 9), k):
                for n in v.RATES:
                    key = sum(i < n for i in subset)
                    if n in (4, 5, 6):
                        hist[key]["ASK"] += 2
                    else:
                        hist[key]["A"] += 1
                        hist[key]["B"] += 1
            denominator = sum(sum(h.values()) for h in hist.values())
            gate = sum(max(h["A"]+h["B"], h["ASK"]) for h in hist.values())
            action = sum(max(h.values()) for h in hist.values())
            self.assertEqual(v.fresh_gate(k), (F(gate, denominator), F(action, denominator)))

    def test_three_positions_only(self):
        for row in v.menu("open"):
            x = row.view
            positions = tuple(b if j in (3, 8, 9) else not b for j, b in enumerate(x.matches, 1))
            self.assertEqual(v.hand(x), v.hand(x._replace(matches=positions)))
            self.assertEqual(x.prob_a, None)
            self.assertEqual(x.tally, None)


if __name__ == "__main__":
    unittest.main()
