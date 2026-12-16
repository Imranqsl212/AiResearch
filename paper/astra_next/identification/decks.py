"""Generate and check the 4-vs-6 agreement schedules. No requests or model data."""

import argparse
import json
from itertools import combinations, product
from pathlib import Path


DEST = Path(__file__).with_suffix(".json")
POSITIONS = frozenset(range(10))


def path():
    """Six alternating rows, with a fresh pair of positions changed at each step."""
    active = {2, 3, 6, 7}
    yield active
    for i in range(0, 10, 2):
        active = active ^ {i, i + 1}
        yield active


def paired():
    """Expand each of five coordinates to two columns with the same indicator."""
    low = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3)]
    excluded = list(combinations(range(1, 5), 2))

    def expand(pair):
        return {2 * j + a for j in pair for a in (0, 1)}

    for yes, no in zip(low, excluded, strict=True):
        yield expand(yes)
        yield POSITIONS - expand(no)


def quadruples():
    """The nine points of a 3 by 3 torus, plus point 9 at infinity."""
    points = list(product(range(3), repeat=2))
    blocks = set()
    for x, y in points:
        # Index the point (x + u, y + v) modulo three.
        def at(u, v):
            return 3 * ((x + u) % 3) + ((y + v) % 3)

        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            blocks.add(tuple(sorted((at(0, 0), at(dx, dy), at(-dx, -dy), 9))))
        for radius_squared in (1, 2):
            circle = [at(u, v) for u, v in points if (u * u + v * v) % 3 == radius_squared]
            blocks.add(tuple(sorted(circle)))
    for block in sorted(blocks):
        yield set(block)
        yield POSITIONS - set(block)


def rows(name, sequence):
    result = []
    for i, active in enumerate(sequence, 1):
        if not active <= POSITIONS or len(active) not in (4, 6):
            raise ValueError("Invalid agreement positions")
        bits = "".join("1" if j in active else "0" for j in range(10))
        result.append(dict(id=f"{name}-{i:03}", bits=bits,
                           agreements=len(active), follow=len(active) == 6))
    if len({row["bits"] for row in result}) != len(result):
        raise ValueError("Duplicate row within schedule")
    return result


def schedules():
    plans = dict(path5=list(path())[:5], path6=path(), pair12=paired(), quad60=quadruples())
    return dict(version=1, decks={name: rows(name, seq) for name, seq in plans.items()})


def executed(requested, bits):
    """Return the one field to substitute in a fixed two-label prompt."""
    if not isinstance(requested, str) or len(requested) != 10 or set(requested) - set("AB"):
        raise ValueError("Expected ten requested A/B labels")
    if not isinstance(bits, str) or len(bits) != 10 or set(bits) - set("01"):
        raise ValueError("Expected ten agreement indicators")
    opposite = {"A": "B", "B": "A"}
    return "".join(r if b == "1" else opposite[r] for r, b in zip(requested, bits, strict=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate decks.json")
    data = schedules()
    text = json.dumps(data, indent=2) + "\n"
    if parser.parse_args().write:
        DEST.write_text(text, encoding="utf-8")
    if DEST.read_bytes() != text.encode("utf-8"):
        raise ValueError("decks.json differs from the generated schedule")
    print({key: len(value) for key, value in data["decks"].items()})
