"""Finite, integer-only checks. Input is the public list of bit strings only."""

import json
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path


ALL = (1 << 10) - 1
MASKS = [[m for m in range(1 << 10) if m.bit_count() == k] for k in range(11)]
TABLE = {
    # Fixed and adaptive losses at depths three through eight, as printed.
    "path5": ((1, 0, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0)),
    "path6": ((1, 1, 0, 0, 0, 0), (0, 0, 0, 0, 0, 0)),
    "pair12": ((3, 2, 0, 0, 0, 0), (3, 0, 0, 0, 0, 0)),
    "half30": ((10, 7, 7, 3, 3, 1), (10, 6, 4, 0, 0, 0)),
    "quad60": ((20, 20, 14, 12, 6, 2), (20, 20, 14, 0, 0, 0)),
    "full420": ((140, 140, 110, 110, 70, 70), (140, 140, 110, 110, 70, 70)),
}


def schedules():
    path = Path(__file__).resolve().parents[1] / "identification" / "decks.json"
    data = json.loads(path.read_text(encoding="utf-8"))["decks"]
    decks = {}
    for name, count in (("path5", 5), ("path6", 6), ("pair12", 12), ("quad60", 60)):
        # Column zero is the least significant bit.
        rows = [int(r["bits"][::-1], 2) for r in data[name]]
        assert all(len(r["bits"]) == 10 and r["agreements"] == x.bit_count()
                   and r["follow"] is (x.bit_count() == 6) for r, x in zip(data[name], rows))
        assert len(rows) == len(set(rows)) == count
        assert all(x.bit_count() in (4, 6) for x in rows)
        decks[name] = rows
    path = decks["path6"]
    assert path[:5] == decks["path5"]
    assert {x ^ y for x, y in zip(path, path[1:])} == {3 << i for i in range(0, 10, 2)}
    assert all((x & (3 << i)).bit_count() != 1
               for x in path + decks["pair12"] for i in range(0, 10, 2))

    # Classify every four-set by the number of represented grid rows and columns.
    low, high = [], []
    for b in MASKS[4]:
        points = [divmod(i, 3) for i in range(9) if b >> i & 1]
        shape = sorted(len(set(axis)) for axis in zip(*points))
        if len(points) == 3:
            if shape == [3, 3]:
                low.append(b)
            if shape == [1, 3]:
                high.append(b)
        elif shape == [2, 2]:
            low.append(b)
        elif shape == [3, 3]:
            # A cross has a doubled row and column, with the intersection missing.
            rows, cols = (Counter(axis) for axis in zip(*points))
            if all(rows[i] + cols[j] == 3 for i, j in points):
                high.append(b)
    blocks = low + high
    assert len(low) == len(high) == 15
    assert all(sum(t & b == t for b in blocks) == 1 for t in MASKS[3])
    assert all(sum(t & b == t for b in side) == 2 for side in (low, high) for t in MASKS[2])
    decks["half30"] = low + [ALL ^ b for b in high]
    assert set(decks["quad60"]) == set(blocks + [ALL ^ b for b in blocks])
    decks["full420"] = MASKS[4] + MASKS[6]
    for name, k, count in (("half30", 3, 1), ("quad60", 4, 2)):
        rows = decks[name]
        assert all(len({x & s for x in rows}) == 2**k for s in MASKS[k])
        assert any(len({x & s for x in rows}) < 2**(k+1) for s in MASKS[k+1])
        assert all(sum(x ^ y == s for x, y in combinations(rows, 2)
                       if x.bit_count() != y.bit_count()) == count for s in MASKS[2])
    assert Counter(len({x & s for x in decks["quad60"]}) for s in MASKS[5]) == {30: 72, 32: 180}
    return decks


