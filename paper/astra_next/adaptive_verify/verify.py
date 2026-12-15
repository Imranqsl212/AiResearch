"""An independent finite proof for adaptive eight-read classification. Python >=3.10."""
from collections import Counter, defaultdict
from functools import cache
from itertools import accumulate, combinations, product
from math import comb


class Layer:
    """A row is an n-bit word. A support is a bit mask indexing sorted rows."""

    def __init__(self, n, a):
        self.rows = [x for x in range(1 << n) if x.bit_count() in (a, a + 2)]
        self.full = (1 << len(self.rows)) - 1
        self.low = sum(1 << k for k, x in enumerate(self.rows) if x.bit_count() == a)
        self.one = [sum(1 << k for k, x in enumerate(self.rows) if x >> j & 1)
                    for j in range(n)]

    def column(self, j, v):
        return self.one[j] if v else self.full ^ self.one[j]

    def losses(self):
        """Minimum errors and, when one, all attainable sole-error row indices."""
        @cache
        def visit(s, depth):
            lo, hi = s & self.low, s & ~self.low
            if not lo or not hi:
                return 0, 0
            if not depth:
                sole = (lo if lo.bit_count() == 1 else 0) | (hi if hi.bit_count() == 1 else 0)
                return min(lo.bit_count(), hi.bit_count()), sole
            best, sole = s.bit_count(), 0
            for col in self.one:
                x = s & col
                if x == 0 or x == s:
                    continue
                a, u = visit(x, depth - 1)
                b, v = visit(s ^ x, depth - 1)
                if a + b == 0:
                    return 0, 0
                best = min(best, a + b)
                if a + b == 1:
                    sole |= u | v
            return best, sole
        return visit


def witness():
    game = Layer(10, 4)
    center, first_a, first_b = 0b11111, 1, 1 << 5
    s = 0
    for k, x in enumerate(game.rows):
        deleted = center & ~x
        added = x & ~center
        changes = (deleted | added).bit_count()
        if changes == 1 or (changes == 3 and (deleted != first_a or added & first_b)
                            and (added != first_b or deleted & first_a)):
            s |= 1 << k
    loss = game.losses()
    assert (s.bit_count(), (s & game.low).bit_count()) == (98, 49)
    assert loss(s, 8) == (1, s)
    assert loss(s, 9) == (0, 0)
    print("Witness: 49 + 49 rows, minimum errors 1 at eight reads, 0 at nine.")
    print("Each of the 98 rows can be the sole error.")


def indices(mask):
    return [i for i in range(mask.bit_length()) if mask >> i & 1]


def lift(s, positions):
    # Inserting a constant bit preserves the numerical order of the words.
    return sum(1 << positions[i] for i in indices(s))


def join(left, right, a, b):
    """Union of two proposed restrictions to a and b, with exact overlap."""
    table = defaultdict(list)
    for y in right:
        table[y & a].append(y)
    for x in left:
        for y in table.get(x & b, ()):
            yield x | y


def six():
    game = Layer(6, 2)
    children = {}
    for v in (0, 1):
        child = Layer(5, 2 - v)
        loss = child.losses()
        good = [s for s in range(child.full + 1) if loss(s, 3)[0]]
        assert len(good) == 146 and min(s.bit_count() for s in good) == 11
        for i in range(6):
            places = indices(game.column(i, v))
            children[i, v] = {lift(s, places) for s in good}
        loss.cache_clear()

    hist, small = Counter(), set()
    for u, v in product((0, 1), repeat=2):
        a, b = game.column(0, u), game.column(1, v)
        free = indices(game.full ^ (a | b))
        tails = [lift(s, free) for s in range(1 << len(free))]
        for base in join(children[0, u], children[1, v], a, b):
            for tail in tails:
                s = base | tail
                # When both answers work, count this support in the 1 case.
                if not u and (s & game.one[0]) in children[0, 1]:
                    continue
                if not v and (s & game.one[1]) in children[1, 1]:
                    continue
                if all((s & game.one[i]) in children[i, 1] or
                       (s & ~game.one[i]) in children[i, 0] for i in range(2, 6)):
                    hist[s.bit_count()] += 1
                    if s.bit_count() <= 23:
                        small.add(s)
    assert min(hist) == 21 and sum(hist.values()) == 272697
    assert len(small) == 25740 and hist[21] == 150
    print("Six-bit critical supports by size", sorted(hist.items()))
    return small


def top_incidence(branches, game, size):
    values = [sum(col >> i & 1 for col in branches) for i in range(len(game.rows))]
    return sum(sorted(values, reverse=True)[:size])


