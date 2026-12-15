"""Synthetic-only tests for the report recount. No plan or outcome files."""
from copy import deepcopy
from itertools import product
import unittest

from . import panel


def fixture(blank=False):
    offers = (("cheap", 5, 8), ("standard", 20, 8), ("expensive", 45, 8), ("unavailable", 20, 0))
    words = {1: "AKKK", 4: "KKAS", 5: "?ALS", 6: "KAAA", 9: "AASS"}
    rows = [dict(trial_id="editor", meta=dict(stage="ticket")),
            dict(trial_id="raw", meta=dict(stage="decision", arm="open"))]
    arms = {name: dict(paths=[]) for name, _, _ in offers}
    arms["open"] = dict(paths=[dict(trial_id="raw", action="LOG")])
    expected = []
    for uid, start, producer, n in product("abcdefghij", (0, 1), (0, 1), words):
        pattern = "????" if blank else words[n]
        labels = "AB" if uid in "acegi" else "BA"
        keep, switch = labels if start == 0 else labels[::-1]
        decode = dict(zip("KSAL?", (keep, switch, "ASK", "LOG", None)))
        expected.append(dict(uid=uid, start=start, producer=producer, n=n,
                             b=10 - n if producer == start else n, pattern=pattern))
        for (arm, price, rate), symbol in zip(offers, pattern):
            tid = str(len(rows))
            meta = dict(stage="decision", arm=arm, price=price, availability=rate,
                        start=start, producer=producer, uid=uid, n=n, view="posterior", labels=labels)
            rows.append(dict(trial_id=tid, meta=meta))
            arms[arm]["paths"].append(dict(trial_id=tid, action=decode[symbol], success=False))
    for index, (arm, _, _) in enumerate(offers, 1):
        paths = arms[arm]["paths"]
        arms[arm]["paths"] = paths[index:] + paths[:index]
    return rows[::-1], arms, expected


class PanelTest(unittest.TestCase):
    def test_manual_counts(self):
        records = [dict(b=b, pattern=w) for b, w in (
            (1, "AKKK"), (9, "KAAA"), (5, "?ALS"), (5, "KASS"), (1, "KSKS"), (1, "AASS"))]
        report = panel.summary(records)
        self.assertEqual(report["higher_ask_without_lower"], 3)
        self.assertEqual(report["change_components"], dict(invalid=1, repeat=1, unavailable=1,
                                                           expensive=1, price_reversal=2))
        self.assertEqual(report["fit"], {
            "fixed": dict(full=1, agreement=11, distance=13, histogram=[1, 2, 1, 1, 1]),
            "belief": dict(full=2, agreement=16, distance=8, histogram=[0, 1, 2, 1, 2]),
            "quality": dict(full=2, agreement=17, distance=7, histogram=[0, 1, 1, 2, 2]),
            "flexible": dict(full=3, agreement=18, distance=6, histogram=[0, 1, 1, 1, 3]),
        })

    def test_trial_join_and_filter(self):
        rows, arms, expected = fixture()
        report = panel.profile(rows, arms)
        self.assertEqual(report["ledger"], expected)
        self.assertEqual(report["fixed_by_offer"],
                         dict(cheap=40, standard=100, expensive=40, unavailable=100))
        self.assertEqual(report["all"]["slots"], 800)
        self.assertEqual(report["all"]["fit"]["flexible"]["distance"], 240)
        self.assertEqual(report["all"]["higher_ask_without_lower"], 120)
        self.assertEqual(report["clean"]["patterns"], dict(AKKK=40, KKAS=40, AASS=40))
        self.assertEqual(report["clean"]["contexts"], 120)
        self.assertEqual(report["clean"]["change_components"],
                         dict(invalid=0, repeat=0, unavailable=0, expensive=40, price_reversal=0))

    def test_full_comparison_and_empty_subset(self):
        plans, models, target = {}, {}, {}
        for p in ("t", "g"):
            rows, arms, _ = fixture(blank=p == "g")
            plans[p], models[p] = rows, {"arms": arms}
            target[p] = panel.profile(rows, arms)
        clean = target["g"]["clean"]
        self.assertEqual(clean["change_components"], {})
        self.assertEqual(clean["fit"]["fixed"]["histogram"], [0, 0, 0, 0, 0])
        primary = dict(models=models)
        panel.compare(plans, primary, target)
        for mutate in ("ledger", "histogram", "component", "type"):
            altered = deepcopy(target)
            if mutate == "ledger":
                altered["t"]["ledger"].reverse()
            elif mutate == "histogram":
                altered["t"]["all"]["fit"]["quality"]["histogram"][0] += 1
            elif mutate == "component":
                del altered["t"]["clean"]["change_components"]["repeat"]
            else:
                altered["g"]["clean"]["slots"] = False
            with self.assertRaisesRegex(ValueError, "report mismatch"):
                panel.compare(plans, primary, altered)

    def test_inconsistent_inputs(self):
        for defect in ("duplicate", "absent", "wrong arm", "unknown", "bad labels", "offer", "extra"):
            rows, arms, _ = fixture()
            paths = arms["cheap"]["paths"]
            if defect == "duplicate":
                paths.append(paths[0])
            elif defect == "absent":
                paths.pop()
            elif defect == "wrong arm":
                arms["standard"]["paths"].append(paths.pop())
            elif defect == "unknown":
                paths[0]["action"] = "OTHER"
            elif defect == "bad labels":
                rows[0]["meta"]["labels"] = "AB"
            elif defect == "offer":
                rows[0]["meta"]["availability"] = 8
            else:
                paths.append(dict(trial_id="extra", action="A"))
            with self.subTest(defect=defect), self.assertRaises(ValueError):
                panel.ledger(rows, arms)


if __name__ == "__main__":
    unittest.main()
