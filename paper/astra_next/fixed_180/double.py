"""Exclude 180 equally likely histories with at least one double block."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product


def subsets(points, size):
    return tuple(map(frozenset, combinations(sorted(points), size)))


X = frozenset(range(10))
C = frozenset(range(6))
B = X - C  # a designated double block
EDGES = subsets(C, 2)
TRIPLES = subsets(C, 3)
BLOCKS = subsets(X, 4)


def graphs(size):
    """Every triple must contain an edge."""
    for edges in combinations(EDGES, size):
        if all(any(e <= t for e in edges) for t in TRIPLES):
            yield frozenset(edges)


def representatives():
    edge_bit = {e: 1 << i for i, e in enumerate(EDGES)}
    relabelings = [
        {e: edge_bit[frozenset(perm[x] for x in e)] for e in EDGES}
        for perm in permutations(sorted(C))
    ]

    def key(low, high, bits):
        return sum(bits[e] for e in low), sum(bits[e] for e in high)

    options = {d: list(graphs(d)) for d in (6, 7, 8)}
    if [len(options[d]) for d in options] != [10, 105, 660]:
        raise ValueError("Unexpected graph counts")
    seen = set()
    for d in (6, 7):
        for low, high in product(options[d], options[14 - d]):
            if key(low, high, edge_bit) in seen:
                continue
            for bits in relabelings:
                g, h = key(low, high, bits)
                seen.update(((g, h), (h, g)))
            yield low, high


# A row has 40 Boolean variables. Bits 0..19 mark low on (C - t) + i,
# and bits 20..39 mark high on the same blocks, in TRIPLES order.
def mask(triples):
    return sum(1 << TRIPLES.index(t) for t in triples)


def both(bits):
    return bits | (bits << 20)


INCIDENT = [both(mask(t for t in TRIPLES if x in t)) for x in sorted(C)]


@cache
def half_rows(graph, count):
    """Fix count positions of one color on B - i + x.

    The graph and the resulting masks refer to the opposite color.
    """
    result = []
    for positions in subsets(C, count):
        allowed = mask(t for t in TRIPLES if t & positions)
        forced = 0
        covers = []
        for x in positions:
            # Omitted triples of the form i,y,z. If neither xy nor xz
            # supplies an edge, the row must supply the edge yz.
            others = [y for y in C - {x} if {x, y} not in graph]
            forced |= mask(e | {x} for e in subsets(others, 2))
            # Omitted triples contained in C - x.
            for r in subsets(C - {x}, 3):
                covers.append(mask(e | {x} for e in subsets(r, 2)))
        result.append((positions, allowed, forced, [m for m in covers if not m & forced]))
    return result


def solve(free, chosen, exact, upper, covers):
    """Propagate subset sums and required hits, then try both values of a bit."""
    while True:
        take = drop = 0
        shortest = 41
        for bits, target in exact:
            left = bits & free
            need = target - (bits & chosen).bit_count()
            n = left.bit_count()
            if not 0 <= need <= n:
                return
            if not need:
                drop |= left
            elif need == n:
                take |= left
            elif n < shortest:
                shortest, pivot = n, left & -left
        for bits, limit in upper:
            total = (bits & chosen).bit_count()
            if total > limit:
                return
            if total == limit:
                drop |= bits & free
        for bits in covers:
            if bits & chosen:
                continue
            left = bits & free
            if not left:
                return
            n = left.bit_count()
            if n == 1:
                take |= left
            elif n < shortest:
                shortest, pivot = n, left & -left
        if take & drop:
            return
        if not (take | drop):
            break
        free ^= take | drop
        chosen |= take
    if not free:
        yield chosen
        return
    yield from solve(free ^ pivot, chosen | pivot, exact, upper, covers)
    yield from solve(free ^ pivot, chosen, exact, upper, covers)


def rows(low, high, degree, totals):
    upper = []
    for j, t in enumerate(TRIPLES[:10]):
        k = TRIPLES.index(C - t)
        limit = min(totals[j], totals[k])
        if limit < 4:
            upper.append((both((1 << j) | (1 << k)), limit))
    for n in range(5):
        for high_x, allow_l, force_l, cover_l in half_rows(low, n):
            for low_x, allow_h, force_h, cover_h in half_rows(high, 4 - n):
                p = [int(x in low_x) + int(x in high_x) for x in sorted(C)]
                if any(v > d - 2 for v, d in zip(p, degree)):
                    continue
                exact = [(m, 12 + v - d) for m, v, d in zip(INCIDENT, p, degree)]
                forced = force_l | (force_h << 20)
                allowed = allow_l | (allow_h << 20)
                covers = cover_l + [m << 20 for m in cover_h]
                for z in solve(allowed ^ forced, forced, exact, upper, covers):
                    yield low_x, high_x, z


def code(counts):
    """No carry when adding four vectors with entries 0, 1 or 2."""
    return sum(v * 9 ** j for j, v in enumerate(counts))


def p_code(row):
    low, high, _ = row
    return code(int(x in low) + int(x in high) for x in sorted(C))


def z_code(z):
    return code((z >> j & 1) + (z >> (20 + j) & 1) for j in range(20))


def match(options, degree, totals):
    """Choose four rows with repetition, in nondecreasing index order."""
    options.sort(key=p_code)
    groups = defaultdict(list)
    for i, row in enumerate(options):
        groups[p_code(row)].append(i)
    types = defaultdict(list)
    for p, q in product(groups, repeat=2):
        if p <= q:
            types[p + q].append((p, q))
    z = [row[2] for row in options]
    counts = list(map(z_code, z))
    # Reversing 40 bits interchanges colors and complements triples.
    opposite = [int(f"{bits:040b}"[::-1], 2) for bits in z]

    def pairs(total):
        for p, q in types[total]:
            for i, j in product(groups[p], groups[q]):
                if i <= j:
                    yield counts[i] + counts[j], i, j

    target_p, target_z = code(d - 2 for d in degree), code(totals)
    for s in types:
        if s > target_p - s or target_p - s not in types:
            continue
        left = defaultdict(list)
        for v, a, b in pairs(s):
            left[v].append((a, b))
        for w, c, d in pairs(target_p - s):
            for a, b in left.get(target_z - w, ()):
                if b > c:
                    continue
                # Every color at t needs the opposite at C - t in another row.
                ab = opposite[a] | opposite[b]
                cd = opposite[c] | opposite[d]
                if z[a] & ~(opposite[b] | cd) or z[b] & ~(opposite[a] | cd):
                    continue
                if z[c] & ~(opposite[d] | ab) or z[d] & ~(opposite[c] | ab):
                    continue
                yield options[a], options[b], options[c], options[d]


def known_colors(low, high, four_rows):
    """Two-bit color sets. Only blocks meeting B in two points are unknown."""
    known = {B: 3}
    for e in EDGES:
        known[C - e] = int(e in low) + 2 * int(e in high)
    for i, (low_x, high_x, z) in zip(sorted(B), four_rows):
        for x in C:
            known[(B - {i}) | {x}] = int(x in low_x) + 2 * int(x in high_x)
        for j, t in enumerate(TRIPLES):
            known[(C - t) | {i}] = (z >> j & 1) + 2 * (z >> (20 + j) & 1)
    return known


ALTERNATIVES = {
    b: [tuple((X - b - r) | {x} for x in r) for r in subsets(X - b, 3)]
    for b in BLOCKS
}


def trim(colors):
    """Delete colors lacking an opposite extension for some omitted triple."""
    result = {}
    for b, bits in colors.items():
        for a, c, d in ALTERNATIVES[b]:
            present = colors[a] | colors[c] | colors[d]
            bits &= (0, 2, 1, 3)[present]
        result[b] = bits
    return result


def verify():
    if any(t | u != C for t, u in zip(TRIPLES, reversed(TRIPLES))):
        raise ValueError("Triple order must reverse on complementation")
    graphs_seen, row_count, matched = Counter(), Counter(), Counter()
    for low, high in representatives():
        key = (len(low), len(high))
        graphs_seen[key] += 1
        edges = list(low) + list(high)
        degree = [sum(x in e for e in edges) for x in sorted(C)]
        totals = [6 - sum(e <= t for e in edges) for t in TRIPLES]
        options = list(rows(low, high, degree, totals))
        row_count[key] += len(options)
        for four_rows in match(options, degree, totals):
            matched[key] += 1
            known = known_colors(low, high, four_rows)
            possible = {b: known.get(b, 3) for b in BLOCKS}
            remaining = trim(trim(possible))
            if all(remaining[b] == bits for b, bits in known.items()):
                raise ValueError("A candidate survived", low, high, four_rows)
    counts = {key: (n, row_count[key], matched[key]) for key, n in graphs_seen.items()}
    if counts != {(6, 8): (19, 9471, 52), (7, 7): (22, 11021, 191)}:
        raise ValueError(counts)
    print("edge counts, representatives, rows, matched quadruples, survivors")
    for key in sorted(counts):
        print(key, *counts[key], 0)


if __name__ == "__main__":
    verify()