def seven(six_rows):
    game = Layer(7, 2)
    zeros = [game.column(i, 0) for i in range(3, 7)]
    assert top_incidence(zeros, game, 32) == 86 < 21 + 3 * 22
    catalog, tiny = [], []
    for z in zeros:
        places = indices(z)
        catalog.append({lift(s, places) for s in six_rows})
        tiny.append({s for s in catalog[-1] if s.bit_count() == 21})

    loss = game.losses()
    pairs = filled = passed = 0
    result = set()
    # Four sizes >=21 with sum <=86 imply at least TWO equal to 21.
    for i, j in combinations(range(4), 2):
        other = set(range(4)) - {i, j}
        free = indices(game.full ^ (zeros[i] | zeros[j]))
        assert len(free) == 11
        for base in join(tiny[i], tiny[j], zeros[i], zeros[j]):
            pairs += 1
            for size in (31, 32):
                need = size - base.bit_count()
                if need < 0:
                    continue
                for more in combinations(free, need):
                    filled += 1
                    s = base | sum(1 << k for k in more)
                    if all((s & zeros[k]) in catalog[k] for k in other):
                        passed += 1
                        if all(loss(s & m, 4)[0] for m in game.one[:3]):
                            result.add(s)
    assert (pairs, filled, passed) == (1740, 91890, 360)
    assert Counter(s.bit_count() for s in result) == {31: 3, 32: 75}
    for s in result:
        assert all(loss(s & m, 4)[0] for m in game.one[:3] + zeros)
    print("Seven bits: 1,740 joins, 91,890 completions, 360 pass the four zero tests.")
    print("Seven-bit center 1110000: 3 critical supports of size 31 and 75 of size 32.")
    return result


def eight(seven_rows):
    game = Layer(8, 3)
    chosen = [game.column(i, i < 4) for i in range(8)]
    assert top_incidence(chosen, game, 49) == 261 < 31 + 7 * 33
    children = []
    loss = game.losses()
    for i in range(8):
        # For a chosen zero, complement and reorder so the other zeros come first.
        order = sorted((j for j in range(8) if j != i), key=lambda j: (j < 4) != (i < 4))
        positions = []
        for x in Layer(7, 2).rows:
            y = (1 << i) | lift(x, order)
            positions.append(game.rows.index(y if i < 4 else y ^ 255))
        assert set(positions) == set(indices(chosen[i]))
        children.append({lift(s, positions) for s in seven_rows})
        assert len(children[-1]) == 78
        assert all(loss(s & m, 4)[0] for s in children[-1] for j, m in enumerate(chosen) if i != j)
        loss.cache_clear()

    over = Counter()
    for i, j in combinations(range(8), 2):
        count = 0
        for union in join(children[i], children[j], chosen[i], chosen[j]):
            count += 1
            misses = max((union & ~m).bit_count() for m in chosen)
            assert misses > 49 - 31
            over[misses] += 1
        assert count == (1020 if (i < 4) == (j < 4) else 0)
    print("Eight bits: compatible pairs by maximum unselected size", sorted(over.items()))
    assert min(over) == 19
    return 50


# Each coefficient pair gives one separate necessary inequality.
WEIGHTS = ((1, 1), (1, 0), (0, 1), (1, 2), (2, 1), (1, 3), (3, 1),
           (1, 4), (4, 1), (2, 3), (3, 2))


@cache
def hits(n, t, w, v):
    # Full enumeration of the layer, including all zero contributions.
    columns = range(t) if v else range(t, n)
    scores = [sum((x >> j & 1) == v for j in columns)
              for x in range(1 << n) if x.bit_count() == w]
    return tuple(accumulate(sorted(scores, reverse=True), initial=0))


def bounds(six_min, eight_min=0):
    """A separate scalar relaxation. No recursive center restrictions or convolutions."""
    @cache
    def costs(a, b, low_cap, high_cap):
        pairs = {pair for t in range(a + b + 3) for pair in passing(a, b, t)
                 if pair[0] <= low_cap and pair[1] <= high_cap}
        return tuple(min(x * p + y * q for p, q in pairs) for x, y in WEIGHTS) if pairs else ()

    @cache
    def passing(a, b, t):
        n = a + b + 2
        if n == 2:
            return ((1, 1),)
        if a == 0:
            return ((1, comb(n, 2)),) if t == 0 else ()
        if b == 0:
            return ((comb(n, 2), 1),) if t == n else ()

        floor = 0
        if (a, b) == (2, 2):
            floor = six_min
        if (a, b, t) == (3, 3, 4):
            floor = eight_min
        first_low = comb(n, 3) - comb(t, 3) if b == 1 else 1
        first_high = comb(n, 3) - comb(n - t, 3) if a == 1 else 1
        # A local disjointness lemma for the seven-bit restriction.
        if (a, b) == (2, 3) and t >= 4:
            first_high = 16
        if (a, b) == (3, 2) and t <= 3:
            first_low = 16

        groups = []
        for v, r in ((1, t), (0, n - t)):
            if r:
                groups.append((r, a - v, b + v - 1, hits(n, t, a, v), hits(n, t, a + 2, v)))
        out = []
        for p in range(max(1, first_low), comb(n, a) + 1):
            for q in range(max(1, first_high, floor - p), comb(n, b) + 1):
                if n == 10 and p + q not in (97, 98):
                    continue
                for r, c, e, low, high in groups:
                    # Dropping the individual parent cap at larger n only relaxes the test.
                    need = costs(c, e, p, q) if n <= 7 else costs(c, e, 1 << n, 1 << n)
                    if not need or any(x * low[p] + y * high[q] < r * z
                                       for (x, y), z in zip(WEIGHTS, need)):
                        break
                else:
                    out.append((p, q))
        return tuple(out)
    return passing


