"""Exhaustive finite tests for binary assignments, repetitions and unusable replies."""
from collections import Counter
from itertools import product
from unittest import TestCase, main

from ..analysis.archive import Answer, Block, INVALID
from ..analysis import matched
from . import crosstab as independent


def answer(key, x, recovery=None):
    return Answer(str(x), x, x if recovery is None else recovery, "", 1, str(key), 1)


def block(start, display, answers):
    return Block("test", "case", start, display, {}, answers)


class EveryReply(TestCase):
    def test_patterns(self):
        choices = (INVALID, 0, 1)
        names = {INVALID: "X", 0: "old", 1: "new"}
        split = Counter(incomplete_menu=65, only_A=1, only_B=1, first_target=1, second_target=1,
                        all_correct=1, all_wrong=1, opposite_orientations=2, one_correct_pair=4,
                        one_reversed_pair=4)
        for task, order in independent.FAMILIES.items():
            keys = tuple(product((0, 1), order))
            for start, shown in product((0, 1), repeat=2):
                cases = Counter()
                for values in product(choices, repeat=4):
                    b = block(start, shown, {k: answer(k, v, 1) for k, v in zip(keys, values)})
                    base = start if task == "direct" else shown
                    expected = {order[0]: base, order[1]: 1-base}
                    decoded = {(names[f], arm): (names[v], names[expected[arm]])
                               for (f, arm), v in zip(keys, values)}
                    kind = matched.shape(b, task, False)
                    self.assertEqual(kind, independent.pattern(decoded, order))
                    self.assertEqual(matched.shape(b, task, True),
                                     "first_target" if base == 1 else "second_target")
                    cases[kind] += 1
                self.assertEqual(cases, split)

    def test_match_and_label(self):
        for start, shown in product((0, 1), repeat=2):
            keys = tuple(product((0, 1), ("keep", "change", "high", "low")))
            for values in product((0, 1), repeat=8):
                mapping = dict(zip(keys, values))
                b = block(start, shown, {k: answer(k, v) for k, v in mapping.items()})
                items = list(matched.match(b))
                self.assertCountEqual([r["display_label"]+r["target_label"] for r in items],
                                      independent.CELLS)
                self.assertCountEqual([r[key+"_id"] for r in items for key in ("direct", "evidence")],
                                      map(str, keys))
                for row in items:
                    f = int(row["mode_A"] == "new")
                    ideal = start if row["direct_arm"] == "keep" else 1-start
                    high = row["evidence_arm"] == "high"
                    self.assertEqual(ideal, shown if high else 1-shown)
                    self.assertEqual("A" if ideal == f else "B", row["target_label"])
                    for name in ("direct", "evidence"):
                        actual = mapping[f, row[name+"_arm"]]
                        self.assertEqual(row[name+"_choice"], "A" if f == actual else "B")
                        self.assertEqual(row[name+"_hit"], ideal == actual)
                    self.assertEqual(row["exact"], row["direct_choice"] == row["evidence_choice"])

    def test_no_missing_match(self):
        raw = {"x": "A", "y": "B"}
        trials = {"x": ["R000", "old", "old", "old", "keep", "old", "old"],
                  "y": ["R000", "old", "old", "old", "low", "new", "new"]}
        with self.assertRaisesRegex(ValueError, "inner join"):
            independent.build("test", raw, trials, 6)
        trials["y"] = trials["x"]
        with self.assertRaisesRegex(ValueError, "one answer per order"):
            independent.build("test", raw, trials, 6)


if __name__ == "__main__":
    main()
