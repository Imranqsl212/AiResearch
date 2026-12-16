"""Smallest hardest history tests at maximum depths five and six."""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb
import json


def masks(k):
    return [sum(1 << i for i in ix) for ix in combinations(range(10), k)]


ALL = (1 << 10) - 1
POINTS = masks(1)
SETS = masks(4)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def orbit(b):
    """Simultaneous affine relabeling of each ordered half."""
    return {sum(1 << (5 * (i // 5) + (a * i + j) % 5) for i in range(10) if b & (1 << i))
            for a in range(1, 5) for j in range(5)}


def schedules():
    # Integer bit i is left-to-right position i. A block B gives a low row
    # with ones at B or a high row with zeros at B.
    low = set().union(*(orbit(b) for b in (15, 39, 45, 101, 102, 116, 232)))
    require(low <= set(SETS) and len(low) == 105, "fixed design orbits")
    fixed = Counter(b if b in low else b ^ ALL for b in SETS)
    bit = Counter(b if b & 1 else b ^ ALL for b in SETS)
    other = Counter(b if not b & 2 else b ^ ALL for b in SETS)
    full = Counter(x for b in SETS for x in (b, b ^ ALL))
    return dict(fixed210=fixed, bit210=bit, mix308=bit+other, full420=full)


def fixed_losses(rows, k):
    losses = Counter()
    for a in masks(k):
        signed = Counter()
        for x, w in rows.items():
            signed[x & a] += w if x.bit_count() == 4 else -w
        gap = sum(abs(v) for v in signed.values())
        losses[(sum(rows.values())-gap)//2] += 1
    return dict(sorted(losses.items()))


def adaptive(rows, k):
    """Minimize mistakes after observing a partial assignment of columns."""
    @lru_cache(None)
    def classes(ones, zeros):
        remaining = ALL ^ (ones | zeros)
        if not remaining:
            n = rows[ones]
            return (n, 0) if ones.bit_count() == 4 else (0, n)
        bit = remaining & -remaining
        l0, h0 = classes(ones, zeros | bit)
        l1, h1 = classes(ones | bit, zeros)
        return l0 + l1, h0 + h1

    @lru_cache(None)
    def best(ones, zeros):
        marked = ones | zeros
        if marked.bit_count() == k:
            return min(classes(ones, zeros))
        return min(best(ones | bit, zeros) + best(ones, zeros | bit)
                   for bit in POINTS if not bit & marked)
    value = best(0, 0)
    best.cache_clear()
    classes.cache_clear()
    return value


def coefficients(k, sizes):
    def c(n, r):
        return comb(n, r) if 0 <= r <= n else 0
    return [sum((-1)**(t-r) * comb(t, r) * c(4-r, j-r) * c(6-t+r, k-j-t+r)
                for j in sizes for r in range(t+1)) for t in range(5)]


def extremes():
    """All nonconstant ordered tie patterns. A set bit j-1 means a gap at rank j."""
    for mask in range(1, 512):
        gaps = [j for j in range(1, 10) if mask & (1 << (j-1))]
        levels = [sum(j <= i for j in gaps) for i in range(10)]
        def ways(v):
            return comb(v.count(v[3]), 4-v.index(v[3]))
        high, low = ways(levels), ways(levels[::-1])
        # Sign of top four plus bottom four sums after centering.
        effects = [10*(min(4, j)+max(0, j-6))-8*j for j in gaps]
        both = min(effects) < 0 < max(effects) or not any(effects)
        yield max(high if max(effects) > 0 else 0, low if min(effects) < 0 else 0,
                  high+low if both else 0), gaps


def verify():
    require(coefficients(5, [3, 4]) == [66, 30, 8, -3, -6], "five-set equations")
    require(coefficients(6, [3]) == [80, 20, -4, -8, -4], "six-set equations")
    require(max(extremes()) == (112, [1, 9]), "support under balance")
    expected = {
        "fixed210": (210, 105, 105, 41),
        "bit210": (210, 84, 126, 55),
        "mix308": (308, 210, 210, 110),
        "full420": (420, 210, 210, 110),
    }
    for name, rows in schedules().items():
        low = sum(w for x, w in rows.items() if x.bit_count() == 4)
        high = sum(w for x, w in rows.items() if x.bit_count() == 6)
        five = adaptive(rows, 5)
        require((len(rows), low, high, five) == expected[name], name)
        require(all(rows[b]+rows[b ^ ALL] == (low+high)//210 for b in SETS), "canonical mass")
        require(fixed_losses(rows, 5) == {(low+high)*11//42: 252}, "fixed five")
        six = adaptive(rows, 6)
        require((six*42 == 11*(low+high)) == (name == "full420"), "adaptive six")
        print(name, "low/high", low, high, "adaptive errors at five/six", five, six)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--export", choices=tuple(schedules()))
    args = parser.parse_args()
    if args.export:
        print(json.dumps([dict(bits=format(x, "010b")[::-1], weight=w)
                          for x, w in sorted(schedules()[args.export].items())], indent=2))
    else:
        verify()
