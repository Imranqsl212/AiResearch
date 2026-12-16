"""Optimal limited-information policies for the browser, with no empirical replies."""
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path

from ..depth.design import schedules

ROOT = Path(__file__).resolve().parents[1]
LIMITS = (3, 4, 5, 6, 7, 8)


def words():
    choices = schedules()
    for key in ("fixed210", "full420", "bit210"):
        yield key, [f"{x:010b}"[::-1] for x in sorted(choices[key])]
    deck = json.loads((ROOT/"identification/decks.json").read_bytes())
    yield "quad60", [d["bits"] for d in deck["decks"]["quad60"]]
    balanced = json.loads((ROOT/"balanced_history/schedules.json").read_bytes())
    yield "cycle40", ["".join(str(int(x == y)) for x, y in zip(balanced["requested"], row, strict=True))
                      for row in balanced["blocks"]["cycle40"]]


def strategies(words):
    """Represent a tree by a column number and two child trees. Null ends the search."""
    n = len(words)
    if len(set(words)) != n or any(len(w) != 10 or set(w)-set("01") or w.count("1") not in (4, 6)
                                  for w in words):
        raise ValueError("unexpected history")
    rows = range(n)
    full = (1 << n)-1
    high = sum(1 << i for i in rows if words[i].count("1") == 6)
    mask = [sum(1 << i for i in rows if words[i][j] == "1") for j in range(10)]

    @lru_cache(None)
    def optimize(remaining, depth):
        high_n = (remaining & high).bit_count()
        low_n = remaining.bit_count()-high_n
        error, tree = min(high_n, low_n), None
        if depth and error:
            for j, column in enumerate(mask):
                a = remaining & column
                if not a or a == remaining:
                    continue
                n0, t0 = optimize(remaining ^ a, depth-1)
                n1, t1 = optimize(a, depth-1)
                if (n0+n1) < error:
                    error, tree = n0+n1, [j, t0, t1]
                    if error == 0:
                        break
        return error, tree

    integers = [int(w, 2) for w in words]
    signed = [1 if v.bit_count() == 6 else -1 for v in integers]

    def fixed(columns):
        projection = sum(1 << (9-j) for j in columns)
        votes = {}
        for value, sign in zip(integers, signed, strict=True):
            key = value & projection
            votes[key] = votes.get(key, 0) + sign
        return (n-sum(map(abs, votes.values())))//2

    choices = {}
    for k in LIMITS:
        misses, cols = min((fixed(cols), cols) for cols in combinations(range(10), k))
        lost, tree = optimize(full, k)
        choices[str(k)] = dict(fixed=list(cols), tree=tree, hits=[n-misses, n-lost])
    optimize.cache_clear()
    return dict(rows=words, choices=choices)


def plans():
    return {name: strategies(rows) for name, rows in words()}


if __name__ == "__main__":
    for label, record in plans().items():
        print(label, {k: v["hits"] for k, v in record["choices"].items()})
