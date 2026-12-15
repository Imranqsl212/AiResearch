"""Schedule-only cross-checks. Run with Python 3.11 and -B -S."""

from collections import Counter
from itertools import product
from pathlib import Path
import csv
import gzip
import json
import unittest

if __package__:
    from . import audit
else:
    import audit


def card_counts(rows, rule):
    """Replay each witness directly by counting cards in each Edit block."""
    seen = Counter()
    counts = [0, 0, 0, 0]
    for row in rows:
        if row["mode"] != "edit":
            continue
        key = row["uid"], row["start"], row["producer"]
        slot = seen[key]
        seen[key] += 1
        if row["view"] not in ("raw", "masked"):
            continue
        same = row["start"] == row["producer"]
        act = rule[slot if len(rule) == 18 or same else slot + 18]
        masked = row["view"] == "masked"
        for n in (1, 4, 5, 6, 9) if masked else (row["n"],):
            for card in range(10):
                needed = "S" if (card < n) == same else "D"
                if act == needed:
                    counts[2 * masked + (act == "D")] += 1
    p, r, mp, mr = counts
    return p - mp, r - mr, *counts


class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cells = {k: audit.load_plan(k) for k in ("t", "g")}
        cls.slots = {k: audit.pooled(m) for k, m in cls.cells.items()}

    def test_invariance_and_mass(self):
        for cells in self.cells.values():
            for half in (cells[:18], cells[18:]):
                self.assertEqual(list(map(sum, zip(*half))), [500] * 3)
            for a, b in product("SDN", repeat=2):
                self.assertEqual(audit.evaluate(cells, a * 18 + b * 18)[:2], (0, 0))

    def test_gate_boundaries(self):
        self.assertTrue(audit.passes((50, -49)))
        self.assertFalse(audit.passes((49, 200)))
        self.assertFalse(audit.passes((100, -50)))
        points = [(60, -25, "A"), (50, -24, "B"), (70, -50, "C")]
        self.assertEqual([x[2] for _, x in audit.optima(points)], ["A", "B", "B"])

    def test_frontier_against_exhaustive_search(self):
        for cells in (self.slots["t"][:7], self.cells["g"][14:21]):
            for actions in ("SD", "SDN"):
                expected = {}
                for rule in product(actions, repeat=len(cells)):
                    p, r = audit.evaluate(cells, rule)[:2]
                    expected[p] = max(expected.get(p, r), r)
                found = audit.frontier(cells, actions)
                self.assertEqual({p: r for p, r, _ in found}, expected)

    def test_sharp_preservation_with_neither(self):
        for name, expected in (("t", (312, 483)), ("g", (320, 402))):
            for masses, limit in zip((self.slots[name], self.cells[name]), expected):
                self.assertEqual(sum(max(s - m, 0) for s, d, m in masses), limit)
                best = max(x for x in audit.frontier(masses, "SDN") if x[1] > -50)
                self.assertEqual(best[0], limit)
                self.assertGreaterEqual(best[1], 0)

    def test_binary_cuts(self):
        for name, cuts in (("t", [13, 14]), ("g", [17])):
            winners = [rule for rule in audit.one_cut(1, "SD")
                       if audit.passes(audit.evaluate(self.slots[name], rule))]
            self.assertEqual(winners, ["S" * k + "D" * (18 - k) for k in cuts])
        for switches in (1, 2, 3):
            both = [rule for rule in audit.binary_switches(switches)
                    if all(audit.passes(audit.evaluate(c, rule)) for c in self.slots.values())]
            self.assertEqual(both, [] if switches < 3 else ["S" * 11 + "D" + "S" * 5 + "D"])

    def test_common_cuts(self):
        pooled = ["S" * k + "N" * (18 - k) for k in (4, 6, 13, 14, 15, 17)]
        special = ["S" * 17 + a + "S" * 17 + b for a, b in ("DN", "ND")]
        both = [rule for rule in audit.one_cut(2, "SDN")
                if all(audit.passes(audit.evaluate(c, rule)) for c in self.cells.values())]
        self.assertCountEqual(both, [r * 2 for r in pooled] + special)

    def test_certificate_by_direct_card_count(self):
        saved = Path(__file__).with_name("certificate.tsv").read_text()
        self.assertEqual(audit.certificate(), saved)
        rows = {}
        for name in self.cells:
            with gzip.open(audit.PLANS / f"transfer_{name}" / "plan.jsonl.gz") as source:
                rows[name] = [json.loads(line)["meta"] for line in source]
        for record in csv.DictReader(saved.splitlines(), delimiter="\t"):
            rule = record["rule"].replace("/", "")
            observed = card_counts(rows[record["plan"]], rule)
            fields = ("dP", "dR", "RawP", "RawR", "MaskedP", "MaskedR")
            self.assertEqual(observed, tuple(int(record[k]) for k in fields))


if __name__ == "__main__":
    unittest.main()
