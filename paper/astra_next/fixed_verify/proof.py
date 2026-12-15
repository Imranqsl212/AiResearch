"""Independent finite checks for the 180-history exclusion and 210 witness.

Only the Python standard library. No imports from the original proof.
"""
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product


def check(test, detail):
    if not test:
        raise ValueError(detail)


def bits(x):
    while x:
        yield x & -x
        x &= x - 1


def sets(x, n):
    return [sum(t) for t in combinations(bits(x), n)]


# Points are powers of two, families of points use their bitwise union.
# X is the ten-point universe and B is the distinguished double block.
X = (1 << 10) - 1
B = (1 << 4) - 1
C = X ^ B
P = list(bits(C))
T = sets(C, 3)
E = sets(C, 2)
F = sets(X, 4)
R = sets(X, 3)
M = {t: 1 << j for j, t in enumerate(T)}
I = {x: sum(M[t] for t in T if t & x) for x in P}


def projections():
    # For each low word, keep the majority-error cells and actually list
    # all high words sharing the same observed bits. The reverse follows
    # by complementing the entire observation.
    conflicts = {}
    for low in F:
        needs = []
        for omit in R:
            read = X ^ omit
            visible = low & read
            if visible.bit_count() < 4:
                continue
            rivals = [b for b in F if (X ^ b) & read == visible]
            check(len(rivals) == 3, "projection multiplicity")
            needs.append(tuple(rivals))
        check(len(needs) == 20, "majority loss")
        conflicts[low] = needs
    return conflicts


def witness():
    support = [i for i in range(1024) if i & 1 and i.bit_count() in (4, 6)]
    losses = Counter()
    for omit in R:
        cells = Counter((h & (X ^ omit), h.bit_count()) for h in support)
        errors = sum(min(cells[v, 4], cells[v, 6]) for v in {a for a, _ in cells})
        losses[errors] += 1
    check(len(support) == 210 and losses == {35: 120}, "fixed-query witness")
    print("210 histories, 35 errors under every one of 120 masks")


def missing():
    # Exact cover of triples. Anchor a perfect matching through the final pair.
    seed = [768 | (3 << i) for i in range(0, 8, 2)]
    code = {r: 1 << k for k, r in enumerate(R)}
    covers = {b: sum(code[r] for r in sets(b, 3)) for b in F}
    options = {code[r]: [b for b in F if not r & ~b] for r in R}

    def visit(todo, absent):
        if not todo:
            yield absent
            return
        for b in options[1 << (todo.bit_length() - 1)]:
            if not covers[b] & ~todo:
                yield from visit(todo ^ covers[b], absent | {b})

    yield from visit((1 << len(R)) - 1 - sum(covers[b] for b in seed), set(seed))


def monochromatic_test(conflicts):
    """Propagate incident constraints on newly colored vertices via a stack."""
    count = 0
    for absent in missing():
        count += 1
        vertices = [b for b in F if b not in absent]
        incident = defaultdict(list)
        for v in vertices:
            for rivals in conflicts[v]:
                others = [u for u in rivals if u not in absent]
                if len(others) == 2:
                    u, w = others
                    incident[v].append((u, w))
                    incident[u].append((v, w))
                    incident[w].append((v, u))
        check(sum(map(len, incident.values())) == 4320, "triple constraints")

        def test(assigned, stack):
            while stack:
                u, hue = stack.pop()
                if u in assigned:
                    if assigned[u] != hue:
                        return False
                    continue
                assigned[u] = hue
                for v, w in incident[u]:
                    if assigned.get(v) == hue:
                        stack.append((w, 1 - hue))
                    if assigned.get(w) == hue:
                        stack.append((v, 1 - hue))
            if len(assigned) == len(vertices):
                return True
            b = next(v for v in vertices if v not in assigned)
            return any(test(assigned.copy(), [(b, col)]) for col in (1, 0))

        check(not test({}, [(vertices[0], 1)]), "possible no-double solution")
    check(count == 24, "family count")
    print("no doubles, families excluded", count)


