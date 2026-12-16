"""Tests for the read-only Edit recount."""

from itertools import product
import gzip
import json
import unittest

if __package__:
    from . import recount as rc
else:
    import recount as rc


class ChoiceTests(unittest.TestCase):
    def test_weighting(self):
        # Within X, a 1/10 row and a 6/10 row prefer opposite labels.
        # Their best single decision gets 9 + 4 tenths, including both rows.
        counts = (10, 2, "stop")
        rows = list(zip(rc.RATES, "XYYXY", [counts] * 5))
        report = rc.summarize({0: rows})
        self.assertEqual(report["best_tenths"], dict(text=31, counts=25, both=31, output=25))
        self.assertEqual(report["full_evidence_tenths"], 35)
        self.assertEqual(report["total_tenths"], 50)
        self.assertEqual(report["partition_contexts"]["text_vs_counts"]["left_strictly_finer"], 1)

    def test_equal_value_does_not_imply_equal_partition(self):
        count = (10, 2, "stop")
        rows = [(1, "x", count), (9, "x", count), (5, "x ", count)]
        report = rc.summarize({0: rows})
        self.assertEqual(set(report["best_tenths"].values()), {15})
        self.assertEqual(report["partition_contexts"]["text_vs_output"]["left_strictly_finer"], 1)

    def test_crossed_partitions(self):
        x, y = (10, 2, "stop"), (11, 2, "stop")
        rows = [(0, "a", x), (10, "a", y), (10, "b", x), (0, "b", y)]
        report = rc.summarize({0: rows})
        self.assertEqual(report["best_tenths"], dict(text=20, counts=20, both=40, output=20))
        self.assertEqual(report["partition_contexts"]["text_vs_counts"]["incomparable"], 1)
        self.assertEqual(report["partition_contexts"]["text_vs_both"]["right_strictly_finer"], 1)
        self.assertEqual(report["partition_contexts"]["counts_vs_output"]["left_strictly_finer"], 1)

    def test_finish_and_context(self):
        x, y = (10, 2, "stop"), (10, 2, "length")
        a = [(0, "x", x), (10, "x", y)]
        b = [(10, "x", x), (0, "x", y)]
        report = rc.summarize({0: a, 1: b})
        self.assertEqual(report["best_tenths"], dict(text=20, counts=40, both=40, output=20))


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = list(rc.receipts("transfer_t"))

    def test_prompts(self):
        for plan, _ in self.pairs:
            context, view, level, mass, *_ = rc.parse(plan["prompt"])
            if view == "confirmed":
                self.assertEqual(mass, 10 if level == "A" else 0)
            elif view == "masked":
                self.assertEqual(mass, 5)
            else:
                self.assertEqual(mass if context[-1] == "A" else 10 - mass, level)

    def test_panel_mismatch(self):
        first, end = self.pairs[0]
        changed_meta = dict(first, meta=dict(first["meta"], producer=1 - first["meta"]["producer"]))
        with self.assertRaisesRegex(ValueError, "metadata"):
            rc.panel([(changed_meta, end)])
        with self.assertRaisesRegex(ValueError, "duplicated"):
            rc.panel(self.pairs[:1] * 2)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            rc.panel(self.pairs[:-1])
        altered = dict(first, prompt="extra " + first["prompt"])
        with self.assertRaisesRegex(ValueError, "drift"):
            rc.panel([(altered, end)] + self.pairs[1:])

    def test_bad_receipts(self):
        path = rc.ROOT.parent / "runs" / "transfer_t"
        head = json.loads((path / "freeze.json").read_bytes())
        with gzip.open(path / "plan.jsonl.gz") as plans, gzip.open(path / "events.jsonl.gz") as events:
            plan = json.loads(next(plans))
            start, end, _, other = [json.loads(next(events)) for _ in range(4)]
        for bad in (other, dict(end, response=end["response"] + " "), dict(end, output_tokens=-1),
                    dict(end, finish="failed"), dict(end, previous="0"*64), dict(end, resent=True)):
            with self.assertRaises(ValueError):
                rc.check_receipt(head, 1, plan, start, bad, rc.digest(head))

    def test_exact_replay_and_exhaustive_choices(self):
        expected = json.loads((rc.ROOT / "result.json").read_bytes())
        self.assertEqual(rc.recount(), expected)
        for wave in rc.PROFILES:
            groups, _ = rc.panel(self.pairs if wave == "transfer_t" else rc.receipts(wave))
            for view, contexts in groups.items():
                result = expected[wave]["views"][view]
                self.assertEqual(result["contexts"], 40)
                self.assertEqual(result["rows"], 40 * len(rc.VIEWS[view]))
                for key, fn in dict(text=lambda r: r[1], counts=lambda r: r[2],
                                    output=lambda r: r[2][1], both=lambda r: r[1:]).items():
                    score = 0
                    for rows in contexts.values():
                        keys = set(map(fn, rows))
                        values = []
                        for choice in product("AB", repeat=len(keys)):
                            rule = dict(zip(keys, choice))
                            values.append(sum(r[0] if rule[fn(r)] == "A" else 10 - r[0] for r in rows))
                        score += max(values)
                    self.assertEqual(score, result["best_tenths"][key])


if __name__ == "__main__":
    unittest.main()
