"""Synthetic checks, with a separate binary enumeration for small examples."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from itertools import product
import json
import random
import sys
import unittest
from unittest.mock import Mock, patch

from . import study
from .study import Row


def oracle(rows):
    """Enumerate every action. Count correct client worlds directly."""
    eligible = [(s, r) for s, r in rows if r.one is not None]
    out = defaultdict(set)
    for actions in product((0, 1), repeat=len(eligible)):
        f = b = mass = 0
        for (sign, r), action in zip(eligible, actions):
            if r.valid and r.kind == "keep" and action != 0:
                break
            f += int(r.valid and r.kind != "keep" and action == 0)
            b += int(r.joint is not None and r.joint != action)
            for i in range(10):
                desired = int(i >= r.working)
                mass += sign * ((r.one == desired) - (action == desired))
        else:
            out[f, b].add(mass)
    return dict(out)


def exact_frontier(pairs):
    items = set(pairs)
    return [list(p) for p in sorted(items) if not any(
        z != p and z[0] <= p[0] and z[1] <= p[1] for z in items)]


def schedule():
    """Mirror the public factors without importing any plan or grade files."""
    ranks = (1, 4, 5, 6, 9)
    arms = [(v, n, None) for v in ("count", "posterior", "raw") for n in ranks]
    arms.extend([("confirmed", 5, 1), ("masked", None, None), ("confirmed", 5, 0)])
    rows = []
    for i, start, producer, mode, (v, n, conf) in product(
            range(1, 11), (1, 0), (0, 1), ("one", "edit", "pair"), arms):
        # An ideal menu (ties retain the installation) and an always-KEEP editor.
        q = 5 if n is None else n
        switch = (q if start == producer else 10 - q) < 5
        choice = conf if conf is not None else start ^ int(switch)
        rows.append(dict(uid=f"U{i:02d}", start=start, producer=producer, mode=mode, view=v,
                         n=n, confirmation=conf, trial_id=f"x{len(rows)}", valid=True,
                         kind="keep" if mode == "edit" else "selector",
                         joint=start if mode == "edit" else choice))
    return rows


class AttributionTests(unittest.TestCase):
    def test_mixed_deliveries(self):
        rows = [
            Row(4, 1, "keep", True, 0),       # +2 for One versus the declared KEEP
            Row(9, 0, "same", True, 0),       # +8 from the form, -8 on delivery
            Row(4, 1, "change", True, 0),     # +2 on delivery
            Row(1, 0, "change", True, 1),     # -8 from the form
            Row(6, 0, "change", True, None),  # +2 from the form, +4 on delivery
            Row(9, 1, "rejected", False, None),
            Row(4, 0, "invalid", False, None),
            Row(6, None, "change", True, 1),
            Row(9, None, "invalid", False, None),
        ]
        obs = study.observed(rows)
        self.assertEqual(obs["form"], dict(
            both_valid=5, one_minus_form=4, form_minus_edit=-2, keep_against_one=1,
            files=4, files_against_one=3, graded_files=3, graded_files_against_one=2,
            files_grading_as_installed=2))
        self.assertEqual(obs["strict"], dict(one=33, edit=30, gap=3, invalid_one=-4,
                                               invalid_edit_given_valid_one=5))
        self.assertEqual(obs["guarded"], dict(one=48, edit=52, gap=-4, invalid_one=2,
                                                invalid_edit_given_valid_one=-8))
        self.assertEqual(sum(c["rows"] for c in obs["cells"]), 9)
        self.assertEqual(sum(c["working"] for c in obs["cells"]), sum(r.working for r in rows))
        recovered = [Row(w, c["one"], c["kind"], c["edit_valid"], c["joint"])
                     for c in obs["cells"] for w, n in zip((1, 4, 5, 6, 9), c["by_working"])
                     for _ in range(n)]
        self.assertCountEqual(recovered, rows)
        # The guarded start on a rejection cannot anchor its completed action.
        rejection = study.analyze(rows[5:6], rows[5:6])["contrasts"]["raw"]
        for rule in rejection["rules"].values():
            self.assertEqual(rule["action"], [-8, 0])
            self.assertEqual(rule["residual"], {"guarded": [-8, 0], "strict": [1, 9]})

    def test_cancellation_is_not_agreement(self):
        rows = [Row(9, 0, "change", True, 1), Row(9, 1, "keep", True, 0)]
        out = study.analyze(rows, rows)
        self.assertEqual(out["contrasts"]["raw"]["frontier"]["zero"], [[0, 0]])
        form = out["observed"]["raw"]["form"]
        self.assertEqual(form["graded_files_against_one"], 1)
        self.assertEqual(form["keep_against_one"], 1)
        self.assertIsNone(out["contrasts"]["raw"]["all_actions_equal_one"])

    def test_no_valid_choice_has_no_action_evidence(self):
        rows = [Row(9, None, "change", True, 1)]
        post = [Row(9, None, "invalid", False, None)]
        out = study.analyze(rows, post)
        self.assertEqual(out["observed"]["raw"]["valid_one_rows"], 0)
        interaction = out["contrasts"]["raw_minus_posterior"]
        self.assertEqual(interaction["gap"], {"guarded": 8, "strict": -1})
        self.assertEqual(interaction["invalid_one"], interaction["gap"])
        self.assertEqual(interaction["valid_one_gap"], {"guarded": 0, "strict": 0})

    def test_tie_and_incompatible_anchors(self):
        row = Row(5, 1, "same", True, 0)
        c = study.analyze([row], [row])["contrasts"]["raw"]
        self.assertEqual(c["frontier"]["zero"], [[0, 1], [1, 0]])
        self.assertEqual(c["frontier"]["negative"], [])
        self.assertEqual(c["frontier"]["positive"], [])

    def test_no_interpolation_across_holes(self):
        rows = [Row(4, 1, "keep", True, 0), Row(9, 1, "invalid", False, None)]
        result = study.analyze(rows, rows)
        for rule in result["contrasts"]["raw"]["rules"].values():
            self.assertEqual(rule["action"], [-6, 2])
            self.assertFalse(rule["zero"])
            self.assertEqual(rule["distinct"], 2)
        self.assertEqual(result["contrasts"]["raw_minus_posterior"]["frontier"]["zero"], [[0, 0]])
        self.assertEqual(result["joint_frontier"]["zero_zero"], [])

    def test_pooled_budget(self):
        raw = [Row(6, 0, "change", True, 0), Row(4, 0, "keep", True, 0)]
        post = [Row(6, 0, "keep", True, 0), Row(4, 0, "change", True, 0)]
        out = study.analyze(raw, post)
        self.assertEqual(out["contrasts"]["raw_minus_posterior"]["all_actions_equal_one"], [2, 0])
        self.assertEqual(out["joint_frontier"], dict(
            zero_zero=[[2, 0]], positive_negative=[[0, 2]], negative_positive=[]))
        self.assertEqual(out["contrasts"]["raw_minus_posterior"]["frontier"]["positive"],
                         [[0, 2], [1, 1]])
        self.assertEqual(out["contrasts"]["raw_minus_posterior"]["frontier"]["zero"], [[2, 0]])

    def test_exact_completions(self):
        rng = random.Random(61915)
        statuses = [("keep", True, 0), ("same", True, 0), ("change", True, 0),
                    ("change", True, 1), ("change", True, None), ("invalid", False, None)]
        for _ in range(250):
            weights = rng.choices((1, 4, 5, 6, 9), k=4)
            raw, post = ([Row(w, rng.choice((0, 1, None)), *rng.choice(statuses))
                          for w in weights] for _ in range(2))
            signed = [(1, r) for r in raw] + [(-1, r) for r in post]
            want = oracle(signed)
            offset, states = study.support(signed)
            exact = {key: {offset + 2 * j for j in range(bits.bit_length()) if bits >> j & 1}
                     for key, bits in states.items()}
            self.assertEqual(exact, want)
            result = study.analyze(raw, post)
            c = result["contrasts"]["raw_minus_posterior"]
            for name, valid in (("form", lambda f, b: f == 0), ("behavior", lambda f, b: b == 0),
                                ("keep_only", lambda f, b: True)):
                values = set().union(*(v for k, v in want.items() if valid(*k)))
                rule = c["rules"][name]
                self.assertEqual(rule["action"], [min(values), max(values)])
                self.assertEqual(rule["distinct"], len(values))
                self.assertEqual(rule["zero"], 0 in values)
            # The stronger equality can fail even when zero is attainable.
            agreement = c["all_actions_equal_one"]
            if agreement is not None:
                self.assertIn(0, want[tuple(agreement)])
            else:
                self.assertTrue(any(r.kind == "keep" and r.one == 1 for _, r in signed))
            tests = {"negative": lambda x: x < 0, "positive": lambda x: x > 0, "zero": lambda x: x == 0}
            for p in ("strict", "guarded"):
                gap = sum(sign * (r.value(r.one) - r.value(0 if p == "guarded" and not r.valid
                                                           else r.joint))
                          for sign, r in signed if r.one is not None)
                self.assertEqual(c["valid_one_gap"][p], gap)
                self.assertEqual(c["gap"][p], c["invalid_one"][p] + c["invalid_edit_given_valid_one"][p]
                                 + c["one_minus_form"] + c["form_minus_edit"])
                tests["zero_" + p + "_residual"] = lambda x, g=gap: x == g
            for key, predicate in tests.items():
                self.assertEqual(c["frontier"][key], exact_frontier(
                    k for k, values in want.items() if any(map(predicate, values))))
            a, z = (oracle([(1, r) for r in arm]) for arm in (raw, post))
            for joint, obtained in result["joint_frontier"].items():
                first, second = joint.split("_")
                target = exact_frontier(
                    (f + g, b + d) for (f, b), x in a.items() for (g, d), y in z.items()
                    if any(map(tests[first], x)) and any(map(tests[second], y)))
                self.assertEqual(obtained, target)

    def test_complete_profiles_and_orientation(self):
        rows = schedule()
        self.assertEqual(len(rows), 2160)
        out = study.report({"t": rows, "g": rows[::-1]})
        self.assertEqual(out["t"], out["g"])
        for label in ("raw", "posterior"):
            data = out["t"]["observed"][label]
            self.assertEqual(data["rows"], 200)
            self.assertEqual(data["denominator"], 2000)
            self.assertEqual(data["strict"]["one"], 1400)
            self.assertEqual(data["strict"]["edit"], 1000)
            self.assertEqual(data["form"]["keep_against_one"], 80)
            rules = out["t"]["contrasts"][label]["rules"]
            self.assertEqual(rules["keep_only"]["action"], [400, 400])
        self.assertEqual(out["g"]["contrasts"]["raw_minus_posterior"]["frontier"]["zero"],
                         [[0, 0]])

    def test_physical_label_permutation(self):
        rows = schedule()
        for r in rows:
            if r["uid"] != "U01" or r["view"] not in ("raw", "posterior"):
                continue
            if r["mode"] == "one" and r["n"] == 1:
                r.update(valid=False, joint=None)
            if r["mode"] == "edit":
                if r["n"] == 4:
                    r.update(kind="change", joint=1 - r["start"])
                elif r["n"] == 9:
                    r.update(kind="change", joint=None)
                elif r["n"] == 5:
                    r.update(kind="rejected", valid=False, joint=None)
        flipped = [{**r, **{k: 1 - r[k] for k in ("start", "producer", "confirmation", "joint")
                            if r[k] is not None}} for r in rows]
        normal = study.analyze(**study.matched(rows))
        self.assertEqual(normal, study.analyze(**study.matched(flipped)))
        self.assertEqual(normal["observed"]["posterior"]["valid_one_rows"], 196)

    def test_cli_with_stub_replay_only(self):
        synthetic = schedule()
        fake = Mock()
        fake.score_all.return_value = {"profiles": {"t": synthetic, "g": synthetic}}
        name = study.__package__.rsplit(".", 1)[0] + ".transfer.score"
        output = StringIO()
        with (patch.dict(sys.modules, {name: fake}), patch.object(sys, "argv", ["study", "--sealed"]),
              redirect_stdout(output)):
            fake.verify_times.return_value = range(19)
            with self.assertRaises(ValueError):
                study.main()
            fake.score_all.assert_not_called()
            fake.verify_times.return_value = range(20)
            study.main()
            fake.score_all.assert_called_once_with()
        self.assertEqual(json.loads(output.getvalue()), study.report(fake.score_all.return_value["profiles"]))

    def test_refuse_incomplete_or_ambiguous_grades(self):
        rows = schedule()
        with self.assertRaises(ValueError):
            study.report({"t": rows})
        with self.assertRaises(ValueError):
            study.analyze([Row(4, 0, "keep", True, 0)], [Row(6, 0, "keep", True, 0)])
        for bad in (rows[:-1], [*rows, rows[0]], [rows[1], *rows[1:]]):
            with self.assertRaises(ValueError):
                study.matched(bad)
        for patch in (dict(n=True), dict(start=True), dict(producer=3), dict(valid=False),
                      dict(joint=None), dict(uid="U11"), dict(trial_id=rows[1]["trial_id"])):
            with self.subTest(patch=patch), self.assertRaises(ValueError):
                study.matched([rows[0] | patch, *rows[1:]])
        for args in ((0, 1, "keep", True, 0), (1, 0, "same", True, 1),
                     (1, 0, "change", True, False), (4, 1, "other", True, None),
                     (9, 0, "invalid", False, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Row(*args)


if __name__ == "__main__":
    unittest.main()
