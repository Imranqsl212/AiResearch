"""Construct the balanced log tests. No service or experiment inputs."""

import argparse
import json
from itertools import combinations
from pathlib import Path

REQUEST = "ABAABABBAB"
A = [i for i, x in enumerate(REQUEST) if x == "A"]
B = [i for i, x in enumerate(REQUEST) if x == "B"]
PATH = Path(__file__).with_name("schedules.json")


def execute(matches):
    swap = {"A": "B", "B": "A"}
    return "".join(x if i in matches else swap[x] for i, x in enumerate(REQUEST))


def paired(right, pin=None):
    # Position A[i] and position right[i] carry the same agreement bit.
    groups = [{a, b} for a, b in zip(A, right)]
    words = []
    for i, j in combinations(range(5), 2):
        minority = groups[i] | groups[j]
        for matches in (minority, set(range(10)) - minority):
            if pin is None or (pin[0] in matches) == pin[1]:
                words.append(execute(matches))
    return words


def construct():
    blocks = {}
    words = []
    for shift, name in zip((0, 3, 4), ("pair20", "cycle40", "cycle60")):
        words.extend(paired(B[shift:] + B[:shift]))
        blocks[name] = words.copy()

    # Two opposite orientations of a pinned test. Six words occur twice.
    blocks["weighted14"] = paired(B, (A[0], True)) + paired(B, (A[4], False))

    # A different pairing for three queries, with its time reversal.
    half = paired([9 - A[j] for j in (4, 3, 0, 2, 1)], (A[0], True))
    blocks["split20"] = half + [w[::-1] for w in half]

    # Both endpoints always agree. The other positions form four pairs.
    left, right = A[1:], [4, 6, 7, 1]

    def pinned(i, j):
        return execute({0, 9, left[i], right[j]})

    singles = [pinned(i, i) for i in range(4)]
    cycle = [(0, 1), (1, 2), (2, 3), (3, 0)]
    doubles = [
        execute({0, 9, left[i], right[i], left[j], right[j]})
        for i, j in cycle + [(0, 2), (1, 3)]
    ]
    blocks["ends8"] = singles + doubles[:4]
    blocks["ends10"] = singles + doubles
    blocks["ends12"] = singles + doubles + [pinned(0, 1), pinned(2, 3)]
    return {"requested": REQUEST, "blocks": blocks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    rendered = json.dumps(construct(), indent=2) + "\n"
    if args.write:
        PATH.write_text(rendered, encoding="utf-8")
    elif PATH.read_text(encoding="utf-8") != rendered:
        raise SystemExit("Saved schedules differ from the construction.")
    print("Verified construction of", PATH.name)
