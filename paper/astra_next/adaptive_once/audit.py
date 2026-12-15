"""Additional checks of the small catalogs and the compressed count tables."""
from functools import cache
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import critical
from witness import best


def check_five():
    words = critical.universe(5, 1)
    columns = critical.columns(words, 5)
    low = sum(1 << i for i, x in enumerate(words) if x.bit_count() == 1)
    full = (1 << 15) - 1

    @cache
    def depth(mask):
        if not mask & low or not mask & ~low:
            return 0
        return 1 + min(max(depth(mask & c), depth(mask & ~c)) for c in columns
                       if mask & c and mask & ~c)

    for holes in range(full + 1):
        predicted = all(not (holes & c) or (holes & ~c).bit_count() <= 1 for c in columns)
        assert predicted == (depth(holes ^ full) > 3)
    print("All 32,768 five-bit supports agree with the hole rule.")


def check_small_children():
    # Direct optimization on every catalog entry, including each chosen answer.
    words = critical.universe(7, 2)
    entries = critical.seven(critical.six())
    for mask in entries:
        support = [x for i, x in enumerate(words) if mask >> i & 1]
        for j in range(7):
            assert best([x for x in support if (x >> j & 1) == (j < 3)]) == 5
    critical.eight(entries)
    print("All 546 selected seven-bit branches have perfect depth five.")


def check_counts():
    # Bypass the binary search at the checked level. Try every count pair,
    # including both orientations, and compare to the retained frontier.
    checked = 0
    for a in range(1, 5):
        for b in range(1, 5):
            n = a + b + 2
            for t in range(n + 1):
                if n == 10:
                    assert not any(critical.possible(a, b, t, p, 97 - p) for p in range(1, 97))
                    continue
                front = critical.frontier(a, b, t)
                for p in range(1, comb(n, a) + 1):
                    for q in range(1, comb(n, b) + 1):
                        direct = critical.possible(a, b, t, p, q)
                        assert direct == critical.fits(front, p, q)
                        checked += 1
    print("Count pairs checked against compressed frontiers", checked)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    check_five()
    check_small_children()
    check_counts()
