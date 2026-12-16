"""Enumerate nondominated (preservation, repair) pairs directly on the quad60 rows."""

from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path


DECK = Path(__file__).resolve().parents[1] / "identification" / "decks.json"


def pareto(points):
    """Discard a point if another attains both coordinates and improves at least one."""
    best = -1
    result = []
    for x, y in sorted(set(points), reverse=True):
        if y > best:
            result.append((x, y))
            best = y
    return tuple(result)


def combine(left, right):
    return pareto((x + u, y + v) for x, y in left for u, v in right)


def hull(points):
    """Upper vertices in order of decreasing preservation, keeping integer units."""
    vertices = []
    for x, y in pareto(points):
        while len(vertices) >= 2:
            (a, b), (c, d) = vertices[-2:]
            if (c - a) * (y - d) > (d - b) * (x - c):
                break
            vertices.pop()
        vertices.append((x, y))
    return tuple(vertices)


def enumerate_frontiers():
    """The start equals the producer. Complement symmetry covers the other context."""
    raw = json.loads(DECK.read_bytes())["decks"]["quad60"]
    rows = [row["bits"] for row in raw]
    if (len(rows) != 60 or len(set(rows)) != 60
            or any(len(x) != 10 or set(x) - set("01") for x in rows)
            or sorted(x.count("1") for x in rows) != [4] * 30 + [6] * 30
            or {x.translate(str.maketrans("01", "10")) for x in rows} != set(rows)):
        raise ValueError("expected 30 complementary pairs")
    positions = range(10)
    whole = (1 << len(rows)) - 1
    columns = [sum(1 << i for i, row in enumerate(rows) if row[j] == "1")
               for j in positions]
    # Each per-state denominator is 30. Multiply each row probability by five.
    units = [row.count("1") // 2 for row in rows]

    @lru_cache(None)
    def leaf(mask):
        keep = sum(u for i, u in enumerate(units) if mask & (1 << i))
        return ((keep, 0), (0, 5 * mask.bit_count() - keep))

    @lru_cache(None)
    def tree(mask, depth):
        options = list(leaf(mask))
        if depth:
            for column in columns:
                right = mask & column
                if right and right != mask:
                    options.extend(combine(tree(mask ^ right, depth - 1), tree(right, depth - 1)))
        return pareto(options)

    def fixed(indices):
        cells = {}
        for i, x in enumerate(rows):
            word = tuple(x[j] for j in indices)
            cells[word] = cells.get(word, 0) | (1 << i)
        options = ((0, 0),)
        for mask in cells.values():
            options = combine(options, leaf(mask))
        return options

    full = fixed(positions)
    adaptive = tree(whole, 4)
    target = hull(adaptive)
    projections = {cols: fixed(cols) for cols in combinations(positions, 4)}
    winners = [cols for cols, points in projections.items() if hull(points) == target]
    fixed_all = pareto(point for points in projections.values() for point in points)
    blocks = {tuple(i for i, bit in enumerate(row) if bit == "1")
              for row in rows if row.count("1") == 4}
    if set(winners) != blocks:
        raise ValueError("wrong extremal projections")
    return dict(units_per_axis=150, projections=len(projections), attaining_all=len(winners),
                example=winners[0], full=full, fixed=fixed_all, adaptive=adaptive)
