"""Exclude a uniform complement-paired optimum with four blocks per triple.

The search in paired.md uses only sets on eight points. A mask of eight bits
denotes a subset. A longer mask indexes selected triples or solutions.
"""

from collections import Counter
from itertools import combinations, permutations

POINTS = tuple(1 << i for i in range(8))
ALL = sum(POINTS)
EDGES = tuple(map(sum, combinations(POINTS, 2)))
TRIPLES = tuple(map(sum, combinations(POINTS, 3)))
PAIRS = {t: [e for e in EDGES if e & t == e] for t in TRIPLES}
INDEX = {t: i for i, t in enumerate(TRIPLES)}


def cubic_graphs():
    """Choose all still missing neighbors of each vertex in order."""
    def extend(remaining, edges):
        if not remaining:
            yield frozenset(edges)
            return
        u, *others = remaining
        degree = Counter(i for i in remaining for e in edges if i & e)
        eligible = [v for v in others if degree[v] < 3]
        for neighbors in combinations(eligible, 3 - degree[u]):
            yield from extend(others, edges + [u | v for v in neighbors])

    yield from extend(POINTS, [])


def representatives():
    """Mark every relabeling of each new graph, keeping one per orbit."""
    seen = set()
    for graph in cubic_graphs():
        if graph in seen:
            continue
        pairs = [tuple(i for i, x in enumerate(POINTS) if e & x) for e in graph]
        for perm in permutations(POINTS):
            seen.add(frozenset(perm[i] | perm[j] for i, j in pairs))
        yield graph


def families(graph):
    """All possible one-point sections A or B, satisfying the pair equations."""
    equations = [(sum(1 << INDEX[t] for t in TRIPLES if e & t == e),
                  3 - int(e in graph)) for e in EDGES]

    def visit(available, chosen):
        while available:
            take = drop = 0
            shortest = 7
            for candidates, target in equations:
                free = candidates & available
                need = target - (candidates & chosen).bit_count()
                count = free.bit_count()
                if not 0 <= need <= count:
                    return
                if need == 0:
                    drop |= free
                elif need == count:
                    take |= free
                elif count < shortest:
                    shortest = count
                    pivot = free & -free
            if take & drop:
                return
            if not (take | drop):
                yield from visit(available ^ pivot, chosen | pivot)
                yield from visit(available ^ pivot, chosen)
                return
            chosen |= take
            available ^= take | drop
        if all((chosen & c).bit_count() == target for c, target in equations):
            yield chosen

    yield from visit((1 << len(TRIPLES)) - 1, 0)


def forced(graph, family):
    """Apply the complement condition to triples consisting of u and a pair."""
    remainder = {e: ALL ^ e for e in EDGES}
    for t in TRIPLES:
        if family >> INDEX[t] & 1:
            for e in PAIRS[t]:
                remainder[e] ^= t ^ e
    other = 0
    internal = set()
    for edge, subset in remainder.items():
        if edge in graph:
            internal.add(subset)
        else:
            other |= 1 << INDEX[subset]
    return other, internal


def compatible(graph, options):
    """Try unordered pairs of families, with repeats, by intersecting indices."""
    consequences = [forced(graph, family) for family in options]
    contains = [sum(1 << i for i, f in enumerate(options) if f >> j & 1)
                for j in range(len(TRIPLES))]
    base = {ALL ^ i ^ sum(e ^ i for e in graph if e & i) for i in POINTS}
    for i, a in enumerate(options):
        require, internal = consequences[i]
        candidates = (1 << (i + 1)) - 1
        while require:
            bit = require & -require
            candidates &= contains[bit.bit_length() - 1]
            require ^= bit
        while candidates:
            bit = candidates & -candidates
            j = bit.bit_length() - 1
            candidates ^= bit
            reverse, more = consequences[j]
            if a & reverse == reverse:
                yield a, options[j], base | internal | more


def verify():
    result = []
    for graph in representatives():
        options = list(families(graph))
        counts = Counter()
        for a, b, internal in compatible(graph, options):
            largest = max(
                ((a >> j) & 1) + ((b >> j) & 1) + sum(t & block == t for block in internal)
                for j, t in enumerate(TRIPLES)
            )
            if largest not in (4, 5):
                raise ValueError(f"Unexpected maximum triple count {largest}")
            counts[largest] += 1
        result.append((len(options), counts[4], counts[5]))
    expected = [(3192, 36, 180), (4704, 0, 0), (5504, 2, 2),
                (5862, 12, 12), (6184, 8, 0), (6280, 0, 0)]
    if sorted(result) != expected:
        raise ValueError(result)
    print("families, compatible pairs with maximum multiplicity 4 and 5")
    for row in sorted(result):
        print(*row)


if __name__ == "__main__":
    verify()
