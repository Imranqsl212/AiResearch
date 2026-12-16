"""Exact distances from truth tables to strict polynomial thresholds on d <= 4 bits."""

from hashlib import sha256
from itertools import permutations
import json


def orbits(d):
    """Partition all tables under input permutations, input flips and output flip."""
    n = 1 << d
    full = (1 << n) - 1
    maps = []
    for perm in permutations(range(d)):
        vertices = [sum(((x >> j) & 1) << perm[j] for j in range(d)) for x in range(n)]
        for flip in range(n):
            maps.append(tuple(v ^ flip for v in vertices))
    covered = set()
    for m in range(1 << n):
        if m in covered:
            continue
        orbit = set()
        for p in maps:
            image = sum(((m >> x) & 1) << i for i, x in enumerate(p))
            orbit.update((image, image ^ full))
        if m not in orbit or not covered.isdisjoint(orbit):
            raise ArithmeticError("invalid orbit partition")
        covered.update(orbit)
        yield orbit
    if len(covered) != 1 << n:
        raise ArithmeticError("incomplete orbit partition")


def certificate(rows):
    """Search in the Walsh basis. A repeated weight gives a positive dependence."""
    weights = (0,) * len(rows[0])
    counts = [0] * len(rows)
    seen = {}
    for _ in range(128):  # Guard only. Exhaustion never implies infeasibility.
        if weights in seen:
            return False, tuple(a - b for a, b in zip(counts, seen[weights]))
        seen[weights] = tuple(counts)
        changed = False
        for i, row in enumerate(rows):
            if sum(a * b for a, b in zip(row, weights)) <= 0:
                weights = tuple(a + b for a, b in zip(row, weights))
                counts[i] += 1
                changed = True
        if not changed:
            return True, weights
    raise ArithmeticError("no certificate found")


def valid_certificate(n, m, terms, feasible, witness):
    """Recheck in the ordinary 0/1 monomial basis, independently of search rows."""
    if any(type(c) is not int for c in witness):
        return False
    labels = [1 if m & (1 << x) else -1 for x in range(n)]
    if feasible:
        if len(witness) != len(terms):
            return False
        # Expand each product of (1 - 2*x_j). Only supersets contribute to x_S.
        coeffs = {s: (-2) ** s.bit_count() *
                  sum(w for t, w in zip(terms, witness) if s & t == s)
                  for s in terms}
        return all(y * sum(a for s, a in coeffs.items() if s & x == s) > 0
                   for x, y in enumerate(labels))
    if len(witness) != n or min(witness) < 0 or not any(witness):
        return False
    return all(sum(witness[x] * y for x, y in enumerate(labels) if s & x == s) == 0
               for s in terms)


def distances(d, k, classes):
    n = 1 << d
    terms = [s for s in range(n) if s.bit_count() <= k]
    features = [tuple((-1) ** (x & s).bit_count() for s in terms) for x in range(n)]
    queue = []
    for orbit in classes:
        m = min(orbit)
        rows = [row if (m >> x) & 1 else tuple(-v for v in row)
                for x, row in enumerate(features)]
        feasible, witness = certificate(rows)
        if not valid_certificate(n, m, terms, feasible, witness):
            raise ArithmeticError(f"invalid certificate at d={d}, k={k}, m={m}")
        if feasible:
            queue.extend(orbit)

    # Multi-source breadth-first search. A single edge flips one output bit.
    unknown = n + 1
    dist = bytearray([unknown]) * (1 << n)
    for m in queue:
        dist[m] = 0
    flips = [1 << x for x in range(n)]
    for m in queue:
        for bit in flips:
            neighbor = m ^ bit
            if dist[neighbor] == unknown:
                dist[neighbor] = dist[m] + 1
                queue.append(neighbor)
    if len(queue) != len(dist) or unknown in dist:
        raise ArithmeticError("incomplete distance table")
    return bytes(dist)


def report():
    results = {}
    for d in (2, 3, 4):
        classes = list(orbits(d))
        n = 1 << d
        parity = sum((x.bit_count() & 1) << x for x in range(n))
        results[d] = {}
        for k in range(d + 1):
            dist = distances(d, k, classes)
            results[d][k] = {
                "histogram": [dist.count(i) for i in range(max(dist) + 1)],
                "sha256": sha256(dist).hexdigest(),
                "best_parity_agreement": (n - dist[parity]) / n,
            }
    return results


if __name__ == "__main__":
    print(json.dumps(report(), separators=(",", ":")))