def errors(observations):
    """Compute all budgets bottom-up over the ternary cube (unknown, zero, one)."""
    # Each observation is (word, sign). Opposing signs for identical words cancel.
    signed = Counter()
    for word, sign in observations:
        signed[word] += sign
    n = len(observations)
    fixed = [0] * 11
    deeper = {}
    for depth in range(10, -1, -1):
        layer = {}
        for mask in MASKS[depth]:
            bits = [b for b in MASKS[1] if not b & mask]
            word, score = mask, 0
            while True:
                if not bits:
                    mass = signed[word]
                    best = [abs(mass)]
                else:
                    splits = [(deeper[mask | b, word], deeper[mask | b, word | b]) for b in bits]
                    mass = splits[0][0][0] + splits[0][1][0]
                    best = [abs(mass)]
                    for budget in range(10 - depth):
                        best.append(max(l[1][budget] + r[1][budget] for l, r in splits))
                layer[mask, word] = mass, best
                score += abs(mass)
                if word == 0:
                    break
                word = (word - 1) & mask
            fixed[depth] = max(fixed[depth], score)
        deeper = layer
    adaptive = deeper[0, 0][1]
    assert all(a >= f and (n-a) % 2 == (n-f) % 2 == 0 for a, f in zip(adaptive, fixed))
    return tuple(tuple((n - v) // 2 for v in scores) for scores in (fixed, adaptive))


def algebra():
    # A matrix on k-sets is specified here by its entry at each intersection size.
    for k, matrix, inverse, scale in (
        (3, (0, 0, 1, -1), (9, -11, 19, -1), 400),
        (4, (0, 0, 1, 0, 0), (4, -5, 6, -8, -2), 540),
    ):
        subsets = MASKS[k]
        first = subsets[0]
        coeff = [matrix[(first & u).bit_count()] for u in subsets]
        # Every row is a relabeling of the first. Check the entire first row.
        for z in subsets:
            actual = sum(w * inverse[(u & z).bit_count()] for u, w in zip(subsets, coeff))
            assert actual == scale * (z == first)
        if k == 3:
            for b in MASKS[4]:
                assert sum(w for u, w in zip(subsets, coeff) if u & b == u) == (
                    2 * ((first & b).bit_count() >= 2))
            assert sum(coeff) == 20

    # Verify the claimed spectrum using powers and a polynomial that kills the matrix.
    roots = {90: 1, 15: 9, -9: 35, -6: 75, 6: 90}
    neighbors = [[j for j, v in enumerate(subsets) if (u & v).bit_count() == 2] for u in subsets]
    power = polynomial = [1] + [0] * 209
    for p, root in enumerate(roots):
        assert 210 * power[0] == sum(m * r**p for r, m in roots.items())
        power = [sum(power[j] for j in js) for js in neighbors]
        polynomial = [sum(polynomial[j] for j in js) - root * x
                      for js, x in zip(neighbors, polynomial)]
    assert not any(polynomial)


def histogram(rows):
    """Here A is whichever label is requested at most five times."""
    blocks = [x for x in rows if x.bit_count() == 4]
    for size in range(6):
        best = Counter()
        for r in MASKS[size]:
            # The executed A indicators are the bitwise XNOR of requests and matches.
            counts = Counter()
            for x in rows:
                b = (ALL ^ r ^ x).bit_count()
                counts[b] += 1 if x.bit_count() == 6 else -1
            best[(len(rows) + sum(map(abs, counts.values()))) // 2] += 1
            if size >= 4:
                # Replace one canonical block's contribution to the overlap by zero mod 2.
                block = min(blocks, key=lambda c: (c ^ r).bit_count())
                probes = block ^ r
                assert probes.bit_count() <= 3
                right = 0
                for x in rows:
                    b = (ALL ^ r ^ x).bit_count()
                    overlap = (x & probes).bit_count()
                    follow = (10 - size - b + 2 * overlap) % 4 == 2
                    right += follow == (x.bit_count() == 6)
                assert right == 44
        assert best == ({60: 1}, {42: 10}, {40: 45}, {35: 120},
                        {32: 180, 44: 30}, {30: 252})[size]
    assert sum((bool(x & 4) == ((ALL ^ 31 ^ x).bit_count() % 4 == 1))
               == (x.bit_count() == 6) for x in rows) == 44


def full_support():
    # Every tied eight-bit projection links one four-set to one containing six-set.
    rows = MASKS[4] + MASKS[6]
    graph = {x: set() for x in rows}
    for x in MASKS[4]:
        for y in MASKS[6]:
            if x & y == x:
                graph[x].add(y)
                graph[y].add(x)
    assert {len(neighbors) for neighbors in graph.values()} == {15}
    seen = set()
    pending = [rows[0]]
    while pending:
        x = pending.pop()
        if x not in seen:
            seen.add(x)
            pending.extend(graph[x] - seen)
    assert len(seen) == 420
    for x in rows:
        assert sum(((x & t).bit_count() >= 2) == (x.bit_count() == 6)
                   for t in MASKS[3]) == 80


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all checks are active.")
    decks = schedules()
    algebra()
    full_support()
    for name, expected in TABLE.items():
        rows = decks[name]
        observed = [(x, 1 if x.bit_count() == 6 else -1) for x in rows]
        fixed, adaptive = errors(observed)
        assert (fixed[3:9], adaptive[3:9]) == expected
        assert fixed[9:] == adaptive[9:] == (0, 0)
        print(name, "fixed", fixed[3:9], "adaptive", adaptive[3:9])
    quad = decks["quad60"]
    histogram(quad)
    opposite = [(x, 1 if x.bit_count() == 4 else -1) for x in quad]
    assert all(e[4] == 20 for e in errors(opposite))
    assert all(e[10] == 1 for e in errors([(0, 1), (0, -1)]))
    tail = sum(comb(60, j) * 2**j for j in range(41, 61))
    print(f"Fresh random triple, P(matches > 40) = {tail / 3**60:.8f}")
    print("Support certificates, spectrum, coverage, histogram and synthetic fits passed.")


if __name__ == "__main__":
    main()