def graph_pairs():
    # Derive all possible graphs directly from triple coverage, allowing
    # a graph with fewer than six edges if the argument missed one.
    edge = {e: 1 << j for j, e in enumerate(E)}
    clauses = [sum(edge[e] for e in sets(t, 2)) for t in T]
    candidates = {}
    for mask in range(1 << len(E)):
        if mask.bit_count() <= 8 and all(mask & clause for clause in clauses):
            candidates[mask] = tuple(e for e in E if mask & edge[e])
    check(Counter(map(len, candidates.values())) == {6: 10, 7: 105, 8: 660}, "graph count")
    # A 9-edge graph would need a <=5-edge partner, already impossible.
    # Adjacent transpositions generate every permutation of the six points.
    permute = {}
    for g, graph in candidates.items():
        images = []
        for a, b in zip(P, P[1:]):
            trans = a | b
            images.append(sum(edge[e ^ trans if (e & trans) in (a, b) else e] for e in graph))
        permute[g] = images
    pairs = [(g, h) for g in candidates for h in candidates
             if g.bit_count() + h.bit_count() == 14]
    unvisited = set(pairs)
    check(len(unvisited) == 24225, "ordered pair count")
    for g, h in pairs:
        if (g, h) not in unvisited:
            continue
        work = [(g, h)]
        while work:
            a, b = work.pop()
            if (a, b) not in unvisited:
                continue
            unvisited.remove((a, b))
            work.append((b, a))
            work.extend(zip(permute[a], permute[b]))
        if g.bit_count() > h.bit_count():
            g, h = h, g
        yield candidates[g], candidates[h]
    check(not unvisited, "unvisited orbit")


def incident_graphs(x):
    others = C ^ x
    edges = [M[x | e] for e in sets(others, 2)]
    triples = [sum(M[x | e] for e in sets(t, 2)) for t in sets(others, 3)]
    covers = []
    for n in range(11):
        for chosen in combinations(edges, n):
            mask = sum(chosen)
            if all(mask & tri for tri in triples):
                covers.append(mask)
    check(len(covers) == 388, "five-point graphs")
    return covers


INCIDENT = {x: incident_graphs(x) for x in P}


def possible(g):
    # If x carries the opposite sign on (B-i)+x, enumerate whole
    # five-vertex graphs of admissible local answers.
    options = {}
    for x in P:
        nonneighbors = C ^ x
        for e in g:
            if x & e:
                nonneighbors ^= x ^ e
        req = sum(M[x | pair] for pair in sets(nonneighbors, 2))
        options[x] = [z for z in INCIDENT[x] if z & req == req]
    return options


def join_columns(want, options, lower=0, upper=16):
    # Join incident graphs wherever their domains overlap. Triples not in
    # the union cannot occur, since they would lack a witness at P.
    order = sorted(bits(want), key=lambda y: len(options[y]))
    domain = 0
    partial = [0]
    for j, x in enumerate(order):
        shared = I[x] & domain
        domain |= I[x]
        index = defaultdict(list)
        for column in options[x]:
            index[column & shared].append(column)
        more = [z | y for z in partial for y in index[z & shared]]
        if not more:
            return []
        if j == len(order) - 1:
            return [m for m in more if lower <= m.bit_count() <= upper]
        partial = more
    return partial


def pack(v):
    # Each byte is a coordinate. Every final sum is at most 20, and
    # subtractions are only used to find matching integer complements.
    return int.from_bytes(bytes(v), "big")


UNITS = {x: pack(int(x == y) for y in P) for x in P}


def vectors(triples):
    values = [0]
    for t in triples:
        step = sum(UNITS[x] for x in bits(t))
        values += [v + step for v in values]
    return values


LEFT = vectors(T[:10])
RIGHT = vectors(T[10:])
GAPS = [((1 << 20) - 1) ^ sum(c) for c in combinations(M.values(), 4)]


def half(options, n, target):
    if n == 0:
        yield 0, 0, 0
    elif n == 4:
        # All 16 occurrences in one sign. A choice of four missing
        # triples fixes p via the six incidence sums.
        g = pack(target)
        for z in GAPS:
            p = [((z & I[x]).bit_count() - v) for x, v in zip(P, target)]
            if min(p) < 0 or max(p) > 1:
                continue
            need = sum(x for x, k in zip(P, p) if k)
            check(need.bit_count() == 4, "single-sign row size")
            allowed = 0
            for x in bits(need):
                if (z & I[x]) not in options[x]:
                    break
                allowed |= I[x]
            else:
                if not z & ~allowed:
                    yield g, need, z
    else:
        # A nonempty partner needs at least four of the 16 occurrences.
        for need in sets(C, n):
            offset = sum(UNITS[x] for x in bits(need))
            for z in join_columns(need, options, 4, 12):
                yield LEFT[z & 1023] + RIGHT[z >> 10] - offset, need, z


