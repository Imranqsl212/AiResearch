"""Finite checks for the adaptive depth-seven support threshold."""
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import hard


def witness():
    words = [31 ^ (1 << i) ^ (pair << y)
             for x, y in ((0, 5), (5, 0))
             for i in range(x, x + 5)
             for pair in (0, 3, 5, 6, 24)]
    assert len(set(words)) == 50
    assert Counter(w.bit_count() for w in words) == {4: 25, 6: 25}
    assert hard(words, 10, 7) and not hard(words, 10, 8)
    print("Balanced 50-history construction needs eight queries")


def engine(a):
    # Bit positions of a support mask index a fixed universe of words.
    words = [w for r in (a, a + 2) for w in range(64) if w.bit_count() == r]
    lows = (1 << comb(6, a)) - 1
    columns = [sum(1 << i for i, w in enumerate(words) if w >> j & 1) for j in range(6)]

    def easy_one(s):
        low, high = s & lows, s & ~lows
        return not low or not high or any((s & c) in (low, high) for c in columns)

    @cache
    def hard_two(s):
        if not s & lows or not s & ~lows or s.bit_count() < 4:
            return False
        for c in columns:
            p = s & c
            if p and p != s and easy_one(p) and easy_one(s & ~c):
                return False
        return True

    def hard_three(s):
        # Only called on mixed supports.
        for c in columns:
            p = s & c
            if p and p != s and not hard_two(p) and not hard_two(s & ~c):
                return False
        return True

    return words, hard_three


def subsets(bits):
    return [tuple(map(sum, combinations(bits, m))) for m in range(len(bits) + 1)]


def branch_table():
    words, hard_three = engine(1)
    a = subsets([1 << i for i, w in enumerate(words) if w.bit_count() == 3 and w & 1])
    b = subsets([1 << i for i, w in enumerate(words) if w.bit_count() == 3 and not w & 1])
    table = {}
    for low in (0, 1):
        for high in range(11):
            # With extra low singletons, the minimum number of extra highs
            # cannot increase. Eleven means that even all ten do not suffice.
            cap = 11
            options = []
            for w in range(6):
                if not low + w:
                    continue
                low_bits = low | (((1 << w) - 1) << 1)
                old = cap
                while cap and any(hard_three(low_bits | i | j) for i in a[high] for j in b[cap - 1]):
                    cap -= 1
                if cap < old:
                    options.append((w, cap))
            table[low, high] = tuple(options)
    least = {p: min(h + v for (l, h), options in table.items()
                    for w, v in options if l + w <= p) for p in range(1, 7)}
    assert list(least.values()) == [10, 8, 7, 7, 6, 4]
    assert min(p + q for p, q in least.items()) == 10
    print("Six bits, weights one and three. Minimum highs for one to six lows", list(least.values()))
    return table, least


def two_four():
    words, hard_three = engine(2)
    edges = words[:15]
    actions = [tuple(1 << edges.index(sum(1 << order[i] for i in range(6) if w >> i & 1))
                     for w in edges) for order in permutations(range(6))]
    highs = subsets([1 << i for i in range(15, 30)])
    seen = set()
    count = 0
    for p in range(1, 6):
        q = (12 if p <= 4 else 10) - p
        for row in combinations(range(15), p):
            low_bits = sum(1 << i for i in row)
            if low_bits in seen:
                continue
            seen.update(sum(action[i] for i in row) for action in actions)
            count += len(highs[q])
            assert not any(hard_three(low_bits | b) for b in highs[q])
    assert count == 135356
    print("Six bits, weights two and four. Supports excluded", count)


def totals(records, n):
    records = set(records)
    out = {(0,) * len(next(iter(records)))}
    for _ in range(n):
        out = {tuple(x + y for x, y in zip(a, b)) for a in out for b in records}
    return out


def one_records(table, k, p, q):
    # In a seven-bit (2,4) problem a chosen one leaves (1,3) on six
    # positions. Count incidences with the k other chosen ones.
    allowed = {l: [h for h in range(min(q, 10) + 1)
                   if any(w <= p - l and v <= q - h for w, v in table[l, h])] for l in (0, 1)}

    def incidences(n, m):
        values = {0}
        for i in range(n):
            values = {x + h for x in values for h in allowed[int(i < m)]}
        return values

    for m in range(max(0, p + k - 6), min(k, p) + 1):
        outside = incidences(6 - k, p - m)
        for r in incidences(k, m):
            if 3 * q - r not in outside:
                continue
            if k == 2 and r == 2 * q:  # Both positions are common to all highs.
                continue
            yield p, q, m, r


def allocations(t, p, weight):
    capacities = [comb(t, i) * comb(7 - t, weight - i) for i in range(weight + 1)]
    for a in product(*(range(min(c, p) + 1) for c in capacities)):
        if sum(a) == p:
            yield (a, sum(i * v for i, v in enumerate(a)), sum(i * (i - 1) * v for i, v in enumerate(a)))


