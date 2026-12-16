"""Independent checks of 18-history exclusion and a 19-history witness.

Run with Python 3.10+. This script reads no data and uses no other checker.
"""
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb


def require(ok, why):
    if not ok:
        raise ArithmeticError(why)


def columns(rows):
    return [sum(1 << i for i, x in enumerate(rows) if x >> j & 1)
            for j in range(max(rows).bit_length())]


def low_mask(rows, weight):
    require(len(rows) == len(set(rows)), "repeated word")
    require(all(x.bit_count() in (weight, weight+2) for x in rows), "wrong weight")
    return sum(1 << i for i, x in enumerate(rows) if x.bit_count() == weight)


def witness(colors):
    small, large = [], [63]
    for i, c in enumerate(colors):
        large.append(63 ^ (1 << i) ^ (64 << c))
    for base in (0, 3):
        for i, j in combinations(range(base, base + 3), 2):
            w = 63 ^ (1 << i) ^ (1 << j)
            small.append(w)
            large.append(w | (960 ^ (64 << colors[i]) ^ (64 << colors[j])))
    return small + large


def risks(rows):
    cols, low = columns(rows), low_mask(rows, 4)

    @cache
    def opt(s, depth):
        errors = min((s & low).bit_count(), (s & ~low).bit_count())
        if depth and errors:
            for c in cols:
                part = s & c
                if part and part != s:
                    errors = min(errors, opt(part, depth-1) + opt(s ^ part, depth-1))
                    if not errors:
                        break
        return errors
    result = tuple(opt((1 << len(rows))-1, d) for d in range(7))
    opt.cache_clear()
    return result


def hard(rows, weight, depth):
    """Can every candidate first query be defeated?"""
    cols, low = columns(rows), low_mask(rows, weight)

    def fits(s, d):
        left = s & low
        if not left or left == s or s.bit_count() <= d+1:
            return True
        if d == 0:
            return False
        if d == 1:
            return any((s & c) in (left, s ^ left) for c in cols)
        for c in cols:
            a = s & c
            if a and a != s and fits(a, d-1) and fits(s ^ a, d-1):
                return True
        return False

    return not fits((1 << len(rows))-1, depth)


def words(*weights):
    return tuple(w for w in range(128) if w.bit_count() in weights)


def orbit(rows):
    for p in permutations(range(7)):
        yield tuple(sorted(sum(1 << p[j] for j in range(7) if x >> j & 1) for x in rows))


def branches():
    """Fix the positions of one low-high pair, then try all other three rows."""
    labeled = set()
    count = 0
    for high in (15, 29, 60):  # intersection with the low 3 has size 2, 1, 0
        for rest in combinations([w for w in words(2, 4) if w not in (3, high)], 3):
            rows = tuple(sorted((3, high, *rest)))
            if rows not in labeled and hard(rows, 2, 2):
                count += 1
                labeled.update(orbit(rows))
    return count, labeled


def representatives(n):
    unseen = set(combinations(words(1, 3), n))
    while unseen:
        sample = min(unseen)
        unseen.difference_update(orbit(sample))
        yield sample


def join(s, *parts):
    ones = (1 << len(parts))-1
    rows = [w | (ones << 7) for w in s]
    for i, part in enumerate(parts):
        rows.extend(w | ((ones ^ (1 << i)) << 7) for w in part)
    return rows


def triples():
    count, labeled = branches()
    require((count, len(labeled)) == (4, 1470), "five-row catalogue")
    print("Five-row sets", count, "shapes,", len(labeled), "labeled")
    for n in (2, 3):
        stats = Counter()
        for s in representatives(n):
            stats["orbits"] += 1
            choices = sorted(c for c in labeled if hard(join(s, c), 2, 3))
            if not choices:
                continue
            stats["retained"] += 1
            stats["extensions"] += len(choices)
            pairs = set()
            for c, d in combinations_with_replacement(choices, 2):
                stats["pairs"] += 1
                if hard(join(s, c, d), 3, 4):
                    require(n == 3, "a hard pair survives at size two")
                    stats["hard_pairs"] += 1
                    pairs.add((c, d))
            for parts in combinations_with_replacement(choices, 3):
                if all(pair in pairs for pair in combinations(parts, 2)):
                    stats["triples"] += 1
                    rows = join(s, *parts)
                    require(any(c.bit_count() == 9 for c in columns(rows)), "no balanced split")
                    require(not hard(rows, 4, 5), "counterexample to triple restriction")
        print("S size", n, dict(stats))
        require((stats["orbits"], stats["retained"], stats["extensions"]) ==
                {2: (6, 4, 14), 3: (22, 20, 130)}[n], "alignment tally")
        require(stats["pairs"] == {2: 53, 3: 728}[n] and
                stats["hard_pairs"] == {2: 0, 3: 4}[n] and
                stats["triples"] == n - 2, "triple tally")


