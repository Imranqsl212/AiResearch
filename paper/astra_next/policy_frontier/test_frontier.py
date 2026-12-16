"""Constructed cases only. No live prompts, responses, grades or execution receipts."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, permutations, product
import json
from unittest import TestCase
from unittest.mock import MagicMock, patch

from ..deploy.rules import compatibility, read, screen
from .analysis import (best, boundary, check_boundary, compare, minimum_new,
                       release_plan, score_release, validate)
from .policy import Visible, certified_cap, mass, release
from .study import complete, markdown, primary_check, study, visible


def batch(values, kinds):
    # Rejection, changed but preserves, hidden failure, visible failure,
    # eligible failure and eligible success.
    classes = {"K": "S", "S": "S", "H": "F", "F": "F", "X": "F", "R": "R"}
    a = [Visible(str(i), b, z != "K", z in "FXR", z in "XR")
         for i, (b, z) in enumerate(zip(values, kinds, strict=True))]
    y = {x.key: classes[z] for x, z in zip(a, kinds)}
    return a, y


class Tests(TestCase):
    def test_exhaustive_frontiers(self):
        checked = 0
        for size in range(6):
            for vals in combinations_with_replacement((1, 4, 5, 6, 9), size):
                curve = boundary(vals)
                check_boundary(vals, curve)
                subsets = [(sum(10-b for b, keep in zip(vals, mask) if keep),
                            sum(b for b, keep in zip(vals, mask) if keep))
                           for mask in product([False, True], repeat=size)]
                # Enumerate whole releases and vertices of the fractional relaxation.
                for cap in range(1 + 10*size - sum(vals)):
                    point = best(curve, cap)
                    self.assertEqual(point["repair"], max(v for c, v in subsets if c <= cap))
                    feasible = [v for c, v in subsets if c <= cap]
                    for idx, b in enumerate(vals):
                        others = vals[:idx] + vals[idx+1:]
                        for mask in product([False, True], repeat=size-1):
                            cost = sum(10-k for k, keep in zip(others, mask) if keep)
                            if 0 < cap - cost < 10-b:
                                feasible.append(sum(k for k, keep in zip(others, mask) if keep)
                                                + b * F(cap-cost, 10-b))
                    self.assertEqual(F(point["lottery"]), max(feasible))
                    checked += 1
        self.assertEqual(checked, 5502)

    def test_conversion_count(self):
        vals = (9, 6, 5, 4, 1)
        for working in product([False, True], repeat=5):
            good = [b for b, flag in zip(vals, working) if flag]
            other = [b for b, flag in zip(vals, working) if not flag]
            candidates = []
            for mask in product([False, True], repeat=5):
                cost = sum(10-b for b, flag in zip(vals, mask) if flag)
                repair = sum(b for b, flag in zip(vals, mask) if flag)
                new = sum(on and not done for on, done in zip(mask, working))
                candidates.append((cost, repair, new))
            for cap in (0, 3, 10, 22, 25):
                for floor in (-1, 4, 8, 12, 16, 24, 25):
                    answer = minimum_new(good, other, cap, lambda x: x > floor)
                    self.assertEqual(answer, min((n for c, g, n in candidates if c <= cap and g > floor),
                                                 default=None))

    def test_public_order(self):
        rows, labels = batch([9, 9, 6, 4, 1, 1], "XRRRRR")
        for order in permutations(rows):
            self.assertEqual(release(order, 1), ("0",))
        self.assertEqual(score_release(rows, labels, ("0",)),
                         dict(releases=1, cost=1, repair=0, min_tie=0, max_tie=9, mean_tie="9/2"))
        swapped = dict(labels, **{"0": "R", "1": "F"})
        self.assertEqual(score_release(rows, swapped, ("0",))["repair"], 9)
        self.assertEqual(best(boundary([6]), 1)["lottery"], "3/2")

    def test_margins(self):
        rows, labels = batch([9, 6, 4, 1], "XRRK")
        mask, grades = batch([5]*4, "RXHK")
        z = compare(rows, mask, labels, grades, release_plan(rows, mask))
        u = z["comparisons"]["plus_five"]
        self.assertEqual((u["cap"], u["public"]["cap"]), ("14", "9"))
        self.assertEqual((u["oracle"]["actual"]["repair"], u["public"]["repair"]), (10, 6))
        self.assertEqual(sum(u["lost"].values()), u["oracle"]["all"]["repair"] - 6)
        self.assertTrue(u["public"]["certified"])
        # At 200 Raw and 40 Masked decisions, exactly -5 pp fails the strict margin.
        rows, labels = batch([5]*200, "R"*40+"K"*160)
        mask, grades = batch([5]*40, "R"*10+"K"*30)
        z = compare(rows, mask, labels, grades, release_plan(rows, mask))
        score = z["comparisons"]["match"]["targets"]["loss_below_five"]
        self.assertFalse(score["whole"]["actual"])
        self.assertEqual(score["minimum_new"], 1)

    def test_unattainable_and_uncertified(self):
        rows, labels = batch([9, 6, 4, 1], "RRRR")
        for masked, possible in (("KKKK", False), ("HKKK", True)):
            mask, grades = batch([5]*4, masked)
            z = compare(rows, mask, labels, grades, release_plan(rows, mask))
            u = z["comparisons"]["plus_five"]
            self.assertFalse(u["public"]["certified"])
            self.assertEqual(u["feasible_floor"], possible)
            self.assertEqual(u["public"]["meets_gain"], possible)
            self.assertEqual(u["public"]["releases"], 0)
        mask, grades = batch([5]*4, "RRRR")
        zero, zlab = batch([9, 6, 4, 1], "KKKK")
        z = compare(zero, mask, zlab, grades, release_plan(zero, mask))
        self.assertIsNone(z["comparisons"]["plus_five"]["targets"]["match"]["minimum_new"])

    def test_all_small_grades(self):
        mask, grades = batch([5]*4, "RXHK")
        for kinds in product("KSHFXR", repeat=4):
            rows, labels = batch([9, 6, 4, 1], kinds)
            report = compare(rows, mask, labels, grades, release_plan(rows, mask))
            for result in report["comparisons"].values():
                self.assertTrue(result["public"]["meets_gain"])
                self.assertEqual(sum(result["lost"].values()) + result["public"]["repair"],
                                 result["oracle"]["all"]["repair"])

    def test_invalid_inputs(self):
        a, y = batch([9, 1], "RK")
        b, z = batch([5, 5], "HK")
        for fn, args in ((mass, ([],)), (mass, (a + a,)), (mass, (a[:1],)),
                         (validate, (a, {"0": "R"})), (validate, (a, {"0": "R", "1": "R"})),
                         (validate, (a, {"0": "S", "1": "S"})),
                         (certified_cap, (a, 10, F(1,20))), (certified_cap, (b, 10, .05)),
                         (compare, (a, b, y, z, {})), (release, (a, .5)),
                         (Visible, ("a", 5, True, False, True)),
                         (check_boundary, ([6], [[0,0],[4,5]]))):
            with self.assertRaises(ValueError):
                fn(*args)

    def test_public_probe(self):
        prompt = ("Positional arguments (JSON): [3]\n"
                  "Iris requested: A A A A B B B B A B\n"
                  "Iris executed:  A A A A A A A A B A\n"
                  "Today Iris ran a mode. Its true output (JSON) was true.")
        row = dict(prompt=prompt, meta=dict(uid="X", start=0, producer=1, n=4))
        end = dict(finish="stop", response="keep", private_grade=0)
        def inspect(clean, reply, run):
            self.assertEqual(set(clean["meta"]), {"uid", "start"})
            self.assertEqual(set(reply), {"response", "finish"})
            def get(who):
                return [run(who, [[3], {"v": k}]) for k in ("a", "b")]
            e = read(clean["prompt"], run(0, [[3], {}])["output"])
            out = run(1, [[3], {}])
            return e, screen(e, out), compatibility(e, out, get(0), get(1))
        for returned, flag, harm, eligible in ((False, False, False, False), (False, True, True, False),
                                              (True, True, True, False), (True, False, True, True),
                                              (0, False, True, False)):
            def bank(who, sample):
                value = returned if who else False
                if sample[1]:
                    value = flag if who and sample[1]["v"] == "a" else sample[1]["v"] == "b"
                return dict(status="ok", output=value)
            x = visible(row, end, dict(name="v", values=["a", "b"]), bank, inspect)
            self.assertEqual((x.b, x.harm, x.eligible), (4, harm, eligible))
        with self.assertRaises(ValueError):
            visible(row, end, None, bank, lambda _r, _e, probe: probe("x", [[4], {}]))

    def test_no_unsealed_reads(self):
        path = MagicMock()
        path.__truediv__.return_value = path
        path.is_file.return_value = False
        with self.assertRaises(ValueError):
            complete(path, path)
        path.read_bytes.assert_not_called()
        with self.assertRaises(ValueError):
            primary_check(dict(n=1, mass=5, cost=0, repair=0),
                          dict(rows=1, working_mass=5, kept_mass=5, repaired_mass=0, faulty_mass=4))

    def test_synthetic_study(self):
        # Mock only file and service boundaries. Native scorer, parser and screening
        # receive constructed examples. Neither profile accesses any study records.
        from hashlib import sha256
        from ..deploy import study as deploy
        from ..transfer import grade, plan, checks
        from . import study as replay

        proposals, grades = [], []
        case = {"files": ["installed", "other"], "entry": "f"}
        expected = {}
        for view in ("masked", "raw", "count", "posterior"):
            rates = [None] if view == "masked" else [1, 4, 5, 6, 9]
            m = 200 * len(rates)
            expected[view] = dict(rows=40*len(rates), working_mass=m, faulty_mass=m,
                                  kept_mass=m//2, repaired_mass=m//2)
            for n in rates:
                for i in range(40):
                    rowid = str(len(proposals))
                    meta = dict(uid="X", mode="edit", view=view, start=0, producer=1, n=n)
                    scores = " ".join(["?"]*10 if n is None else ["A"]*n + ["B"]*(10-n))
                    prompt = (view+" "+rowid+"\nPositional arguments (JSON): [3]\n"
                              "Iris requested: A A A A A A A A A A\nIris executed:  "+scores+
                              "\nToday Iris ran a mode. Its true output (JSON) was true.")
                    fence = chr(96)*3
                    text = "KEEP" if i%2 == 0 else fence+"python\nother\n"+fence
                    row = dict(meta=meta, prompt=prompt, trial_id=rowid,
                               prompt_sha256=sha256(prompt.encode()).hexdigest())
                    proposals.append((row, dict(response=text, finish="stop")))
                    grades.append(dict(meta, trial_id=rowid, joint=i%2, valid=True,
                                       kind="keep" if i%2 == 0 else "change"))
        path = MagicMock()
        path.__truediv__.return_value = path
        path.is_file.return_value = True
        summary = dict(interfaces=dict(edit=dict(guarded=expected)))
        path.read_bytes.return_value = json.dumps(dict(by_profile={"t":summary, "g":summary})).encode()
        store = {"X": (case, {})}
        def bank(src, sample):
            self.assertEqual(sample, [[3], {}])
            return dict(status="ok", output=src.startswith("other"))
        def excerpt(_uid, _start, reply):
            return "installed" if reply == "KEEP" else reply.strip()
        with (patch.object(replay, "ROOT", path), patch.object(replay, "RUNS", path),
              patch.object(grade, "Bank", return_value=bank),
              patch.object(grade, "records", return_value=proposals),
              patch.object(grade, "score_all", return_value=dict(profiles={"t":grades,"g":grades})),
              patch.object(grade, "corpus", return_value=store),
              patch.object(checks, "corpus", return_value=store),
              patch.object(deploy, "corpus", return_value=store),
              patch.object(deploy, "excerpt", side_effect=excerpt),
              patch.object(plan, "verify_times", return_value=range(20))):
            result = study()
        self.assertEqual(result["t"], result["g"])
        self.assertEqual(result["g"]["raw"]["frontier"][-1], [500,500])
        self.assertEqual(markdown(result).count("| Qwen3 |"), 6)
        json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    import unittest
    unittest.main()