def generate(g, h, degree, u):
    target = [12 - d for d in degree]
    goal = pack(target)
    limits = [(M[t] | M[t ^ C], min(u[t], u[t ^ C])) for t in T
              if t < (t ^ C) and min(u[t], u[t ^ C]) < 4]
    first, second = possible(g), possible(h)
    for n in range(5):
        earlier = defaultdict(list)
        for v, a, z in half(first, n, target):
            earlier[v].append((a, z))
        for w, b, k in half(second, 4 - n, target):
            for a, z in earlier.get(goal - w, ()):
                if any(bool(a & x) + bool(b & x) > d - 2 for x, d in zip(P, degree)):
                    continue
                if all((z & m).bit_count() + (k & m).bit_count() <= limit for m, limit in limits):
                    # Z for sign 0 was induced by its opposite P, and vice versa.
                    yield b, a, z, k


def tuples(rows, degree, u):
    # Split into classes of P multiplicities. First choose three of the four
    # classes explicitly, then solve the last six counts for the fourth.
    pgoal = pack(v - 2 for v in degree)
    zgoal = pack(u[t] for t in T)
    z = []
    grouped = defaultdict(list)
    demands = []
    provides = []
    for j, (a, b, l, h) in enumerate(rows):
        grouped[pack(bool(a & x)+bool(b & x) for x in P)].append(j)
        z.append(pack(bool(l & M[t])+bool(h & M[t]) for t in T))
        demands.append(l | (h << 20))
        provides.append(sum(M[t ^ C] for t in T if M[t] & h) |
                        sum(M[t ^ C] << 20 for t in T if M[t] & l))

    def two(a, b):
        if a == b:
            return combinations_with_replacement(grouped[a], 2)
        return product(grouped[a], grouped[b])

    for a, b, c in combinations_with_replacement(sorted(grouped), 3):
        d = pgoal - a - b - c
        if d < c or d not in grouped:
            continue
        join = defaultdict(list)
        for i, j in two(a, b):
            join[z[i] + z[j]].append((i, j))
        for k, l in two(c, d):
            for i, j in join.get(zgoal - z[k] - z[l], ()):
                if b == c and j > k:
                    continue
                ix = (i, j, k, l)
                ok = True
                for r, y in enumerate(ix):
                    supplied = 0
                    for s, w in enumerate(ix):
                        if s != r:
                            supplied |= provides[w]
                    if demands[y] & ~supplied:
                        ok = False
                        break
                if ok:
                    yield tuple(rows[v] for v in ix)


def reject(g, h, candidate, conflicts):
    known = [{B} | {C ^ e for e in graph} for graph in (g, h)]
    for x, row in zip(bits(B), candidate):
        for color in (0, 1):
            known[color].update((B ^ x) | y for y in bits(row[color]))
            known[color].update((C ^ t) | x for t in T if row[2 + color] & M[t])
    check(sum(map(len, known)) == 96, "fixed orientations")
    undecided = {b for b in F if (B & b).bit_count() == 2}
    for color in (0, 1):
        possible = known[color] | undecided
        # Against a fixed color, test each possible rival by looking for
        # counter-rivals in the superset containing all undecided blocks.
        def supported(b):
            return all(any(w in possible for w in cell) for cell in conflicts[b])

        rivals = {b for b in known[1 - color] | undecided if supported(b)}
        if any(rivals.isdisjoint(cell) for b in known[color] for cell in conflicts[b]):
            return True
    return False


def doubles(conflicts):
    counts = defaultdict(Counter)
    for g, h in graph_pairs():
        degree = [sum(bool(x & e) for e in g + h) for x in P]
        u = {t:6 - sum((t & e) == e for e in g + h) for t in T}
        rows = list(generate(g, h, degree, u))
        check(len(rows) == len(set(rows)), "duplicated row")
        for a, b, l, r in rows:
            check(a.bit_count() + b.bit_count() == 4, "four P colors")
            check(l.bit_count() + r.bit_count() == 16, "sixteen Z colors")
            for x, d in zip(P, degree):
                observed = (I[x] & l).bit_count() + (I[x] & r).bit_count()
                check(observed == 12 + bool(a & x) + bool(b & x) - d, "point count")
        totals = counts[len(g)]
        totals.update(orbits=1, rows=len(rows))
        for candidate in tuples(rows, degree, u):
            totals.update(quadruples=1)
            check(reject(g, h, candidate, conflicts), "possible double solution")
    check(counts == {6: dict(orbits=19, rows=9471, quadruples=52),
                     7: dict(orbits=22, rows=11021, quadruples=191)}, counts)
    for size in sorted(counts):
        print("edge counts", size, 14 - size, dict(counts[size]),"survivors 0")


if __name__ == "__main__":
    witness()
    cells = projections()
    monochromatic_test(cells)
    doubles(cells)
