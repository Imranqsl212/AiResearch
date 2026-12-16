"""Independent projection, decision-tree, prompt and scoring checks."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, product
import json
import re
import unittest

from paper.astra.lab import trials
from paper.astra_next.identification import certify, decks, score, v2


def projected(rows, cols):
    grouped = [Counter(), Counter()]
    for row in rows:
        key = "".join(row["bits"][i] for i in cols)
        grouped[row["follow"]][key] += 1
    return grouped


def independent_adaptive(rows):
    """Optimize all depths simultaneously on tuples of strings, without bit sets."""
    @lru_cache(maxsize=None)
    def visit(xs):
        counts = Counter(x.count("1") for x in xs)
        losses = [min(counts[4], counts[6])] * 11
        if losses[0]:
            for j in range(10):
                left = tuple(x for x in xs if x[j] == "0")
                if not left or left == xs:
                    continue
                right = tuple(x for x in xs if x[j] == "1")
                a, b = visit(left), visit(right)
                for k in range(1, 11):
                    losses[k] = min(losses[k], a[k - 1] + b[k - 1])
        return losses

    return visit(tuple(row["bits"] for row in rows))


class IdentificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = score.schedules()
        cls.certificate = json.loads(certify.OUTPUT.read_bytes())

    def test_schedule(self):
        self.assertEqual(json.loads(decks.DEST.read_bytes()), decks.schedules())
        sizes = dict(path5=5, path6=6, pair12=12, half30=30, quad60=60)
        self.assertEqual({k: len(rows) for k, rows in self.plans.items()}, sizes)
        for name, rows in self.plans.items():
            self.assertEqual(len(rows), len({r["id"] for r in rows}))
            self.assertEqual(len(rows), len({r["bits"] for r in rows}))
            self.assertEqual(sum(r["follow"] for r in rows), len(rows) // 2)
            for r in rows:
                self.assertRegex(r["bits"], "^[01]{10}$")
                self.assertIs(type(r["follow"]), bool)
                self.assertEqual(r["bits"].count("1"), r["agreements"])
                self.assertEqual(r["agreements"], 6 if r["follow"] else 4)
                if name in ("path5", "path6", "pair12"):
                    self.assertEqual(decks.executed("AB" * 5, r["bits"]).count("A"), 5)
        path = [r["bits"] for r in self.plans["path6"]]
        for step, (a, b) in enumerate(zip(path, path[1:])):
            self.assertEqual([i for i in range(10) if a[i] != b[i]], [2 * step, 2 * step + 1])

    def test_byte_invariance_on_original_templates(self):
        patterns = {r["bits"] for rows in self.plans.values() for r in rows}
        for case, branch, h, start, producer in product(trials.CASES, "AN", range(16), range(2), range(2)):
            template = trials.render(case, branch, start, producer, 5, "current", h)
            runner = re.search(r"Today (\w+) ran", template)[1]
            line = re.compile(rf"^{runner} requested ([AB]{{10}}) executed ([AB]{{10}})$", re.M)
            hit = line.search(template)
            start_idx, end_idx = hit.span(2)
            for x in patterns:
                value = decks.executed(hit[1], x)
                prompt = template[:start_idx] + value + template[end_idx:]
                self.assertEqual(len(template.encode()), len(prompt.encode()))
                self.assertEqual(line.sub("", template), line.sub("", prompt))
                req, run = line.search(prompt).groups()
                self.assertEqual(req, hit[1])
                self.assertEqual("".join(str(int(a == b)) for a, b in zip(req, run, strict=True)), x)
        for bad in ("", "A" * 9, "A" * 9 + "?", None):
            with self.assertRaises(ValueError):
                decks.executed(bad, "1" * 10)
            with self.assertRaises(ValueError):
                decks.executed("A" * 10, bad)

    def test_projection_histograms_and_adaptive_profiles(self):
        self.assertEqual(self.certificate, certify.compute())
        for name, rows in self.plans.items():
            with self.subTest(deck=name):
                data = self.certificate["schedules"][name]
                self.assertEqual(data["adaptive"]["errors"], independent_adaptive(rows))
                for k in range(11):
                    hist = Counter()
                    for cols in combinations(range(10), k):
                        low, high = projected(rows, cols)
                        hist[str(sum((low & high).values()))] += 1
                    self.assertEqual(hist, data["fixed"][k]["histogram"])

    def test_four_vs_six_witnesses(self):
        # Count actual pairs of prompts with each disjoint two-position change.
        for name, multiplicity in (("half30", 1), ("quad60", 2)):
            rows = self.plans[name]
            changes = Counter()
            for a, b in combinations(rows, 2):
                if a["follow"] == b["follow"]:
                    continue
                changed = tuple(i for i in range(10) if a["bits"][i] != b["bits"][i])
                if len(changed) == 2:
                    changes[changed] += 1
            self.assertEqual(changes, Counter({ij: multiplicity for ij in combinations(range(10), 2)}))
            for cols in combinations(range(10), 9):
                low, high = projected(rows, cols)
                self.assertFalse(low & high)

    def test_minimax_margins(self):
        for name, k, margins in (("half30", 3, [2, 1, -1, -2]), ("quad60", 4, [2, 2, 0, -2, -2])):
            for cols in combinations(range(10), k):
                low, high = projected(self.plans[name], cols)
                for word in map("".join, product("01", repeat=k)):
                    self.assertEqual(low[word] - high[word], margins[word.count("1")])
        self.assertEqual(self.certificate["tie_coefficients"], [90, 15, -9, -6, 6])
        self.assertEqual(self.certificate["majority_errors_per_420"],
                         [210, 168, 168, 140, 140, 110, 110, 70, 70, 0, 0])

    def test_adaptive_counterexample(self):
        tree = self.certificate["schedules"]["quad60"]["adaptive"]["perfect_tree"]
        depths = []
        for r in self.plans["quad60"]:
            node = tree
            seen = set()
            while isinstance(node, dict):
                col = node["column"]
                self.assertNotIn(col, seen)
                seen.add(col)
                node = node[r["bits"][col]]
            self.assertIs(node, r["follow"])
            depths.append(len(seen))
        self.assertEqual(max(depths), 6)

    def test_scoring(self):
        rows = self.plans["quad60"]
        perfect = [dict(id=r["id"], follow=r["follow"]) for r in reversed(rows)]
        result = score.score("quad60", perfect)
        self.assertEqual(result["matched"], 60)
        self.assertEqual(result["fixed"]["ceiling"][8], 58)
        self.assertEqual(result["fixed"]["min_valid_disagreements"][3], 20)
        self.assertEqual(result["adaptive"]["min_valid_disagreements"][6], 0)
        noisy = perfect[:-1]
        noisy[0]["follow"] = None
        noisy[1]["follow"] = not noisy[1]["follow"]
        result = score.score("quad60", noisy)
        self.assertEqual((result["valid"], result["matched"], result["errors_including_unscored"]),
                         (58, 57, 3))
        self.assertEqual(result["fixed"]["excess_matches"][3], 17)
        self.assertGreaterEqual(result["adaptive"]["min_valid_disagreements"][3], 17)
        triple = [dict(id=r["id"], follow=r["bits"][:3].count("1") >= 2) for r in rows]
        result = score.score("quad60", triple)
        self.assertEqual(result["matched"], 40)
        self.assertEqual(result["fixed"]["min_valid_disagreements"][3], 0)
        self.assertEqual(result["adaptive"]["excess_matches"][3], 0)
        blank = score.score("path5", [])
        self.assertEqual(blank["valid"], 0)
        self.assertEqual(blank["errors_including_unscored"], 5)
        row = dict(id="path5-001", follow=True)
        for bad in ([row, row], [dict(row, id="other")], [dict(row, follow=1)], [dict(row, extra=3)], [{}]):
            with self.assertRaises(ValueError):
                score.score("path5", bad)

    def test_v2_retrospective(self):
        data = v2.compute()
        self.assertEqual(data, json.loads(v2.OUTPUT.read_bytes()))
        rules = data["rules"]
        self.assertEqual(rules["informative"], 256)
        self.assertEqual([rules["threshold"][k]["rate_exact"] for k in ("5", "6", "7")], [0, 7, 120])
        self.assertEqual(rules["threshold"]["6"]["action_exact"], 19)
        self.assertEqual(rules["count_then_keep_matches"]["gpt-6.2-sol low"], 761)
        self.assertEqual(rules["count_then_keep_matches"]["gpt-6.2-sol high"], 763)
        reduced = data["start_equals_producer"]
        for key in ("count_then_keep", "gpt-6.2-sol low", "gpt-6.2-sol high"):
            self.assertEqual(reduced[key][3]["min_errors"], 768 - rules["unanimous_else_keep"]["matches"][key])
        self.assertEqual([c["min_errors"] for c in reduced["count_then_keep"][:7]],
                         [128, 128, 91, 46, 32, 12, 0])


if __name__ == "__main__":
    unittest.main()
