"""Offline finite steps in the depth-five support bound. No external inputs."""
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product


def bits(mask):
    while mask:
        yield mask & -mask
        mask &= mask - 1


def construction():
    # X consists of the first six positions. Each triangle uses three
    # different colors from the remaining four positions Y.
    center = 63
    colors = (64, 128, 256) * 2
    rows = {center}
    for i, color in enumerate(colors):
        rows.add((center ^ (1 << i)) | color)
    for triangle in ((0, 1, 2), (3, 4, 5)):
        for i, j in combinations(triangle, 2):
            low = center ^ (1 << i) ^ (1 << j)
            rows.add(low)
            rows.add(low | (960 ^ colors[i] ^ colors[j]))
    return sorted(rows)


def witness():
    words = construction()
    labels = Counter(w.bit_count() for w in words)
    assert labels == {4: 6, 6: 13}

    @cache
    def errors(support, d):
        low = sum(x.bit_count() == 4 for x in support)
        if d == 0 or low in (0, len(support)):
            return min(low, len(support) - low)
        values = []
        for j in range(10):
            parts = [tuple(w for w in support if w >> j & 1 == v) for v in range(2)]
            if all(parts):
                values.append(sum(errors(p, d - 1) for p in parts))
        return min(values)

    losses = [errors(tuple(words), d) for d in range(7)]
    assert losses == [6, 6, 5, 1, 1, 1, 0]
    print("19-history witness", *words)
    print("Minimum mistakes by depth 0 through 6", losses)


# Six possible positions for the two additions to each high. This test
# concerns a 10-row restriction at depth four, with a center of weight 3.
def graph_check():
    vertices = range(6)
    edges = list(combinations(vertices, 2))
    triples = list(combinations(vertices, 3))

    def generate(start=0, graph=(), degrees=(0,) * 6):
        if len(graph) >= 3:
            yield graph, degrees
        for k in range(start, len(edges)):
            u, v = edges[k]
            if max(degrees[u], degrees[v]) >= 3:
                continue
            next_degrees = list(degrees)
            next_degrees[u] += 1
            next_degrees[v] += 1
            yield from generate(k, graph + (edges[k],), tuple(next_degrees))

    def survives(graph, degree):
        def hits(chosen):
            return all(i in chosen or j in chosen for i, j in graph)

        def easy_last(chosen):
            return (any(degree[x] == 3 for x in chosen)
                    or any(i in chosen and j in chosen for i, j in graph))

        if any(hits(pair) for pair in edges):
            return False
        for triple in triples:
            if not easy_last(triple):
                continue
            if hits(triple):
                return False
            if any(degree[x] == 3 and x not in triple and hits((*triple, x)) for x in vertices):
                return False
        return True

    residual = {g for g, d in generate() if survives(g, d)}
    for graph in residual:
        # A third addition in a high would allow both pair replacements.
        for u, v in set(graph):
            rest = list(graph)
            rest.remove((u, v))
            for z in vertices:
                if z in (u, v):
                    continue
                assert not all(tuple(sorted(rest + [tuple(sorted((a, z)))])) in residual for a in (u, v))

    simple = [g for g in residual if len(set(g)) == len(g)]
    for graph in simple:
        degree = [sum(i in e for e in graph) for i in vertices]
        assert sorted(degree) in ([1] * 6, [1, 1, 2, 2, 2, 2], [2] * 6)
        if len(graph) == 5:
            assert tuple(i for i in vertices if degree[i] == 1) in graph
    assert len(residual) == 280 and len(simple) == 130
    print("Six-position graphs", len(residual), "survive,", len(simple), "simple")


def hard(words, n, depth):
    # A direct Boolean recursion. The labels are the two distinct weights
    # of the input. Restricting to constant columns is unnecessary.
    whole = (1 << len(words)) - 1
    low_weight = min(w.bit_count() for w in words)
    low = sum(1 << i for i, w in enumerate(words) if w.bit_count() == low_weight)
    columns = [sum(1 << i for i, w in enumerate(words) if w >> j & 1) for j in range(n)]

    def test(s, d):
        if not s & low or not s & ~low or s.bit_count() < d + 2:
            return False
        if not d:
            return True
        if d == 1:
            return all((s & c) not in (s & low, s & ~low) for c in columns)
        for c in columns:
            left, right = s & c, s & ~c
            if left and right and not test(left, d - 1) and not test(right, d - 1):
                return False
        return True

    return test(whole, depth)


