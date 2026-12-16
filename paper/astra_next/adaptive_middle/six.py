"""Offline finite steps for the adaptive depth-six support threshold."""
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import EDGES, TRIPLES, VERTICES, graphs, hard


def witness():
    center = 31
    words = []
    for x, y in ((0, 5), (5, 0)):
        for i in range(x, x + 5):
            for mask in (0, 3 << y, 12 << y):
                words.append(center ^ (1 << i) ^ mask)
    assert len(set(words)) == 30
    assert Counter(w.bit_count() for w in words) == {4: 15, 6: 15}
    assert hard(words, 10, 6) and not hard(words, 10, 7)
    assert not any(hard(words[:i] + words[i + 1:], 10, 6) for i in range(30))
    print("Balanced 30-history witness passes at depth six, all one-row deletions fail")


def six_bit_children(a, size):
    # A lexicographically minimal representative under coordinate permutations
    # has sorted words within each weight and places ones first (low indices)
    # within positions having identical prefixes.
    def generate(p, rows=(), groups=(tuple(range(6)),)):
        if len(rows) == size:
            if hard(rows, 6, 2):
                yield rows
            return
        weight = a if len(rows) < p else a + 2
        for sizes in product(*(range(len(g) + 1) for g in groups)):
            if sum(sizes) != weight:
                continue
            word = sum(1 << j for g, s in zip(groups, sizes) for j in g[:s])
            if rows and rows[-1].bit_count() == weight and word <= rows[-1]:
                continue
            new = tuple(t for g, s in zip(groups, sizes) for t in (g[:s], g[s:]) if t)
            yield from generate(p, rows + (word,), new)

    for p in range(1, size):
        yield from generate(p)


def seven_check():
    trials = []
    for size in (5, 6):
        for bit in (1, 0):
            other = [w | ((1 - bit) << 6) for w in range(64) if w.bit_count() in (1 + bit, 3 + bit)]
            count = 0
            for child in six_bit_children(2 - bit, size):
                base = tuple(w | (bit << 6) for w in child)
                for outside in combinations(other, 8 - size):
                    assert not hard(base + outside, 7, 3)
                    count += 1
            trials.append(count)
    assert trials == [12180, 10400, 47850, 22750]
    print("Eight-row extensions tested on seven bits", trials)


@cache
def branch(low, high):
    # Distinguish bit zero. Counts at high >= 4 use direct relaxations.
    if high == 4:
        return ((0, 0),) if low else ((1, 2), (3, 1))
    with_bit = [w for w in range(64) if w.bit_count() == 3 and w & 1]
    without_bit = [w for w in range(64) if w.bit_count() == 3 and not w & 1]
    result = []
    for w in range(6):
        # The other five positions are interchangeable until highs are added.
        lows = tuple(1 << j for j in range(1 - low, 1 + w))
        if not lows:
            continue
        for v in range(11):
            if any(a <= w and b <= v for a, b in result):
                break
            if any(hard(lows + first + second, 6, 2)
                   for first in combinations(with_bit, high)
                   for second in combinations(without_bit, v)):
                result.append((w, v))
                break
    return tuple(result)


def branch_check():
    for l in (0, 1):
        for h in range(5):
            choices = branch(l, h)
            assert all(l + w > 2 or h + v >= 4 for w, v in choices)
            print("Six-bit branch", (l, h), "lower alternatives", choices)


@cache
def pair_options(first, second):
    # If i is unprotected, the branch with j=0 must be hard at depth two.
    choices = {(0, 0)}
    for i, j in ((first, second), (second, first)):
        if i[0] and i[1] >= 2:
            continue
        choices = {(max(x, w), max(y, v)) for x, y in choices for w, v in branch(*j)}
    return tuple((x, y) for x, y in choices if all(
        (u, v) == (x, y) or u > x or v > y for u, v in choices))


@cache
def budgets(x):
    result = set()
    for present in combinations_with_replacement(range(5), x):
        for absent in combinations_with_replacement(range(5), 5 - x):
            states = [(1, h) for h in present] + [(0, h) for h in absent]
            singles = sum(present) + sum(absent)
            totals = {(0, 0)}
            for i, j in combinations(states, 2):
                choices = pair_options(i, j)
                totals = {(a + w, b + v) for a, b in totals for w, v in choices
                          if a + b + w + v + singles + x <= 29}
            result.update((singles, low, high) for low, high in totals)
    return result


