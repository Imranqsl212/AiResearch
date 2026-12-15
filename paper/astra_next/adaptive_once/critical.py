"""Finite lower bound for the adaptive eight-read problem. Standard library only."""
from collections import Counter
from functools import cache, lru_cache
from itertools import permutations
from math import comb


def universe(n, a):
    return [x for x in range(1 << n) if x.bit_count() in (a, a + 2)]


def bits(mask):
    while mask:
        yield (mask & -mask).bit_length() - 1
        mask &= mask - 1


def columns(words, n):
    return [sum(1 << i for i, x in enumerate(words) if x >> j & 1) for j in range(n)]


def image(mask, mapping):
    return sum(mapping[i] for i in bits(mask))


def six():
    """All critical hole sets for (2, 2), retaining only sizes needed by seven()."""
    one = columns(universe(6, 2), 6)
    full = (1 << 30) - 1
    zero = [full ^ c for c in one]
    pairs = tuple(zip(one, zero))
    reverse = tuple(zip(zero, one))

    def thin(h, cuts):
        # (1, 2), or its complement. If both halves contain holes, only
        # the half with first parameter 1 can be used on the next step.
        if h.bit_count() <= 1:
            return True
        if h.bit_count() > 4:  # checked by the incidence bound at (1, 2)
            return False
        for same, other in cuts:
            if h & same and (h & other).bit_count() > 1:
                return False
        return True

    def visit(h, begin):
        for u, v in pairs:
            if not thin(h & u, pairs) and not thin(h & v, reverse):
                return
        yield h
        for i in range(begin, 30):
            yield from visit(h | (1 << i), i + 1)

    histogram = Counter()
    retained = []
    for holes in visit(0, 0):
        size = holes.bit_count()
        histogram[size] += 1
        if size >= 7:
            retained.append(holes)
    assert max(histogram) == 9 and sum(histogram.values()) == 272697
    print("Six bits, critical hole sets by size", sorted(histogram.items()), flush=True)
    return retained


def seven(holes):
    """Critical supports of size 31 or 32 at (2, 3), center 1110000 in position order."""
    words = universe(7, 2)
    one = columns(words, 7)
    six_words = universe(6, 2)

    def lift(j):
        # Reinsert a fixed zero in position j.
        low = (1 << j) - 1
        mapping = [1 << words.index((x & low) | ((x & ~low) << 1)) for x in six_words]
        return {image(h, mapping) for h in holes}

    # After a permutation within the four zero positions, 6 and 5 have
    # the smallest and second smallest selected supports. They have sizes
    # 21 and at most 22. The other two projections have size at most 23.
    first = [h for h in lift(6) if h.bit_count() == 9]
    second = {}
    for h in lift(5):
        if h.bit_count() >= 8:
            second.setdefault(h & ~one[6], []).append(h)
    third, fourth = lift(4), lift(3)
    remaining = one[5] & one[6]
    endings = {}
    sub = remaining
    while True:
        endings.setdefault(sub.bit_count(), []).append(sub)
        if not sub:
            break
        sub = (sub - 1) & remaining

    def thin(h, b):
        if b == 1:
            return h.bit_count() <= 1
        return all(not h & c or thin(h & ~c, b - 1) for c in one)

    found = set()
    for left in first:
        for right in second.get(left & ~one[5], ()):
            known = left | right
            for size in (31, 32):
                for other in endings.get(56 - size - known.bit_count(), ()):
                    h = known | other
                    if (h & ~one[4]) not in third or (h & ~one[3]) not in fourth:
                        continue
                    if all(thin(h & one[j], 3) for j in range(3)):
                        found.add(((1 << 56) - 1) ^ h)

    supports = set()
    for tail in permutations(range(3, 7)):
        order = (0, 1, 2) + tail
        mapping = [1 << words.index(sum(1 << order[i] for i in bits(x))) for x in words]
        supports.update(image(s, mapping) for s in found)
    counts = Counter(s.bit_count() for s in supports)
    assert counts == {31: 3, 32: 75}
    print("Seven bits, small selected supports", sorted(counts.items()))
    return supports


def eight(supports):
    """Exclude 49 histories for (3, 3) with four chosen ones."""
    words = universe(8, 3)
    center = 15
    selected = [sum(1 << k for k, x in enumerate(words) if not ((x ^ center) >> j & 1))
                for j in range(8)]

    def embed(j):
        # For a zero position, complement the word and put the four original
        # zeros first. Every small child now uses the same seven-bit catalog.
        order = list(range(8)) if j < 4 else [4, 5, 6, 7, 0, 1, 2, 3]
        order.remove(j)
        mapping = []
        for x in universe(7, 2):
            w = (1 << j) | sum(1 << order[k] for k in bits(x))
            mapping.append(1 << words.index(w if j < 4 else w ^ 255))
        return [image(s, mapping) for s in supports]

    def compatible(i, j):
        first, second = embed(i), embed(j)
        for left in first:
            for right in second:
                if (left & selected[j]) == (right & selected[i]):
                    yield left | right

    assert not any(compatible(0, 4))
    count = 0
    for fixed in compatible(0, 1):
        extra = 49 - fixed.bit_count()
        assert any((fixed & col).bit_count() + extra < 31 for col in selected)
        count += 1
    assert count == 1020
    print("Eight bits, all", count, "compatible pairs lack a required child")


