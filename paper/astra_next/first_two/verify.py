"""Check the small history designs using integer mass and every query choice."""

from itertools import combinations, product


BITS = tuple(1 << i for i in range(10))
ALL = sum(BITS)
PAIRS = tuple(BITS[i] | BITS[i + 1] for i in range(0, 10, 2))
FOUR = (PAIRS[0] | PAIRS[1], *(a | b for a, b in combinations(PAIRS[2:], 2)))
FIVE = tuple(p | PAIRS[i - 1] for i, p in enumerate(PAIRS))


def verify(blocks, masses, size, low_mass, uniform, depth):
    """Each pair of masses gives the low and high probabilities in tenths."""
    rows = {}
    for block, (low, high) in zip(blocks, masses, strict=True):
        assert block.bit_count() == 4 and 0 < block <= ALL
        for word, weight in ((block, low), (ALL ^ block, high)):
            if weight:
                assert weight > 0 and word not in rows
                rows[word] = weight
    assert len(rows) == size and sum(rows.values()) == 10
    assert sum(v for w, v in rows.items() if w.bit_count() == 4) == low_mass
    assert (len(set(rows.values())) == 1) == uniform
    if size == 6:
        assert sum(w.bit_count() == 4 for w in rows) == 3

    def loss(first, after_zero=0, after_one=0):
        cells = [[0, 0] for _ in range(4)]
        for word, weight in rows.items():
            x = bool(word & first)
            y = bool(word & (after_one if x else after_zero))
            cells[2 * x + y][word.bit_count() == 6] += weight
        return sum(min(cell) for cell in cells)

    assert {loss(i) for i in BITS} == {4}
    fixed = [loss(i, j, j) for i, j in combinations(BITS, 2)]
    trees = [loss(i, j, k) for i, j, k in product(BITS, repeat=3) if i != j and i != k]
    assert len(fixed) == 45 and len(trees) == 810
    if depth == 2:
        assert set(fixed) == set(trees) == {4}
    elif size == 6:
        assert (min(fixed), min(trees)) == (3, 2)
    else:
        assert min(trees) <= min(fixed) < 4
    print(f"{size} histories, low mass {low_mass}/10, uniform={uniform}, "
          f"errors per ten at one read 4, two fixed {min(fixed)}, two adaptive {min(trees)}")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run this check.")
    verify(FOUR, [(4, 0), (0, 2), (0, 2), (0, 2)], 4, 4, False, 1)
    verify(FOUR, [(4, 0), (1, 1), (0, 2), (0, 2)], 5, 5, False, 1)
    verify(FOUR, [(2, 2), (1, 1), (2, 0), (0, 2)], 6, 5, False, 1)
    verify(FIVE, [(2, 0)] * 2 + [(0, 2)] * 3, 5, 4, True, 1)
    verify(FOUR, [(2, 2), (1, 1), (1, 1), (1, 1)], 8, 5, False, 2)
    verify(FIVE, [(1, 1)] * 5, 10, 5, True, 2)
