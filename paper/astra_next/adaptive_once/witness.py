"""Construct and check eight supports without a search tool or any study data."""
from functools import cache
from itertools import combinations


def rows(depth):
    if depth <= 3:
        base = 15
        pairs = ((4, 5), (6, 7), (8, 9))[:depth + 1]
        if depth == 3:
            pairs = tuple(pair for start in (4, 7) for pair in combinations(range(start, start + 3), 2))
        return {base} | {base | (1 << i) | (1 << j) for i, j in pairs}

    center = 31
    words = {center ^ (1 << j) for j in range(10)}
    graphs = {4: (), 5: ((0, 1),), 6: ((0, 1), (2, 3)),
              7: ((0, 1), (1, 2), (0, 2), (3, 4)),
              8: tuple(combinations(range(5), 2))}
    for offset in (0, 5):
        for i in range(5):
            for u, v in graphs[depth]:
                if depth == 8 and i == 4 and v < 4:
                    continue
                words.add(center ^ (1 << (i + offset)) ^ (1 << (u + 5 - offset)) ^ (1 << (v + 5 - offset)))
    return words


def best(words):
    # Direct dynamic programming on the surviving histories. Every possible
    # informative first query is available independently in each subtree.
    @cache
    def optimum(survivors):
        weights = {w.bit_count() for w in survivors}
        if len(weights) < 2:
            return 0
        return 1 + min(max(optimum(left), optimum(right)) for left, right in splits(survivors))

    def splits(survivors):
        for i in range(10):
            ones = frozenset(x for x in survivors if x >> i & 1)
            if ones and ones != survivors:
                yield ones, survivors - ones

    answer = optimum(frozenset(words))
    optimum.cache_clear()
    return answer


def verify():
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    for d, target in enumerate((3, 4, 7, 10, 20, 30, 50, 98), 1):
        words = rows(d)
        assert all(0 <= w < 1024 and w.bit_count() in (4, 6) for w in words)
        low = sum(w.bit_count() == 4 for w in words)
        expected = 1 if d < 4 else target // 2
        cost = best(words)
        print("Budget", d, "rows", len(words), "low", low, "perfect depth", cost)
        assert (len(words), low, cost) == (target, expected, d + 1)


if __name__ == "__main__":
    verify()
