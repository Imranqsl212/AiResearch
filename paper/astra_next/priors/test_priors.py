"""Synthetic inputs only. The second oracle enumerates events and integrates likelihoods."""

from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import factorial
import re
import unittest

from .. import record
from ..transfer import plan as base
from . import SOURCES, plan, predict, score
from .design import FIELDS, PER_PROJECT


def independent(m):
    """Weight both next bits jointly with the observed history, then filter by producer."""
    ones, zeros = m["matches"], 10 - m["matches"]
    if m["rule"] == "D":
        future = [F(zeros, 10), F(ones, 10)]
    else:
        # Integral of x**a (1-x)**b. The shared prior normalization cancels.
        def integral(a, b):
            return F(factorial(a) * factorial(b), factorial(a + b + 1))

        x, y = ones + m["k"] - 1, zeros + m["k"] - 1
        future = [m["h"] * integral(x + bit, y + 1 - bit)
                  + (4 - m["h"]) * integral(x, y) / 2 for bit in (0, 1)]
    evidence = [F(0), F(0)]
    losses = [F(0), F(0)]
    for target, match in product(range(2), repeat=2):
        if (target if match else 1 - target) != m["producer"]:
            continue
        mass = future[match] * (m["prior0"] if target == 0 else 100 - m["prior0"])
        evidence[target] += mass
        wrong = 1 - target
        losses[wrong] += mass * (m["regression"] if target == m["start"] else m["miss"])
    event = sum(evidence)
    q = future[1] / sum(future)
    if not event:
        return q, F(0), None, (), ()
    return (q, event / (100 * sum(future)), evidence[0] / event,
            tuple(cost / event for cost in losses),
            tuple(i for i, cost in enumerate(losses) if cost == min(losses)))