def pareto(values):
    best = 10_000
    out = []
    for x, y in sorted(set(values)):
        if y < best:
            best = y
            out.append((x, y))
    return tuple(out)


@cache
def add(left, right):
    return pareto((a + x, b + y) for a, b in left for x, y in right)


@lru_cache(maxsize=10000)
def repeat(front, n):
    if n == 0:
        return ((0, 0),)
    smaller = repeat(front, n - 1)
    return pareto((a + x, b + y) for a, b in front for x, y in smaller)


@cache
def max_hits(n, w, t):
    # Prefix sums of the largest numbers of ones in the t chosen one-positions.
    totals = [0]
    for j in range(min(t, w), max(0, t + w - n) - 1, -1):
        for _ in range(comb(t, j) * comb(n - t, w - j)):
            totals.append(totals[-1] + j)
    return totals


def fits(front, p, q):
    return any(x <= p and y <= q for x, y in front)


@cache
def group(a, b, lo=0, hi=10):
    if min(a, b) < 0:
        return ()
    return pareto(pair for t in range(lo, min(hi, a + b + 2) + 1) for pair in frontier(a, b, t))


def possible(a, b, t, p, q):
    n = a + b + 2
    if a == b == 2 and p + q < 21:
        return False  # six()
    if a == b == 3 and t == 4 and p + q < 50:
        return False  # eight()
    if a == 1 and q < comb(n, 3) - comb(n - t, 3):
        return False
    if b == 1 and p < comb(n, 3) - comb(t, 3):
        return False
    for v in (1, 0):
        count = t if v else n - t
        if not count:
            continue
        c, e = a - v, b - 1 + v
        # If a chosen answer at j flips after fixing i, the original j
        # branch and this new grandchild use disjoint label budgets.
        ones = t - v
        lo = 0 if fits(add(group(a - 1, b), group(c, e - 1)), p, q) else ones
        hi = n - 1 if fits(add(group(a, b - 1), group(c - 1, e)), p, q) else ones
        candidates = tuple((x, y) for x, y in group(c, e, lo, hi) if x <= p and y <= q)
        low, high = max_hits(n, a, t)[p], max_hits(n, a + 2, t)[q]
        if not v:
            low += (n - t - a) * p
            high += (n - t - a - 2) * q
        if not fits(repeat(candidates, count), low, high):
            return False
    return True


@cache
def frontier(a, b, t):
    n = a + b + 2
    if a > b or (a == b and 2 * t > n):
        return pareto((y, x) for x, y in frontier(b, a, n - t))
    if a == 0:
        return ((1, comb(n, 2)),) if t == 0 or n == 2 else ()
    # The tests are monotone in each label budget. Search for the least
    # feasible high count only where the previous minimum can improve.
    hi = comb(n, a + 2)
    out = []
    for p in range(1, comb(n, a) + 1):
        if not possible(a, b, t, p, hi):
            continue
        lo = 1
        while lo < hi:
            mid = (lo + hi) // 2
            if possible(a, b, t, p, mid):
                hi = mid
            else:
                lo = mid + 1
        out.append((p, lo))
        hi = lo - 1
        if hi == 0:
            break
    return tuple(out)


def minimum(a, b, lo=0, hi=10):
    return min(x + y for x, y in group(a, b, lo, hi))


def verify():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    assert minimum(1, 2) >= 11
    holes = six()
    assert minimum(2, 3) >= 31 and minimum(2, 3, 4) >= 33
    small = seven(holes)
    eight(small)
    assert minimum(3, 3) >= 50
    assert minimum(3, 4) >= 69
    for a, b in ((2, 2), (2, 3), (2, 4), (3, 3), (3, 4)):
        print((a, b), "lower bounds by center weight", [minimum(a, b, t, t) for t in range(a + b + 3)])
    # Any smaller counterexample can be padded to 97 without changing
    # its chosen answers. Complementation allows t <= 5.
    assert not any(possible(4, 4, t, p, 97 - p) for t in range(6) for p in range(1, 97))
    print("No 97-row support forces an error at depth 8.")


if __name__ == "__main__":
    verify()
