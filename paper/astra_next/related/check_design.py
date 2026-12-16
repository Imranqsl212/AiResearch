"""Check source-to-deck correspondences, independently of the optimal-tree solver.

Run from the checkout root with
    python3 -B -m paper.astra_next.related.check_design
Uses only the standard library, local schedules and saved certificates.
"""
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path

from ..identification.score import schedules


def require(test, what):
    if not test:
        raise ValueError(what)


def matchings(points):
    """All perfect matchings of an even-sized set."""
    if not points:
        yield frozenset()
        return
    x = min(points)
    for y in sorted(points - {x}):
        for rest in matchings(points - {x, y}):
            yield rest | {frozenset((x, y))}


def published_partition():
    # Brier and Bryant (2021), p. 118. Each triple denotes the triangle
    # containing vertex 1. Its complement gives the second triangle.
    vertices = set(range(1, 7))
    edges = [frozenset(e) for e in combinations(vertices, 2)]
    factors = {}
    for letter, digits in zip("abcdefghij", "123 156 126 145 125 146 124 135 136 134".split()):
        triangle = set(map(int, digits))
        factors[letter] = {e for e in edges if e <= triangle or e.isdisjoint(triangle)}
    edge_blocks = {frozenset(v for v, es in factors.items() if e in es) for e in edges}
    matching_blocks = {frozenset(v for v, es in factors.items() if es.isdisjoint(f))
                       for f in matchings(vertices)}
    return edge_blocks, matching_blocks


def check_partition(decks):
    # Map column number to Brier and Bryant's letter. This map is our check.
    letters = "abcdfigjeh"
    def blocks(deck, high):
        return {frozenset(letters[j] for j, x in enumerate(r["bits"]) if int(x) != high)
                for r in deck if r["follow"] == high}

    edge, matching = published_partition()
    require(len(edge) == len(matching) == 15 and edge.isdisjoint(matching), "partition")
    for high, family in ((False, edge), (True, matching)):
        require(blocks(decks["half30"], high) == family, "half30 correspondence")
        require(blocks(decks["quad60"], high) == edge | matching, "quad60 correspondence")
    print("K6 partition matches both schedules under", letters)


def check_spectrum():
    # Ghareghani et al., arXiv:0902.4367v4, §5.2, first display.
    eigenvalues = [sum((-1)**(2 - i) * comb(4 - i, 2 - i) * comb(4 - j, i)
                       * comb(6 + i - j, i) for i in range(3)) for j in range(5)]
    multiplicities = [comb(10, j) - (comb(10, j - 1) if j else 0) for j in range(5)]
    source = Path(__file__).resolve().parents[1] / "identification" / "certificates.json"
    require(eigenvalues == json.loads(source.read_bytes())["tie_coefficients"], "coefficients")
    require(all(eigenvalues) and sum(multiplicities) == 210, "rank")
    print("Intersection-two spectrum (value, multiplicity)", list(zip(eigenvalues, multiplicities)))


def check_coverage(decks):
    for name, strength in (("half30", 3), ("quad60", 4)):
        for k in (strength, strength + 1):
            sizes = Counter(len({tuple(row["bits"][i] for i in cols) for row in decks[name]})
                            for cols in combinations(range(10), k))
            require((min(sizes) == 2**k) == (k == strength), "binary covering strength")
            print(name, "k =", k, "distinct patterns -> number of projections", dict(sorted(sizes.items())))


if __name__ == "__main__":
    local = schedules()
    check_partition(local)
    check_spectrum()
    check_coverage(local)