def triple_check():
    # One fixed bit has two or three ones against five zeros.
    # On the zero side, generate all ordered lists with the low rows first.
    # Columns having identical prefixes can be permuted at the next step.
    def generate(p, words=(), groups=(tuple(range(7)),)):
        if len(words) == 5:
            yield words
            return
        weight = 2 if len(words) < p else 4
        for sizes in product(*(range(len(g) + 1) for g in groups)):
            if sum(sizes) != weight:
                continue
            new = sum(1 << j for g, s in zip(groups, sizes) for j in g[:s])
            if new in words:
                continue
            split = tuple(t for g, s in zip(groups, sizes) for t in (g[:s], g[s:]) if t)
            yield from generate(p, words + (new,), split)

    def signature(words, p):
        return min(tuple(sorted(sum((v >> j & 1) << k for k, v in enumerate(a + b)) for j in range(7)))
                   for a in permutations(words[:p]) for b in permutations(words[p:]))

    shapes = {}
    for p in range(1, 5):
        for base in generate(p):
            if hard(base, 7, 2):
                shapes[signature(base, p)] = base
    assert len(shapes) == 4
    other = [128 | w for w in range(128) if w.bit_count() in (1, 3)]
    for r in (2, 3):
        # Normalize a common S under permutations of seven coordinates.
        # Keep *all* images of each C attached to the selected S.
        representative = {}
        eligible = []
        for base in shapes.values():
            for extra in combinations(other, r):
                if hard(base + extra, 8, 3):
                    s = tuple(w ^ 128 for w in extra)
                    chosen = representative.setdefault(signature(s, r), s)
                    eligible.append((s, chosen, base))

        pool = {s: set() for s in representative.values()}
        for order in permutations(range(7)):
            image = [sum(1 << order[i] for i in range(7) if w >> i & 1) for w in range(128)]
            for s, chosen, base in eligible:
                if tuple(sorted(image[x] for x in s)) == chosen:
                    pool[chosen].add(tuple(sorted(image[x] for x in base)))

        pairs = viable = triples = 0
        for s, choices in pool.items():
            ok = set()
            for left, right in combinations_with_replacement(sorted(choices), 2):
                pairs += 1
                words = ([w | 384 for w in s] + [w | 128 for w in left]
                         + [w | 256 for w in right])
                if hard(words, 9, 4):
                    viable += 1
                    ok.add((left, right))
            if r == 2:
                assert not ok
                continue
            for triple in combinations_with_replacement(sorted(choices), 3):
                if all(pair in ok for pair in combinations(triple, 2)):
                    triples += 1
                    root = ([w | 896 for w in s]
                            + [w | flag for c, flag in zip(triple, (384, 640, 768)) for w in c])
                    assert any(8 <= sum(w >> j & 1 for w in root) <= 10 for j in range(10))
                    assert not hard(root, 10, 5)
        print("Triple size", r, "extensions", len(eligible), "orbits", len(pool),
              "pairs", pairs, "viable", viable, "triples", triples)
        assert (len(eligible), len(pool)) == ((4, 4) if r == 2 else (173, 20))
        assert (pairs, viable, triples) == ((53, 0, 0) if r == 2 else (728, 4, 1))


# Five of the center's ones. A singleton or pair indexes the precise
# set of omissions inside these five. Each state is (low, high) for a
# singleton, truncated as described in the proof.
def pair_options(a, b):
    protected = [h for l, h in (a, b) if l and h]
    if len(protected) == 2 or protected == [2]:
        return [(0, 0)]
    if protected:
        return [(2, 0), (0, 1)]
    if a[1] and b[1]:
        return [(1, 1)]
    return [(3, 1), (1, 2)]


@cache
def budgets(x):
    result = set()
    for present in combinations_with_replacement(range(3), x):
        for absent in combinations_with_replacement(range(2), 5 - x):
            states = [(1, h) for h in present] + [(0, h) for h in absent]
            totals = {(0, 0)}
            for first, second in combinations(states, 2):
                choices = pair_options(first, second)
                totals = {(l + a, h + b) for l, h in totals for a, b in choices}
            min_u = sum(present) + sum(absent)
            result.update((min_u, l, h) for l, h in totals)
    return result


@cache
def need(x, c, u):
    # u highs have a single omission, at most c-x-u have two.
    return min((l for singles, l, h in budgets(x)
                if singles <= u and h <= c - x - u), default=99)