def lower(x, c, u):
    """Grouped singleton types give a closed lower bound on pair lows."""
    best = 100
    for a in range(x+1):
        for b in range(x-a+1):
            g = 5 - a - b
            compulsory = comb(g, 2)
            spare = c - x - u - compulsory
            if spare < 0 or u < a + 2*b:
                continue
            p = min(5-x, u-a-2*b)
            expensive = g*a + compulsory - comb(p, 2)
            best = min(best, compulsory + 2*max(0, expensive - spare))
    return best


def five_positions():
    passed = [(x, c, u, lower(x, c, u)) for x, c, u in product(range(6), range(19), range(19))
              if lower(x, c, u) <= 18-c]
    least = [min((c for d, c, u, v in passed if d == x), default=None) for x in range(6)]
    require(least == [None, None, 9, 9, 8, 9], "five-position minima")
    for x, c, u, v in passed:
        for y, e, w, z in passed:
            require(c+e != 18 or w < v or u < z, "compatible complementary counts")
    require(len(passed) == 220, "five-position tally")
    print("Five-position entries", len(passed), "least C", least)
    return passed


def doubled_price(edges):
    """Lower bound twice the number of singleton and pair masks after replacement."""
    adj = [set() for _ in range(6)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    lower_sum = 0
    for i in range(6):
        forced = {j for j in range(6) if i != j and adj[i] & adj[j]}
        available = [set(e) for e in edges if i not in e] + [set()]
        match = max((len((u | v) - forced) for u, v in combinations(available, 2)
                     if not u & v), default=0)
        lower_sum += len(forced) + match
    return lower_sum


def six_positions(passed):
    @cache
    def need(d, H):
        return min((v for x, c, u, v in passed if d == x and c <= d+H), default=100)

    # No center high. Allow every degree sequence, even nongraphical ones.
    survived = 0
    for ds in combinations_with_replacement(range(2, 6), 6):
        if sum(ds) % 2:
            continue
        low = sum(ds)//2
        for r in range(4, 19-low):
            H = 18-low-r
            if any(need(d, H) == 100 for d in ds):
                continue
            survived += 1
            require(sum(max(0, need(d, H)-low+d) for d in ds) > 3*r, "center absent")
    require(survived == 4, "absent-center tally")
    print("Absent center", survived, "degree profiles before counting outside lows, zero after")

    # A center high. No symmetry reductions or branching over purchased masks.
    edges = list(combinations(range(6), 2))
    triples = list(combinations(range(6), 3))
    margins = Counter()
    screened = 0
    for mask in range(1 << 15):
        graph = [e for j, e in enumerate(edges) if mask >> j & 1]
        ds = [5-sum(i in edge for edge in graph) for i in range(6)]
        if min(ds) < 2:
            continue
        screened += 1
        triangles = sum(all(e in graph for e in combinations(p, 2)) for p in triples)
        H = 2 + len(graph) - triangles
        if any(need(d, H) == 100 for d in ds):
            continue
        gap = doubled_price(graph) - 2*(2 + len(graph) + triangles)
        require(gap > 0, f"matching bound inconclusive on {graph}")
        margins[gap] += 1
    print("Present center", screened, "labeled graphs,", sum(margins.values()),
          "reach the bound, doubled gaps", dict(sorted(margins.items())))
    require((screened, sum(margins.values()), min(margins)) == (12068, 9422, 2),
            "matching bound tally")
    require(doubled_price(list(product(range(3), range(3, 6)))) == 24, "witness tightness")


def main():
    for shared in (True, False):
        paths = [risks(witness((0, 1, 2, *p))) for p in permutations(range(4), 3)
                 if (3 not in p) == shared]
        expected = (6, 6, 5, 1 if shared else 2, 1, 1, 0)
        require(paths and set(paths) == {expected}, "witness")
        print("Same palette" if shared else "Different palettes", len(paths), expected)
    triples()
    six_positions(five_positions())


if __name__ == "__main__":
    main()
