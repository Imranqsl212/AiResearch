"""Independent checks for the seven-query bound. No input files or dependencies."""
from functools import cache
from itertools import combinations, product


def require(ok, reason):
    if not ok:
        raise ArithmeticError(reason)


def witness():
    sides = (range(5), range(5, 10))
    rows = set()
    for own, other in (sides, sides[::-1]):
        for i in own:
            base = 31 ^ (1 << i)
            rows.add(base)
            for block in (other[:3], other[3:]):
                rows.update(base ^ (1 << j) ^ (1 << k) for j, k in combinations(block, 2))
    low = sum(1 << x for x in rows if x.bit_count() == 4)
    high = sum(1 << x for x in rows if x.bit_count() == 6)
    require(len(rows) == 50 and low.bit_count() == high.bit_count() == 25, "witness format")
    columns = [sum(1 << x for x in rows if x >> i & 1) for i in range(10)]

    @cache
    def loss(s, d):
        # At cost one also collect every attainable unique mistake.
        a, b = s & low, s & high
        best = min(a.bit_count(), b.bit_count())
        mistakes = 0
        if best == 1:
            mistakes = (a if a.bit_count() == 1 else 0) | (b if b.bit_count() == 1 else 0)
        if d and best:
            for col in columns:
                yes = s & col
                if not yes or yes == s:
                    continue
                left, first = loss(yes, d - 1)
                right, second = loss(s ^ yes, d - 1)
                if left + right < best:
                    best, mistakes = left + right, 0
                    if not best:
                        break
                if left + right == best == 1:
                    mistakes |= first | second
        return best, mistakes

    full = low | high
    curve = [loss(full, d)[0] for d in range(9)]
    require(curve == [25, 18, 13, 8, 5, 3, 2, 1, 0], "witness curve")
    require(loss(full, 7)[1] == full, "deletion test")
    loss.cache_clear()
    print("Witness errors at depths 0 to 8", curve, "all 50 deletions solvable at seven")


def truth_tables(n):
    # Bit h encodes the high set whose incidence mask is h.
    sizes, flags = [1], []
    for i in range(n):
        half = 1 << i
        flags = [m | (m << half) for m in flags] + [((1 << half) - 1) << half]
        sizes = [x | (y << half) for x, y in zip(sizes + [0], [0] + sizes)]
    return sizes, flags


def small(n, weight, expected):
    """Test all high families simultaneously for each fixed low family."""
    lows = [x for x in range(1 << n) if x.bit_count() == weight]
    highs = [x for x in range(1 << n) if x.bit_count() == weight + 2]
    bits = [1 << i for i in range(n)]
    sizes, flags = truth_tables(len(highs))

    @cache
    def surviving_high(asked, ones):
        result = 0
        for row, flag in zip(highs, flags):
            if row & asked == ones:
                result |= flag
        return result

    def hard(low, asked=0, ones=0):
        if not low:
            return 0
        if asked.bit_count() == n - 3:
            return surviving_high(asked, ones)
        result = -1
        for b in bits:
            if not asked & b:
                zero = tuple(x for x in low if not x & b)
                one = tuple(x for x in low if x & b)
                result &= hard(zero, asked | b, ones) | hard(one, asked | b, ones | b)
        return result

    minima = []
    for p in range(1, len(expected) + 1):
        possible = 0
        for low in combinations(lows, p):
            degrees = [sum(bool(x & b) for x in low) for b in bits]
            if degrees == sorted(degrees, reverse=True):
                possible |= hard(low)
        minima.append(next((q for q, m in enumerate(sizes) if m & possible), None))
    if (n, weight) == (6, 1):
        # The seven-bit t=3 child after i=1, with j,k in the first two bits.
        outside = bits[2:]
        fixed = sum(1 << highs.index(3 | b) for b in outside)
        pairs = [1 << highs.index(2 | x | y) for x, y in combinations(outside, 2)]
        for extra in combinations(outside, 2):
            failures = hard((1, 2) + extra)
            for x, y in combinations(pairs, 2):
                require((failures >> (fixed | x | y)) & 1 == 0, "seven-bit child")
        print("All 90 seven-bit t=3 children solvable")
    surviving_high.cache_clear()
    require(minima == expected, (n, weight, minima))
    print("Bits", n, "low weight", weight, "minimum highs by low count", minima)


def triple_costs():
    # Put the r one branches first, followed by the other a-r singletons.
    valid, equality = 0, []
    for a in range(4):
        for r in range(a + 1):
            for b, w in product(range(5), repeat=2):
                if a + b == 0:
                    continue
                for v in product(range(7), repeat=3):
                    if any(x < 2 for x in v[:r]) or (a == 1 and b == 0 and v[0] != 6):
                        continue
                    u = []
                    for i in range(3):
                        need = max([0] + [4 - v[j] for j in range(r) if j != i])
                        if i >= r:
                            p = a + b - (i < a)
                            if p == 0:
                                break
                            need = max(need, 10 - p + (p == 1) - sum(v) + v[i] - w)
                        if need > 4:
                            break
                        u.append(need)
                    else:
                        valid += 1
                        cost = 5 * (a + sum(v)) + 2 * sum(u) + 20 * (b + w)
                        floor = 51 + 6 * b + 17 * (a == 0) - 5 * (a == 2)
                        require(cost >= floor, (a, r, b, w, v, u))
                        if a == 2 and cost == floor:
                            equality.append((r, b, w, v, u))
    require(valid == 56058, "local case count")
    require(equality == [(2, 0, 0, (2, 2, 0), [2, 2, 4])], "local equality")
    print("Local cases", valid, "tight cases with two inside lows", len(equality))


def graphs():
    edges = list(combinations(range(6), 2))
    triples = list(combinations(range(6), 3))
    masks = [sum(1 << edges.index(e) for e in combinations(t, 2)) for t in triples]
    tight = 0
    for g in range(1 << len(edges)):
        counts = [(g & m).bit_count() for m in masks]
        gap = 20 * 51 + 17 * counts.count(3) - 5 * counts.count(1) - 960
        require(gap >= 0, ("graph bound", g))
        if not gap:
            tight += 1
            two, four = set(), set()
            for t, m in zip(triples, masks):
                if (g & m).bit_count() == 1:
                    edge = edges[(g & m).bit_length() - 1]
                    two.update(edge)
                    four.update(set(t) - set(edge))
            require(two & four, ("consistent equality", g))
    require(tight == 750, "graph count")
    print("All 32768 graphs checked, incompatible equalities on", tight)


if __name__ == "__main__":
    witness()
    small(5, 1, [6, 5, 4, 3, 2])
    small(6, 1, [10, 8, 7, 7, 6, 4])
    small(6, 2, [None, 11, 10, 9, 6])
    triple_costs()
    graphs()
