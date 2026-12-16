"""Check the mean-budget support proof with exact arithmetic and no project imports."""

from fractions import Fraction
from functools import cache
from itertools import combinations, pairwise, product
from math import comb
from pathlib import Path


WORDS = tuple("".join(w) for w in product("01", repeat=10) if w.count("1") in (4, 6))
RULES = (
    ((0, 0),),
    ((1, 0),),
    ((2, 0), (4, 1)),
    ((3, 0), (4, 1)),
    ((4, 0), (4, 1)),
    ((4, 0),),
    (),
)


def scan(word, rule):
    """Return reads and errors for a fixed order, including the no-read policy."""
    ones = zeros = 0
    for bit in word:
        if max(ones, zeros) == 5 or (max(ones, zeros), min(ones, zeros)) in rule:
            break
        ones += bit == "1"
        zeros += bit == "0"
    return ones + zeros, int((ones > zeros) != (word.count("1") == 6))


def minimum(price, low=1, high=1):
    """Optimize over all trees when each class has a constant per-word weight."""
    @cache
    def cost(a, b):
        if max(a, b) == 5:
            return 0
        left = low * comb(10 - a - b, 4 - a)
        right = high * comb(10 - a - b, 6 - a)
        read = price * (left + right) + cost(a + 1, b) + cost(a, b + 1)
        return min(left, right, read)

    return cost(0, 0)


def verify_frontier():
    scores = [{w: scan(w, rule) for w in WORDS} for rule in RULES]
    totals = [tuple(map(sum, zip(*table.values()))) for table in scores]
    prices = [Fraction(e - f, s - r) for (r, e), (s, f) in pairwise(totals)]
    assert all(a > b > 0 for a, b in pairwise(prices))
    for ((r, e), (s, f)), price in zip(pairwise(totals), prices, strict=True):
        assert minimum(price) == e + price * r == f + price * s

    # Compare the printed table with the direct execution and supporting lines.
    lines = Path(__file__).with_name("README.md").read_text(encoding="utf-8").splitlines()
    printed = [line for line in lines if line.startswith(("| (", "| None "))]
    for line, rule, (r, e), price in zip(printed, RULES, totals, prices + ["End"], strict=True):
        label = " or ".join(f"({a},{b})" for a, b in rule) or "None"
        assert line == f"| {label} | {r} | {e} | {price} |"

    mix = Fraction(105, 139)
    (r, e), (s, f) = totals[1:3]
    assert 139 * e + 9 * r == 27132
    assert (1 - mix) * r + mix * s == 4 * len(WORDS)
    assert ((1 - mix) * e + mix * f) / len(WORDS) == Fraction(143, 695)

    for table, (r, e) in zip(scores[1:], totals[1:], strict=True):
        for weight in (4, 6):
            by_class = [table[w] for w in WORDS if w.count("1") == weight]
            assert tuple(map(sum, zip(*by_class))) == (r // 2, e // 2)

    # At each open segment, changing a single high-favoring branch has opposite
    # and nonzero effects on priced cost in the two classes.
    prefixes = ("1", "11", "111", "11101", "1111")
    for i, prefix in enumerate(prefixes, 1):
        delta = {4: 0, 6: 0}
        for word in WORDS:
            if word.startswith(prefix):
                r, e = scores[i][word]
                s, f = scores[i + 1][word]
                assert r == len(prefix) < s
                delta[word.count("1")] += f - e + prices[i] * (s - r)
        assert delta[6] == -delta[4] > 0

    for i, (r, e) in enumerate(totals[2:-1], 2):
        price = (prices[i - 1] + prices[i]) / 2
        for low, high in ((99, 101), (101, 99)):
            assert minimum(price, low, high) == 100 * (e + price * r)
    print("Verified all frontier prices, mean-four error 143/695 and four biased examples.")


def verify_exchanges():
    for rule in RULES[2:]:
        for tail, reads in (("000", 9), ("011", 9), ("101", 8), ("110", 8)):
            assert scan("1010101" + tail, rule) == (reads, 0)
            assert scan("0101010" + tail.translate(str.maketrans("01", "10")), rule) == (reads, 0)

    # A comparison puts four known ones and any two of three free bits in a high word.
    positions = frozenset(range(10))
    graph = {frozenset(s): set() for s in combinations(positions, 6)}
    for fixed in combinations(positions, 4):
        ones = frozenset(fixed)
        for free in combinations(positions - ones, 3):
            triple = [ones.union(pair) for pair in combinations(free, 2)]
            for left, right in combinations(triple, 2):
                graph[left].add(right)
                graph[right].add(left)
    assert all(len(neighbors) == 24 for neighbors in graph.values())
    seen = set()
    stack = [next(iter(graph))]
    while stack:
        word = stack.pop()
        if word not in seen:
            seen.add(word)
            stack.extend(graph[word] - seen)
    assert len(seen) == 210
    assert {positions - word for word in seen} == set(map(frozenset, combinations(positions, 4)))
    print("Verified both seven-bit branches and connectivity on 210 words per class.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions to run the checks.")
    verify_frontier()
    verify_exchanges()
