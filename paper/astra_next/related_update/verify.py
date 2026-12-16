"""Rebuild the two parity designs and check their exact losses using integers."""

from collections import Counter
from functools import lru_cache
from itertools import combinations


def masks(points, size):
    for subset in combinations(points, size):
        yield sum(1 << i for i in subset)


ALL = (1 << 10) - 1
LEFT = (1 << 5) - 1
RIGHT = ALL ^ LEFT
BITS = tuple(masks(range(10), 1))


def distance(pair):
    """Shorter cyclic distance between two indices in a pentagon."""
    i, j = (k for k in range(5) if pair >> k & 1)
    return min(j - i, 5 - j + i)


def blocks(uniform):
    """Yield a canonical four-set B and twice its normalized weight q(B)."""
    for block in masks(range(10), 4):
        a, b = block & LEFT, block >> 5
        if not a or not b:
            yield block, 1
        elif a.bit_count() == 2:
            if uniform:
                if distance(a) == distance(b):
                    yield block, 1
            elif a == b:
                yield block, 2
            elif not a & b:
                yield block, 1


def losses(rows):
    """Split the oriented rows directly. The label comes from the word weight."""
    def leaf(words):
        low = sum(rows[w] for w in words if w.bit_count() == 4)
        high = sum(rows[w] for w in words if w.bit_count() == 6)
        return min(low, high)

    @lru_cache(None)
    def best(words, budget):
        error = leaf(words)
        if error and budget:
            for bit in BITS:
                one = frozenset(w for w in words if w & bit)
                if one and one != words:
                    cost = best(one, budget - 1) + best(words - one, budget - 1)
                    error = min(error, cost)
        return error

    def fixed(mask):
        cells = {}
        for word in rows:
            cells.setdefault(word & mask, []).append(word)
        return sum(map(leaf, cells.values()))

    @lru_cache(None)
    def frontier(words):
        """Attainable nondominated pairs of total reads and mistakes."""
        errors = leaf(words)
        if not errors:
            return ((0, 0),)
        pairs = {(0, errors)}
        mass = sum(rows[w] for w in words)
        for bit in BITS:
            one = frozenset(w for w in words if w & bit)
            if one and one != words:
                left, right = frontier(one), frontier(words - one)
                pairs.update((mass + r + s, e + f) for r, e in left for s, f in right)
        keep = []
        for cost, loss in sorted(pairs):
            if not keep or loss < keep[-1][1]:
                keep.append((cost, loss))
        return tuple(keep)

    root = frozenset(rows)
    assert best(root, 4) == 40
    assert best(root, 5) == 0
    assert {fixed(k) for k in masks(range(10), 4)} == {40}
    assert {k for k in masks(range(10), 5) if fixed(k) == 0} == {LEFT, RIGHT}
    attainable = frontier(root)
    assert {(432, 16), (480, 12), (552, 4), (600, 0)} <= set(attainable)
    assert all(r + 10 * e >= 592 and r + 12 * e >= 600 for r, e in attainable)
    best.cache_clear()
    frontier.cache_clear()


def verify(uniform):
    design = dict(blocks(uniform))
    assert Counter(design.values()) == ({1: 60} if uniform else {1: 40, 2: 10})
    for triple in masks(range(10), 3):
        assert sum(w for b, w in design.items() if b & triple == triple) == 2
    rows = {word: w for b, w in design.items() for word in (b, ALL ^ b)}
    assert len(rows) == (120 if uniform else 100) and sum(rows.values()) == 120
    for word in rows:
        assert ((word & LEFT).bit_count() % 2) == (word.bit_count() == 6)
    losses(rows)
    print(f"{len(rows)} distinct rows, total mass 120, errors at depths 4 and 5 are 40 and 0")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run this check.")
    verify(uniform=False)
    verify(uniform=True)
