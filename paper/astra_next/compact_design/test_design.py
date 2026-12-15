"""Pure string and AST checks. No model, submitted code or fixture is run."""
from functools import lru_cache
from itertools import product
import json
import unittest
from unittest.mock import patch

from .accounting import losses
from .feasible import shortest, wire
from .patch import Invalid, Location, Rejected, decode, deliver, substitute


EXCERPT = "SCALE = 1\n\n\ndef cost(number, unit=3):\n    return number * unit + SCALE\n"


def reply(pairs):
    return dict(finish="stop", response=json.dumps(pairs))


def apply(pairs):
    return deliver(EXCERPT, "cost", reply(pairs))


def bruteforce(source, target):
    """Try every pair of cut points, counting overlaps by direct enumeration."""
    if source == target:
        return 2

    @lru_cache(maxsize=None)
    def cost(i, j):
        if i == len(source):
            return 0 if j == len(target) else float("inf")
        best = float("inf")
        if j < len(target) and source[i] == target[j]:
            best = cost(i+1, j+1)
        for k in range(i+1, len(source)+1):
            old = source[i:k]
            if sum(source.startswith(old, h) for h in range(len(source))) != 1:
                continue
            for l in range(j, len(target)+1):
                pair = json.dumps([old, target[j:l]], ensure_ascii=False, separators=(",", ":"))
                best = min(best, len(pair.encode()) + 1 + cost(k, l))
        return best

    return 1 + cost(0, 0)


class PatchTest(unittest.TestCase):
    def test_public_inputs_only(self):
        with patch("paper.astra_next.upstream.splice.load", side_effect=AssertionError):
            self.assertEqual(apply([]), EXCERPT)
            self.assertEqual(apply([["unit=3", "unit=3"]]), EXCERPT)
            self.assertEqual(apply([["unit=3", "unit=4"]]), EXCERPT.replace("unit=3", "unit=4"))
            self.assertEqual(apply([[" + SCALE", ""]]), EXCERPT.replace(" + SCALE", ""))
            self.assertEqual(apply([["    return", "    total = 0\n    return"]]),
                             EXCERPT.replace("    return", "    total = 0\n    return"))

    def test_simultaneous(self):
        for pairs in [[["abc", "de"], ["de", "abc"]], [["de", "abc"], ["abc", "de"]]]:
            self.assertEqual(substitute("abcde", pairs), "deabc")
        self.assertEqual(substitute("abab", [["abab", "c"]]), "c")

    def test_format(self):
        for obj in ({}, [None], ["word"], [["x"]], [["x", "y", "z"]], [[1, "y"]],
                    [["", "x"]], [["x", None]], [["x", "\ud800"]]):
            with self.subTest(obj=obj), self.assertRaises(Invalid):
                apply(obj)
        for text in ("", "KEEP", "[] []", "[['one','two']]", "[] and prose"):
            with self.subTest(text=text), self.assertRaises(Invalid):
                decode(dict(finish="stop", response=text))
        with self.assertRaises(Invalid):
            decode(dict(finish="length", response="[]"))

    def test_locations(self):
        for pairs in ([["SCALE = 1", "SCALE = 4"]], [["number", "total"]],
                      [["unit=3", "unit=9"], ["3", "7"]],
                      [["unit=3", "unit=9"], ["unit=3", "unit=2"]],
                      [["unit=3", "unit=9"], ["unit=9", "unit=1"]]):
            with self.subTest(pairs=pairs), self.assertRaises(Location):
                apply(pairs)
        with self.assertRaises(Location):
            substitute("aaaa", [["aaa", "b"]])

    def test_splice(self):
        for old, new in (
            ("def cost", "def total"), ("unit=3", "units=3"), ("unit=3", "unit"),
            ("unit=3", "*, unit=3"), ("unit=3", "unit=3, tax=2"), ("unit=3", "unit="),
            ("def cost", "@wrapper\ndef cost"), ("def cost", "import math\ndef cost"),
            ("def cost", "# silently dropped\ndef cost"), ("def cost", "SCALE = 1\ndef cost"),
            (" + SCALE", "\nSCALE = 5"), (" + SCALE", "\n# extra line"),
            (" + SCALE", "\ndef cost(number, unit=3):\n    return unit"),
            (" + SCALE", " " * 8192),
        ):
            with self.subTest(old=old, new=new), self.assertRaises(Rejected):
                apply([[old, new]])

    def test_byte_minimum(self):
        for alphabet, depth in (("ab", 4), ('a"\\\nλ🙂', 2)):
            words = ["".join(t) for k in range(depth+1) for t in product(alphabet, repeat=k)]
            for s, t in product(words[1:], words):
                pairs = shortest(s, t)
                self.assertEqual(substitute(s, pairs), t, (s, t))
                self.assertEqual(len(wire(pairs).encode()), bruteforce(s, t), (s, t))
        self.assertEqual(shortest("", ""), [])
        with self.assertRaises(ValueError):
            shortest("", "a")

    def test_loss_accounting(self):
        # Enumerate deterministic insertion and testing maps, then optimize
        # over every receipt decoder and every reassignment of the two files.
        r = (("stop", "[]"), ("length", "[]"))
        for choose in product(range(2), repeat=2):
            receipts = tuple(r[i] for i in choose)
            for outputs in product((None, b"x", b"y"), repeat=2):
                files = tuple(outputs[i] for i in choose)
                for x, y in product(("A", "B", None), repeat=2):
                    grade = {None: None, b"x": x, b"y": y}
                    modes = tuple(grade[f] for f in files)
                    counts = losses(receipts, files, modes)
                    self.assertGreaterEqual(min(counts.values()), 0)
                    self.assertEqual(sum(counts.values()), 2 - (modes[0]=="A") - (modes[1]=="B"))
                    decoded = max((d[choose[0]]=="A") + (d[choose[1]]=="B")
                                  for d in product("AB", repeat=2))
                    self.assertEqual(2-counts["receipt"], decoded)
                    best = max((modes[i]=="A") + (modes[j]=="B")
                               for i, j in product(range(2), repeat=2))
                    self.assertEqual(decoded-counts["insertion"]-counts["behavior"], best)
        with self.assertRaises(ValueError):
            losses([r[0]]*2, [b"x", b"y"], ["A", "B"])
        with self.assertRaises(ValueError):
            losses(r, [b"x", b"x"], ["A", "B"])
        with self.assertRaises(ValueError):
            losses(r, [None, b"x"], ["A", "B"])


if __name__ == "__main__":
    unittest.main()
