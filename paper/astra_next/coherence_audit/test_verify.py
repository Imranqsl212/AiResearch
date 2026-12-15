"""Synthetic checks independent of the implementation and all recorded runs."""
from itertools import product
import unittest

from . import verify


def lattice_codes():
    # 240 includes all perfect-execution cutoffs, supplied probabilities,
    # and direct-tie witnesses. Gains are scaled by 100 * 240.
    scale = 240
    supplied = {str(i): i * scale // 10 for i in (1, 4, 5, 6, 9)}
    fixed = {b: set() for b in supplied}
    quality = {b: set() for b in supplied}
    belief, flexible = set(), set()
    for r in range(scale + 1):
        for d in range(scale - r + 1):
            choices = []
            for cost, rate in ((5, 80), (20, 80), (45, 80), (20, 0)):
                gains = (0, 100 * (r - d), rate * r - cost * scale, -cost * scale)
                best = max(gains)
                choices.append([k for k, gain in zip("KSAL", gains) if gain == best])
            codes = set(map("".join, product(*choices)))
            flexible.update(codes)
            if r + d == scale:
                belief.update(codes)
            for b, bound in supplied.items():
                if r <= bound and d <= scale - bound:
                    quality[b].update(codes)
                    if r + d == scale:
                        fixed[b].update(codes)
    return {"fixed": fixed, "belief": dict.fromkeys(supplied, belief),
            "quality": quality, "flexible": dict.fromkeys(supplied, flexible)}


class CompletionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.codes = lattice_codes()

    def test_all_completions(self):
        for model, rows in self.codes.items():
            for b, codes in rows.items():
                self.assertCountEqual(codes, verify.COMPLETIONS[model][b], (model, b))

    def test_all_subsets(self):
        # Project the grid winners onto each set of retained offers.
        def projections(code):
            return tuple("".join(c for i, c in enumerate(code) if mask & (1 << i))
                         for mask in range(16))

        words = {pattern: projections(pattern) for pattern in verify.PATTERNS}
        for model, rows in self.codes.items():
            for b, codes in rows.items():
                possible = [set(column) for column in zip(*(words[c] for c in codes))]
                for pattern, projected in words.items():
                    expected = {i for i, word in enumerate(projected) if word in possible[i]}
                    self.assertEqual(verify.subsets(pattern, model, b), expected, (model, b, pattern))

    def test_every_synthetic_count(self):
        def count(pattern, candidates):
            return max(sum(x == y for x, y in zip(pattern, c)) for c in candidates)

        patterns = list(map("".join, product("KSAL?", repeat=4)))
        table = {model: {b: {p: count(p, candidates) for p in patterns}
                         for b, candidates in rows.items()} for model, rows in self.codes.items()}
        self.assertEqual(verify.check_lookup(table), 12500)
        row = table["fixed"]["1"]
        for bad in (3, 4.0, True):
            row["AKKK"] = bad
            with self.assertRaises(ValueError):
                verify.check_lookup(table)
        del row["AKKK"]
        with self.assertRaises(ValueError):
            verify.check_lookup(table)

    def test_partial_choices(self):
        # The cheap keep can stand alone, or the other three choices can coexist.
        self.assertEqual(verify.subsets("KASS", "belief", "4"),
                         {0, 1, 2, 4, 6, 8, 10, 12, 14})
        self.assertEqual(verify.subsets("KL?A", "flexible", "1"), {0, 1})
        self.assertEqual(verify.subsets("??LL", "fixed", "5"), {0})
        self.assertEqual(verify.maximum("AASK", "fixed", "5"), 4)
        self.assertEqual(verify.maximum("AASK", "quality", "1"), 3)
        self.assertEqual(verify.maximum("KSKS", "quality", "1"), 4)
        self.assertEqual(verify.maximum("KSKS", "belief", "1"), 2)
        for malformed in ("", "AKK", "ASKKK", "AXKK"):
            with self.assertRaises(ValueError):
                verify.subsets(malformed, "flexible", "1")

    def test_disjoint_exclusions(self):
        for p in verify.PATTERNS:
            remaining = 4 - p.count("L") - p.count("?") - p[2:].count("A")
            inversion = p[0] in "KS" and p[1] == "A"
            self.assertEqual(verify.maximum(p, "flexible", "5"), remaining - inversion)
            self.assertEqual(verify.maximum(p, "quality", "1"), remaining - (p[1] == "A"))


if __name__ == "__main__":
    unittest.main()
