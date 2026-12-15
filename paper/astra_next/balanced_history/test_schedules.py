"""Independent replay on literal letters. Reads only schedules.json."""

import json
import unittest
from collections import Counter
from functools import cache
from itertools import combinations, groupby, product
from pathlib import Path


DATA = json.loads(Path(__file__).with_name("schedules.json").read_text(encoding="utf-8"))
REQUEST = DATA["requested"]
BLOCKS = DATA["blocks"]
POSITIONS = range(10)
MAIN = ("pair20", "cycle40", "cycle60")


def agreements(word):
    return sum(a == b for a, b in zip(REQUEST, word))


FULL = [
    "".join(w) for w in product("AB", repeat=10)
    if w.count("A") == 5 and agreements(w) in (4, 6)
]


def errors(words, feature):
    low = Counter(feature(w) for w in words if agreements(w) == 4)
    high = Counter(feature(w) for w in words if agreements(w) == 6)
    return sum((low & high).values())


def fixed(words, k, mixed=False):
    return min(
        errors(words, lambda w: tuple(w[i] for i in positions))
        for positions in combinations(POSITIONS, k)
        if not mixed or len({REQUEST[i] for i in positions}) == 2
    )


def adaptive(words):
    # Each integer is a set of slot indices. Repeats retain their full mass.
    columns = [
        sum(1 << j for j, w in enumerate(words) if w[i] == "A") for i in POSITIONS
    ]
    high = sum(1 << j for j, w in enumerate(words) if agreements(w) == 6)

    @cache
    def solve(mask, depth):
        leaf = min((mask & high).bit_count(), (mask & ~high).bit_count())
        if depth == 0 or leaf == 0:
            return leaf
        return min(
            [leaf] + [
                solve(mask & col, depth - 1) + solve(mask & ~col, depth - 1)
                for col in columns if 0 < mask & col < mask
            ]
        )

    result = [solve((1 << len(words)) - 1, k) for k in range(6)]
    solve.cache_clear()
    return result


def grams(w, n):
    return tuple(sorted(w[i:i+n] for i in range(11 - n)))


def runs(w):
    return tuple(sorted((x, len(list(g))) for x, g in groupby(w)))


class Schedules(unittest.TestCase):
    def test_support(self):
        self.assertEqual(REQUEST, "ABAABABBAB")
        self.assertEqual(len(FULL), 200)
        self.assertEqual(set(BLOCKS), set(MAIN) | {
            "weighted14", "split20", "ends8", "ends10", "ends12"
        })
        for name, words in BLOCKS.items():
            self.assertTrue(set(words) <= set(FULL))
            self.assertEqual(len(set(words)), int("".join(filter(str.isdigit, name))))
            self.assertEqual(sum(agreements(w) == 4 for w in words),
                             4 if name == "ends10" else len(words) // 2)
            if name.startswith("ends"):
                self.assertEqual({w[0] + w[-1] for w in words}, {"AB"})
        self.assertEqual(Counter(Counter(BLOCKS["weighted14"]).values()), {1: 8, 2: 6})
        for n, name in enumerate(MAIN, 1):
            self.assertEqual(BLOCKS[name], BLOCKS["cycle60"][:20*n])
        for name in ("cycle40", "cycle60", "split20"):
            words = BLOCKS[name]
            columns = {tuple(w[i] == REQUEST[i] for w in words) for i in POSITIONS}
            self.assertEqual(len(columns), 10)
            self.assertFalse(any(tuple(not v for v in c) in columns for c in columns))

    def test_all_query_budgets(self):
        for name, words in {**BLOCKS, "full200": FULL}.items():
            with self.subTest(name=name):
                n = len(words)
                fx = ad = [n//2, 2*n//5, 2*n//5, 3*n//10, 3*n//10, 0]
                if name in ("split20", "weighted14"):
                    fx, ad = [10, 8, 7, 6, 3, 0], [10, 8, 6, 6, 0, 0]
                elif name == "ends8":
                    fx, ad = [4, 3, 2, 2, 0, 0], [4, 3, 2, 1, 0, 0]
                elif name == "ends10":
                    fx = ad = [4, 4, 3, 3, 0, 0]
                elif name == "ends12":
                    fx = ad = [6, 4, 3, 3, 0, 0]
                self.assertEqual([fixed(words, k) for k in range(6)], fx)
                self.assertEqual(adaptive(words), ad)

    def test_mixed_five(self):
        for name, loss in zip(MAIN, (0, 6, 12)):
            self.assertEqual(fixed(BLOCKS[name], 5, mixed=True), loss)
        self.assertEqual(fixed(FULL, 5, mixed=True), 48)

    def test_additional_features(self):
        for d, name in enumerate(MAIN, 1):
            words = BLOCKS[name]
            self.assertEqual(set(words), {w[::-1] for w in words})
            self.assertEqual(set(words), {w.translate(str.maketrans("AB", "BA")) for w in words})
            self.assertEqual(errors(words, runs), 10*d)
            self.assertEqual(errors(words, lambda w: (grams(w, 2), runs(w))), 8*d)
            self.assertEqual(errors(words, lambda w: w[::2].count("A")), 8*d)
            self.assertEqual(min(
                errors(words, lambda w: w[i:j].count("A"))
                for i, j in combinations(range(11), 2)
            ), 8*d)
            self.assertEqual(errors(words, lambda w: grams(w, 3)), (10, 14, 19)[d-1])
            self.assertEqual(errors(words, lambda w: (grams(w, 2), grams(w, 3))),
                             (8, 12, 16)[d-1])
        self.assertEqual(errors(BLOCKS["ends12"], lambda w: grams(w, 2)), 6)

    def test_uniform_ten_slot_necessity(self):
        # Under uniform canonical pairs, one orientation per edge has 2^10 options.
        allowed = []
        for signs in product((0, 1), repeat=10):
            words = []
            for edge, high in zip(combinations(range(5), 2), signs):
                bits = [high ^ (i in edge) for i in range(5)]
                stream = {x: iter(bits) for x in "AB"}
                words.append("".join(
                    x if next(stream[x]) else ("B" if x == "A" else "A")
                    for x in REQUEST
                ))
            if all(errors(words, lambda w: tuple(w[i] for i in pos)) == 3
                   for pos in combinations([i for i in POSITIONS if REQUEST[i] == "A"], 3)):
                allowed.append(sum(signs))
        self.assertEqual(Counter(allowed), {4: 5, 6: 5})


if __name__ == "__main__":
    unittest.main()
