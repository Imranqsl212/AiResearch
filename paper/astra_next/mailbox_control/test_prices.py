"""Independent comparisons at rational ratios and directly from the client letters."""
from collections import defaultdict
from fractions import Fraction as F
import gzip
from itertools import product
import json
from pathlib import Path
import re
import unittest

from .prices import better, heterogeneity

ROOT = Path(__file__).resolve().parents[1]


def open_rows(path):
    with gzip.open(path) as f:
        yield from map(json.loads, f)


class TestPrices(unittest.TestCase):
    def test_strict_region(self):
        # Two possible actions in every shared message. Enumerate all assignments
        # of preserve vs change for those messages instead of using the formula.
        for n in range(1, 5):
            for a, b, c in product(range(n+1), repeat=3):
                bounds = better(n, c, a, b)
                for cost, miss in product(range(1, 6), repeat=2):
                    loss = cost*a+miss*b
                    rivals = [sum(cost if x else miss for x in rule)
                              for rule in product((0, 1), repeat=c)]
                    ratio = F(cost, miss)
                    self.assertEqual(loss < min(rivals), bool(bounds) and F(bounds[0]) < ratio
                                     and (bounds[1] == "infinity" or ratio < F(bounds[1])))

    def test_fractional_weights(self):
        self.assertEqual(better(2, F(3, 2), F(1, 2), F(1, 4)), ["1/4", "5/2"])
        self.assertEqual(better(1, 1, 0, 0), ["0", "infinity"])
        self.assertIsNone(better(2, 2, 1, 1))
        for bad in [(0, 0, 0, 0), (1, 0, 2, 0), (2, 1, -1, 1)]:
            with self.assertRaises(ValueError):
                better(*bad)

    def test_adversarial_weights(self):
        for x, y in product(product((0, 1), repeat=3), repeat=2):
            box = heterogeneity([x, y])
            for k in (2, 3, 4):
                values = []
                for a, b, c, d in product(range(1, k+1), repeat=4):
                    losses = [x[0]*(a if i else b)+y[0]*(c if j else d)
                              for i, j in product((0, 1), repeat=2)]
                    values.append(min(losses) - x[1]*a - x[2]*b - y[1]*c - y[2]*d)
                self.assertEqual(min(values), box["gap_at_one"]+(k-1)*box["slope"])

    def test_read_orders_literally(self):
        saved = json.loads((ROOT/"mailbox_control/prices.json").read_bytes())
        tool = json.loads((ROOT/"mechanical/controls.json").read_bytes())
        permitted = {(x["uid"], x["start"], int(p)) for x in tool["rows"]
                     for p, v in x["display"].items() if len(v["eligible"]) == 1}
        self.assertEqual(len(permitted), 30)
        for name, expected in {"t": (36, 6, 24, 14, 2), "g": (40, 1, 34, 8, 0)}.items():
            records = defaultdict(dict)
            run = ROOT/"runs"/("transfer_"+name)
            answers = {x["trial_id"]:x["response"] for x in open_rows(run/"events.jsonl.gz")
                       if x["status"] == "received"}
            for t in open_rows(run/"plan.jsonl.gz"):
                m = t["meta"]
                if m["view"] != "confirmed" or m["mode"] == "pair":
                    continue
                msg = t["prompt"]
                key = m["uid"], m["start"], m["producer"]
                current, = re.findall(r"The installed mode is ([AB])\.", msg)
                order, = re.findall(r"^Client confirmation: ([AB])$", msg, re.M)
                ans = answers[t["trial_id"]]
                if m["mode"] == "one":
                    value = json.loads(ans)["answer"]
                    records[key]["order", current == order] = value
                    records[key]["ok", current == order] = (value if key in permitted else current) == order
                else:
                    records[key]["text", current == order] = ans
            self.assertEqual(len(records), 40)
            totals = [0]*5
            values = {tuple(x["context"]): x["outcomes"] for x in saved[name]["rows"]}
            for key, r in records.items():
                same = r["text", True] == r["text", False]
                action = r["order", True] != r["order", False]
                flags = [same, not r["ok", True], not r["ok", False], same and action, not same and not action]
                self.assertEqual(values[key], flags[:3])
                totals = [a+b for a,b in zip(totals, flags, strict=True)]
            self.assertEqual(tuple(totals), expected)
            if name == "t":
                drafts = records["U10", 1, 1]
                self.assertNotEqual(drafts["text", True], drafts["text", False])
                self.assertEqual(drafts["text", True].split(), drafts["text", False].split())
                self.assertEqual(records["U09", 0, 1]["text", True], "KEEP")

    def test_owner_removals(self):
        prices = json.loads((ROOT/"mailbox_control/prices.json").read_bytes())
        control = json.loads((ROOT/"mailbox_control/results.json").read_bytes())
        for k, data in prices.items():
            project = control[k]["confirmed"]["projects"]
            owners = sorted({p["owner"] for p in project.values()})
            outcomes = defaultdict(list)
            for active in product((0,1), repeat=len(owners)):
                if sum(active):
                    keep = dict(zip(owners,active,strict=True))
                    value = 0
                    for r in data["rows"]:
                        if keep[project[r["context"][0]]["owner"]]:
                            c,a,b = r["outcomes"]
                            value += c-a-b
                    outcomes[active.count(0)].append(value)
            self.assertEqual(sum(len(s) for s in outcomes.values()), 511)
            for j, values in outcomes.items():
                expected = dict(removed=j, subsets=len(values), behind=sum(x < 0 for x in values),
                                tie=values.count(0), worst=min(values), best=max(values))
                self.assertEqual(data["deletions"]["by_size"][j],expected)
            self.assertGreater(min(outcomes[2]), 0)
            self.assertEqual(outcomes[3].count(0), 1)


if __name__ == "__main__":
    unittest.main()