def minima(passing, a, b):
    return [min(p + q for p, q in passing(a, b, t)) for t in range(a + b + 3)]


def check_small():
    """Check terminal cases, selected centers and scalar tests against direct trees."""
    passing = bounds(0)
    total = 0
    for n in range(2, 6):
        for a in range(n - 1):
            b = n - a - 2
            game = Layer(n, a)
            loss = game.losses()
            total += game.full + 1
            for s in range(game.full + 1):
                error, sole = loss(s, n - 2)
                if a == 0 or b == 0:
                    assert bool(error) == (s == game.full)
                if n <= 4 and error == 1:
                    removed = sum(1 << i for i in indices(s) if not loss(s ^ (1 << i), n - 2)[0])
                    assert sole == removed
                if not error:
                    continue
                lo, hi = 0, n
                if n > 2:
                    for m in game.one:
                        zero = bool(loss(s & ~m, n - 3)[0])
                        one = bool(loss(s & m, n - 3)[0])
                        assert zero or one
                        lo += not zero
                        hi -= not one
                pair = ((s & game.low).bit_count(), (s & ~game.low).bit_count())
                for t in range(lo, hi + 1):
                    assert pair in passing(a, b, t)
            loss.cache_clear()

    # Compute exact maxima over subsets, without sorting individual contributions.
    for n in range(2, 6):
        for w in range(n + 1):
            words = [x for x in range(1 << n) if x.bit_count() == w]
            for t, v in product(range(n + 1), (0, 1)):
                mask = (1 << t) - 1 if v else (1 << n) - (1 << t)
                scores = [((x if v else ~x) & mask).bit_count() for x in words]
                brute = tuple(max(map(sum, combinations(scores, j))) for j in range(len(scores) + 1))
                assert hits(n, t, w, v) == brute
    print("Terminal and small-game checks passed on", total, "supports.")


def final_score(passing):
    for a, b, x, y in ((3, 4, 3, 2), (4, 3, 2, 3)):
        values = [min(x * p + y * q for p, q in passing(a, b, t)) for t in range(10)]
        print((a, b), "weighted lower bounds", values)
        assert min(values) == 170
    rows = Layer(10, 4).rows
    top = []
    for t in range(11):
        center = (1 << t) - 1
        scores = []
        for word in rows:
            ones = (center & word).bit_count()
            zeros = 10 - (center | word).bit_count()
            scores.append(3 * ones + 2 * zeros if word.bit_count() == 4 else 2 * ones + 3 * zeros)
        scores.sort(reverse=True)
        top.append(sum(scores[:97]))
        assert (sum(scores[:98]) >= 1700) == (t == 5)
    assert max(top) == 1699
    print("Largest weighted sums for 97 rows", top)


def check():
    if not __debug__:
        raise RuntimeError("Run without -O or -OO to enable the proof checks.")
    check_small()
    witness()
    six_rows = six()
    floor6 = min(s.bit_count() for s in six_rows)
    early = bounds(floor6)
    lower = minima(early, 2, 3)
    print("Seven-bit lower bounds by center weight", lower)
    assert min(lower) >= 31 and min(lower[4:]) >= 33
    floor8 = eight(seven(six_rows))
    assert floor8 == 50
    passing = bounds(floor6, floor8)
    for a, b in ((2, 2), (2, 3), (2, 4), (3, 3), (3, 4)):
        print((a, b), "scalar lower bounds", minima(passing, a, b))
    final_score(passing)
    ok = [(t, p, q) for t in range(11) for p, q in passing(4, 4, t)]
    print("Surviving (center weight, low, high) among sizes 97 and 98", ok)
    assert not any(p + q == 97 for t, p, q in ok)
    assert ok == [(5, p, 98 - p) for p in range(43, 56)]
    print("Exact minimum at eight reads: 98 distinct histories.")


if __name__ == "__main__":
    check()