def five_check():
    possible = {(x, c, u) for x in range(6) for c in range(19)
                for u in range(c - x + 1) if need(x, c, u) <= 18 - c}
    minima = [min((c for y, c, u in possible if y == x), default=None) for x in range(6)]
    print("Minimum C for x = 0 through 5", minima)
    assert minima == [None, None, 9, 9, 8, 9]
    # With five ones, use the same conditions after complementation.
    for x, c, u in possible:
        for z, d, v in possible:
            if c + d == 18:
                assert need(x, c, u) > v or need(z, d, v) > u


def profile_ok(l, r, h, u, v):
    q = 18 - l - r
    states = []
    for x in range(6):
        for y in range(min(4, u) + 1):
            for j in range(min(7 - x - y, v) + 1):
                # x is degree, y and j are high incidences at this
                # position among one- and two-omission highs on X.
                c = x + q - h - y
                k = max(0, need(x, c, u - y + j) - l + x)
                if k <= r and k + x + y + j <= 7:
                    states.append((x, y, j, k))
    if not states:
        return False
    targets = (2 * l, u, 2 * v, 3 * r)
    if any(6 * min(s[i] for s in states) > targets[i] for i in range(4)):
        return False
    if any(6 * max(s[i] for s in states) < targets[i] for i in range(3)):
        return False

    @cache
    def cost(n, x, y, j):
        if not n:
            return 0 if x + y + j == 0 else 99
        return min((k + cost(n - 1, x - a, y - b, j - c) for a, b, c, k in states
                    if a <= x and b <= y and c <= j), default=99)

    value = cost(6, *targets[:3])
    cost.cache_clear()
    return value <= targets[3]


def profile_check():
    for h in (0, 1):
        counts = Counter()
        for l in range(16):
            for r in range(19 - l - h):
                for u in range(19 - l - h - r):
                    for v in range(19 - l - h - r - u):
                        if profile_ok(l, r, h, u, v):
                            counts[r] += 1
                            assert 6 <= l <= 13
        print("Six ones, h =", h, "surviving counts by r", sorted(counts.items()))
        assert counts == ({0: 59, 1: 4} if h else {0: 188, 1: 91, 2: 21})


# h = 1. Work with subsets of X encoded by six-bit masks.
VERTICES = tuple(1 << i for i in range(6))
EDGES = tuple(map(sum, combinations(VERTICES, 2)))
TRIPLES = tuple(map(sum, combinations(VERTICES, 3)))


def graphs():
    # Include one graph per orbit. The degree lower bound comes from x >= 2.
    actions = [tuple(order[i] | order[j] for i, j in combinations(range(6), 2))
               for order in permutations(VERTICES)]
    seen = set()
    for l in range(6, 14):
        for indices in combinations(range(15), l):
            graph = frozenset(EDGES[i] for i in indices)
            if graph in seen:
                continue
            if any(sum(bool(e & i) for e in graph) < 2 for i in VERTICES):
                continue
            seen.update(frozenset(order[i] for i in indices) for order in actions)
            yield graph


def constraints(graph, extra):
    for p in TRIPLES:
        missing = [i for i in bits(p) if p ^ i not in graph]
        lows = 3 - len(missing) + int(p == extra)
        if not lows:
            yield 1, ()
            return
        options = [w for w in (*VERTICES, *EDGES, p) if w & p == w]
        for i, j in combinations(missing, 2):
            yield 1, (i | j, p)
        for i in missing:
            yield 2 - int(p == extra), tuple(w for w in options if w & i)
        yield (2 if lows <= 2 else 1), tuple(options)


def cover_possible(graph, extra):
    rules = sorted(constraints(graph, extra), key=lambda rule: (len(rule[1]), -rule[0]))
    demand = [n for n, options in rules]
    affects = {w: [k for k, (_, options) in enumerate(rules) if w in options]
               for w in (*VERTICES, *EDGES, *TRIPLES)}

    def visit(left):
        for k, (_, options) in enumerate(rules):
            if demand[k] > 0:
                if not left:
                    return False
                # Every extension must supply some allowed mask to this rule.
                for w in options:
                    for j in affects[w]:
                        demand[j] -= 1
                    if visit(left - 1):
                        return True
                    for j in affects[w]:
                        demand[j] += 1
                return False
        return True

    return visit(17 - len(graph) - int(extra is not None))


def cover_check():
    n = 0
    for graph in graphs():
        n += 1
        for extra in (None, *TRIPLES):
            assert not cover_possible(graph, extra)
    assert n == 60
    print("Six-vertex graphs", n, "choices with or without extra low", 21 * n)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks need assertions enabled.")
    witness()
    graph_check()
    triple_check()
    five_check()
    profile_check()
    cover_check()