class TestPriors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = plan("t")

    def test_balanced_candidate(self):
        self.assertEqual(plan("t"), self.rows)
        self.assertEqual(len(self.rows), 480)
        self.assertEqual(len({r["prompt"] for r in self.rows}), 480)
        self.assertEqual(len(record.build("synthetic", "fixture", self.rows)), 480)
        self.assertTrue(all((record.ROOT / path).is_file() for path in SOURCES))
        self.assertEqual(set(r["prompt"] for r in self.rows), set(r["prompt"] for r in plan("g")))
        with self.assertRaises(ValueError):
            plan("unknown")
        meta = [r["meta"] for r in self.rows]
        self.assertEqual({m["matches"] for m in meta}, {1, 4, 5, 6, 9})
        self.assertEqual(Counter((m["family"], m["start"], m["producer"], m["labels"], m["arm"])
                                 for m in meta),
                         Counter({k: 5 for k in product(FIELDS, range(2), range(2), ("AB", "BA"), range(2))}))
        for i in range(0, 480, PER_PROJECT):
            task = meta[i:i + PER_PROJECT]
            self.assertEqual(len({m["uid"] for m in task}), 1)
            self.assertEqual(Counter((m["start"], m["producer"]) for m in task),
                             Counter({k: 12 for k in product(range(2), repeat=2)}))
            for j in range(0, PER_PROJECT, 12):
                block = task[j:j + 12]
                for field in ("arm", "swap", "start", "producer"):
                    self.assertEqual(Counter((m["family"], m[field]) for m in block),
                                     Counter(product(FIELDS, range(2))))

    def test_exact_pairs_and_labels(self):
        groups = defaultdict(dict)
        for row in self.rows:
            m, prompt = row["meta"], row["prompt"]
            wire = record.wire(row, "fixture")
            self.assertNotIn("meta", wire)
            self.assertEqual(wire["format"], record.spec(values="AB"))
            self.assertEqual(wire["messages"], [dict(role="user", content=prompt)])
            case = base.corpus()[m["uid"]][0]
            self.assertEqual(prompt.count(case["files"][m["start"]].rstrip()), 1)
            self.assertNotIn(case["files"][1 - m["start"]].rstrip(), prompt)
            output = record.dump(case["examples"][0]["outputs"][m["producer"]])
            self.assertIn("Today's exact output (JSON) = " + output + "\n", prompt)
            for i in (0, 1):
                self.assertIn("Mode " + m["labels"][i] + ". " + case["contracts"][i], prompt)
            self.assertIn("Installed mode " + m["labels"][m["start"]] + ".", prompt)
            self.assertIn(f"mode {m['labels'][0]} is 0.{m['prior0']:02d}.", prompt)
            self.assertIn(f"k = {m['k']}, h = {m['h']}. Apply only rule {m['rule']}.", prompt)
            self.assertIn(f"Replacing a correct installation costs {m['regression']}.", prompt)
            self.assertIn(f"Keeping an incorrect installation costs {m['miss']}.", prompt)
            bits = re.search(r"Past runs ([01]{10}) ", prompt)[1]
            self.assertEqual(bits.count("1"), m["matches"])
            groups[m["uid"], m["family"], m["start"], m["producer"]][m["arm"], m["swap"]] = row
        self.assertEqual(len(groups), 120)
        for (_, family, _, _), group in groups.items():
            for i in (0, 1):
                left, right = group[0, i], group[1, i]
                a, b = left["meta"], right["meta"]
                self.assertEqual({k for k in a if a[k] != b[k]}, {"arm", FIELDS[family]})
                self.assertEqual(sum(x != y for x, y in zip(left["prompt"].encode(),
                                                          right["prompt"].encode(), strict=True)), 1)
                self.assertNotEqual(predict(a).optimal, predict(b).optimal)
                normal, mirror = group[i, 0]["meta"], group[i, 1]["meta"]
                self.assertEqual({k for k in normal if normal[k] != mirror[k]}, {"swap", "labels"})
                self.assertEqual(normal["labels"], mirror["labels"][::-1])

    def test_declared_reversals(self):
        probabilities = dict(prior=(F(3, 11), F(3, 5)), source=(F(9, 13), F(7, 19)),
                             concentration=(F(5, 8), F(7, 16)), persistence=(F(15, 22), F(3, 8)))
        for row in self.rows:
            m = row["meta"]
            f, arm = m["family"], m["arm"]
            result = predict(m)
            if f in probabilities:
                chance = probabilities[f][arm]
                if m["matches"] == 1:
                    chance = 1 - chance
                self.assertEqual(result.posterior0 if m["producer"] == 0 else 1 - result.posterior0,
                                 chance)
            else:
                self.assertEqual(m[f], (2, 8)[arm])
                self.assertEqual(result.optimal[0] == m["start"], arm == int(f == "regression"))

    def test_joint_prediction_and_support(self):
        for row in self.rows:
            m = row["meta"]
            self.assertEqual(predict(m), independent(m))
            self.assertEqual(len(predict(m).optimal), 1)
        empty = 0
        for prior, matches, s, z in product((0, 20, 50, 80, 100), range(11), range(2), range(2)):
            m = dict(rule="D", matches=matches, prior0=prior, regression=1, miss=1, start=s, producer=z)
            p = predict(m)
            self.assertEqual(p, independent(m))
            if not p.mass:
                self.assertIsNone(p.posterior0)
                self.assertEqual(p.optimal, ())
                empty += 1
            if prior == 20 and matches == 6 and z == 0:
                self.assertEqual(p.posterior0, F(3, 11))
            if prior == 50 and matches == 5:
                self.assertEqual(p.optimal, (0, 1))
        self.assertEqual(empty, 8)
        for changes in (dict(prior0=101), dict(matches=11), dict(regression=-1),
                        dict(rule="S", k=0, h=4), dict(rule="S", k=1, h=5)):
            with self.assertRaises(ValueError):
                predict(dict(m, **changes))

    def synthetic(self, policy):
        for row in self.rows:
            m = row["meta"]
            yield row, dict(response=record.dump(dict(answer=policy(m))), finish="stop",
                            input_tokens=10, output_tokens=5, seconds=0.1)

    def test_synthetic_directions(self):
        for invert, direction in ((0, 1), (1, -1)):
            result = score("t", self.synthetic(lambda m: m["labels"][independent(m)[-1][0] ^ invert]))
            for family in result["families"].values():
                self.assertEqual(family["pairs"]["signed"], direction)
                self.assertEqual(family["pairs"]["signed_bounds"], [direction, direction])
                self.assertEqual(family["physical"], dict(n=20, all_four_optimal=20 * (1 - invert)))
                self.assertEqual(family["renaming"]["same_mode"], 40)
            self.assertEqual(result["usage"]["input_tokens"], 4800)
            self.assertEqual(result["pooled"]["choices"]["optimal"], 480 * (1 - invert))
            if not invert:
                self.assertEqual(result["pooled"]["choices"]["mean_regret_bounds"], [0, 0])
            record.dump(result)

    def test_fixed_and_missing(self):
        fixed = score("t", self.synthetic(lambda m: "A"))["pooled"]
        self.assertEqual(fixed["renaming"]["same_letter"], 240)
        self.assertEqual(fixed["choices"]["optimal"], 240)
        self.assertEqual(fixed["pairs"]["signed"], 0)
        keep = list(self.synthetic(lambda m: m["labels"][m["start"]]))
        self.assertEqual(score("t", keep)["pooled"]["pairs"]["same_keep"], 240)
        invalid = list(self.synthetic(lambda m: "other"))
        invalid[0][1]["finish"] = "length"
        invalid[1][1]["response"] = '{"answer":"A","answer":"B"}'
        result = score("t", invalid)
        self.assertEqual(result["truncated"], 1)
        self.assertEqual(result["pooled"]["pairs"]["signed_bounds"], [-1, 1])
        self.assertEqual(result["pooled"]["choices"]["invalid"], 480)
        self.assertEqual(result["pooled"]["choices"]["optimal"], 0)
        for bad in (keep[1:], keep + keep[:1], keep[::-1], keep[:1] + keep[:-1]):
            with self.assertRaises(ValueError):
                score("t", bad)

    def test_one_unfinished_and_receipt_drift(self):
        pairs = list(self.synthetic(lambda m: m["labels"][independent(m)[-1][0]]))
        pairs[0][1]["finish"] = "length"
        pooled = score("t", pairs)["pooled"]
        self.assertEqual(pooled["pairs"]["signed_bounds"], [239 / 240, 1])
        self.assertEqual(pooled["physical"]["all_four_optimal"], 119)
        lo, hi = pooled["choices"]["mean_regret_bounds"]
        self.assertEqual(lo, 0)
        self.assertGreater(hi, 0)
        for change in (dict(trial_id="orphan"), dict(requested="wrong", manifest="wrong"),
                       dict(input_tokens=2048)):
            with self.assertRaises(ValueError):
                score("t", [(pairs[0][0], dict(pairs[0][1], **change)), *pairs[1:]])
        with self.assertRaises(ValueError):
            score("t", [(dict(r, trial_id="duplicate"), dict(e, trial_id="duplicate"))
                        for r, e in pairs])


if __name__ == "__main__":
    unittest.main()