def direct_check(t, low_counts, high_counts):
    # Independently recheck the surviving allocations by splitting actual
    # supports. Only the low sets are reduced under permutations of the
    # center ones and zeros. All high sets for each representative are tried.
    def families(weight, counts):
        groups = [[] for _ in counts]
        for word in range(128):
            if word.bit_count() == weight:
                groups[(word & ((1 << t) - 1)).bit_count()].append(word)
        for picks in product(*(combinations(g, n) for g, n in zip(groups, counts))):
            yield tuple(sorted(x for part in picks for x in part))

    actions = [tuple(sum(1 << i for i, j in enumerate(a + b) if w >> j & 1) for w in range(128))
               for a in permutations(range(t)) for b in permutations(range(t, 7))]
    seen = set()
    checked = 0
    for low in families(2, low_counts):
        if low in seen:
            continue
        seen.update(tuple(sorted(action[w] for w in low)) for action in actions)
        for high in families(4, high_counts):
            checked += 1
            assert not hard(low + high, 7, 4)
    return checked


def seven_check(table, least):
    zeros = {(p, q) for p in range(2, 14) for q in range(2, 16 - p)
             if p + q >= (13 if min(p, q) <= 4 else 11)}
    trial_counts = []
    direct = 0
    for t in range(8):
        ones = [item for p in range(1, 7) for q in range(1, 16 - p)
                for item in one_records(table, t - 1, p, q)] if t else []
        yz = totals(zeros, 7 - t)
        first = totals(((p, q) for p in range(1, 7) for q in range(least[p], 16 - p)), t)
        trials = 0
        for p in range(1, 15):
            q = 15 - p
            for (low, a, b), (high, c, d) in product(allocations(t, p, 2), allocations(t, q, 4)):
                if (a, c) not in first or (a + (5 - t) * p, c + (3 - t) * q) not in yz:
                    continue
                if min(p, q) <= 4 and a + c + (5 - t) * p + (3 - t) * q < 13 * (7 - t):
                    continue
                trials += 1
                direct += direct_check(t, low, high)
                # The other t-1 children consume at least ten rows each.
                cap = a + c - 10 * (t - 1)
                choices = [row for row in ones if row[0] <= p and row[1] <= q and row[0] + row[1] <= cap]
                assert t and (not choices or (a, c, b, d) not in totals(choices, t))
        trial_counts.append(trials)
    assert trial_counts == [0, 0, 0, 1, 5, 0, 0, 0]
    assert direct == 44231
    print("Seven-bit allocations by center weight", trial_counts, "direct checks", direct)


def five_check(table):
    # For two weak positions try both directions at once. The two
    # inequalities concern the same pair of counts.
    both = min(sum(i) + sum(j) + max(x, w) + max(y, v)
               for i, first in table.items() for j, second in table.items()
               for x, y in first for w, v in second)
    price = {i: sum(i) + 2 * min(x + y for x, y in options) for i, options in table.items()}
    assert both == 11
    assert min(value for (l, h), value in price.items() if not l) == 17
    assert {i: v for i, v in price.items() if v <= 13} == {(1, 10): 11, (1, 6): 13}
    print("Two weak positions cost at least", both, "and a third missing singleton costs at least 17")


def triple_check(table):
    @cache
    def fits(l, h, w, v):
        return any(x <= w and y <= v for x, y in table[l, h])

    def survives(low, b, u, v, w):
        # If the three X questions are made first, a low at i can
        # only conflict with highs omitting the opposite pair.
        if not b:
            active = [n for flag, n in zip(low, v) if flag and n >= 2]
            if len(active) < 2 and 6 not in active:
                return False
        for i, j, k in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
            # The i=1 branch has a single possible low. The high pairs
            # must intersect every three-subset of the remaining six bits.
            lower = max(2, comb(4 - u[j], 2), comb(4 - u[k], 2), 5 - u[j] - u[k])
            if low[i] and v[i] >= lower:
                continue
            # Otherwise i=0 must be hard at depth three. Apply the
            # six-bit table separately with distinguished bits j and k.
            if not fits(low[j], u[i] + v[j], low[k] + b, v[k] + w):
                return False
            if not fits(low[k], u[i] + v[k], low[j] + b, v[j] + w):
                return False
        return True

    trials = 0
    tight = []
    for a in range(4):
        low = (1,) * a + (0,) * (3 - a)
        for b in range(int(not a), 5):
            special = a == 2 and b == 0
            minimum = 107 if not a else 46 if special else 51 + 6 * b
            # Only a violation, or equality in the special case, matters.
            limit = minimum if special else minimum - 1
            for w in range(5):
                base = 5 * a + 20 * (b + w)
                if base > limit:
                    break
                for u in product(range(5), repeat=3):
                    rest = limit - base - 2 * sum(u)
                    if rest < 0:
                        continue
                    for v in product(range(7), repeat=3):
                        if 5 * sum(v) > rest:
                            continue
                        trials += 1
                        if survives(low, b, u, v, w):
                            assert special and 5 * sum(v) == rest
                            tight.append((u, v, w))
    assert trials == 177409
    assert tight == [((2, 2, 4), (2, 2, 0), 0)]
    print("Triple cost cases tested", trials, "special equality cases", tight)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks need assertions enabled.")
    witness()
    data, minima = branch_table()
    two_four()
    seven_check(data, minima)
    five_check(data)
    triple_check(data)
