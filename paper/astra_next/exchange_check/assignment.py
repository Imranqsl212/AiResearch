"""Integral assignment bounds and uniform perfect-matching weights."""
from collections import Counter

from ..recount_other.archive import require


def multiplicities(adjacency):
    """Count perfect matchings using each edge by a forward and backward subset pass."""
    n = len(adjacency)
    require(n and all(row and len(set(row)) == len(row) and set(row) <= set(range(n))
                      for row in adjacency), "invalid neighbor lists")
    # State S in layer i stores the set of high words paired with the first i low words.
    prefixes = [{0: 1}]
    for neighbors in adjacency:
        layer = Counter()
        for mask, count in prefixes[-1].items():
            for j in neighbors:
                if not mask & (1 << j):
                    layer[mask | (1 << j)] += count
        prefixes.append(layer)
    full = (1 << n) - 1
    total = prefixes[-1][full]
    require(total > 0, "no perfect matching")

    suffixes = {full: 1}
    ways = {(i, j): 0 for i, row in enumerate(adjacency) for j in row}
    for i in reversed(range(n)):
        prev = Counter()
        for mask, count in prefixes[i].items():
            for j in adjacency[i]:
                if not mask & (1 << j):
                    completions = suffixes.get(mask | (1 << j), 0)
                    ways[i, j] += count * completions
                    prev[mask] += completions
        suffixes = prev
    require(suffixes[0] == total, "prefix and suffix counts disagree")
    for side in (0, 1):
        used = Counter()
        for e, count in ways.items():
            used[e[side]] += count
        require(used == {i: total for i in range(n)}, "edge marginal mass")
    return total, ways


def minimum(n, weights):
    """Hungarian algorithm with integral potentials and a primal-dual certificate."""
    # One forbidden edge costs more than any possible saving on the whole matching.
    penalty = 1 + 2*n*max(abs(w) for w in weights.values())
    costs = [[weights.get((i, j), penalty) for j in range(n)] for i in range(n)]
    # One-based rows and columns. Column zero is the root of an augmenting path.
    u, v, owner = ([0]*(n+1) for _ in range(3))
    for i in range(1, n+1):
        owner[0] = i
        current = 0
        used = set()
        via = [0]*(n+1)
        slack = [None]*(n+1)
        while owner[current]:
            used.add(current)
            a = owner[current]
            for b in range(1, n+1):
                if b in used:
                    continue
                d = costs[a-1][b-1] - u[a] - v[b]
                if slack[b] is None or d < slack[b]:
                    slack[b], via[b] = d, current
            delta, chosen = min((slack[b], b) for b in range(1, n+1) if b not in used)
            for b in range(n+1):
                if b in used:
                    u[owner[b]] += delta
                    v[b] -= delta
                else:
                    slack[b] -= delta
            current = chosen
        while current:
            owner[current] = owner[via[current]]
            current = via[current]

    chosen = [(a-1, j) for j, a in enumerate(owner[1:])]
    require(set(owner[1:]) == set(range(1, n+1)) and all(e in weights for e in chosen),
            "no valid assignment")
    value = sum(weights[e] for e in chosen)
    require(all(u[a+1] + v[b+1] <= w for (a, b), w in weights.items()) and
            value == sum(u[1:]) + sum(v[1:]), "invalid assignment certificate")
    return value


class Graph:
    def __init__(self, adjacency):
        self.n = len(adjacency)
        self.count, self.multiplicity = multiplicities(adjacency)

    def interval(self, weights):
        """Minimum, maximum, sum under all common matchings, without enumeration."""
        require(weights.keys() == self.multiplicity.keys() and all(type(v) is int for v in weights.values()),
                "wrong edge coverage or weight")
        low = minimum(self.n, weights)
        high = -minimum(self.n, {e: -v for e, v in weights.items()})
        total = sum(weights[e]*m for e, m in self.multiplicity.items())
        require(low*self.count <= total <= high*self.count, "mean outside assignment bounds")
        return [low, high, total]