@cache
def need(x, c, u):
    return min((low for singles, low, high in budgets(x)
                if singles <= u and high <= c - x - u), default=99)


def five_check():
    possible = {(x, c, u) for x in range(6) for c in range(30)
                for u in range(c - x + 1) if need(x, c, u) <= 29 - c}
    minima = [min((c for y, c, u in possible if y == x), default=None) for x in range(6)]
    assert minima == [None, None, 19, 15, 12, 13]
    for x, c, u in possible:
        for z, d, v in possible:
            if c + d == 29:
                assert need(x, c, u) > v or need(z, d, v) > u
    print("Minimum C for x = 0 through 5", minima)


def profile_ok(l, r, h, u, v):
    q = 29 - l - r
    states = []
    for d in range(2, 6):
        for a in range(min(u, 4) + 1):
            for b in range(min(v, 10 - d - a) + 1):
                k = max(0, need(d, d + q - h - a, u - a + b) - l + d)
                if k <= r and d + a + b + k <= 10:
                    states.append((d, a, b, k))
    if not states:
        return False
    targets = (2 * l, u, 2 * v, 3 * r)
    if any(6 * min(s[i] for s in states) > targets[i] for i in range(4)):
        return False
    if any(6 * max(s[i] for s in states) < targets[i] for i in range(3)):
        return False

    @cache
    def cost(n, x, y, z):
        if not n:
            return 0 if x + y + z == 0 else 99
        return min((k + cost(n - 1, x - d, y - a, z - b) for d, a, b, k in states
                    if d <= x and a <= y and b <= z), default=99)

    value = cost(6, *targets[:3])
    cost.cache_clear()
    return value <= targets[3]


def profiles():
    allowed = []
    for h in (0, 1):
        for l in range(6, 16):
            for r in range(0 if h else 4, 30 - l - h):
                for u in range(30 - l - h - r):
                    for v in range(30 - l - h - r - u):
                        w = 29 - l - h - r - u - v
                        if 4 * v + w < 40 - 2 * r:
                            continue
                        if 20 * h + 10 * u + 4 * v + w + 4 * l + r < 140:
                            continue
                        if profile_ok(l, r, h, u, v):
                            assert h == 1 and r <= 1 and l <= 12
                            allowed.append((l, r, u, v, w))
    assert len(allowed) == 46
    print("Remaining profiles by edge count and extra lows",
          sorted(Counter((l, r) for l, r, u, v, w in allowed).items()))
    return allowed


def matching_size(graph, extra, k):
    edges = [e for e in EDGES if not e & k and e not in graph and (e | k) != extra]
    if not edges:
        return 0
    return 2 if any(not e & f for e, f in combinations(edges, 2)) else 1


def final_check(allowed):
    graph_cases = matched_cases = candidates = 0
    for graph in graphs():
        for extra in (None, *TRIPLES):
            l, r = len(graph), int(extra is not None)
            choices = [(u, v, w) for a, b, u, v, w in allowed if (a, b) == (l, r)]
            if not choices:
                continue
            if any(p != extra and not any(e & p == e for e in graph) for p in TRIPLES):
                continue
            graph_cases += 1
            matching = {k: matching_size(graph, extra, k) for k in VERTICES}
            if 4 * sum(matching.values()) > 2 * (28 - l - r):
                continue
            matched_cases += 1
            for u, v, w in choices:
                candidates += 1
                assert w == 0
                totals = {(0, 0)}
                for k in VERTICES:
                    d = sum(bool(e & k) for e in graph)
                    z = int(bool(extra and extra & k))
                    pairs = {(a, b) for a in range(min(4, u) + 1) for b in range(v + 1)
                             if d + z + a + b <= 10 and b >= matching[k] * (4 - a)
                             and need(d, d + 28 - l - r - a, u - a + b) <= l - d + z}
                    totals = {(x + a, y + b) for x, y in totals for a, b in pairs
                              if x + a <= u and y + b <= 2 * v}
                assert (u, 2 * v) not in totals
    assert (graph_cases, matched_cases, candidates) == (401, 10, 11)
    print("Graph cases", graph_cases, "after matching", matched_cases,
          "final profile checks", candidates)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks need assertions enabled.")
    witness()
    seven_check()
    branch_check()
    five_check()
    final_check(profiles())
