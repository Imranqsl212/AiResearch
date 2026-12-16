"""Exclude 180 equally likely histories with no double block."""

from itertools import combinations


def subsets(points, size):
    return tuple(map(frozenset, combinations(sorted(points), size)))


X = frozenset(range(10))
TRIPLES = subsets(X, 3)
BLOCKS = subsets(X, 4)


def omissions():
    """Every triple belongs to exactly one missing block."""
    triples = {b: frozenset(subsets(b, 3)) for b in BLOCKS}
    options = {t: [b for b in BLOCKS if t <= b] for t in TRIPLES}
    # Relabel the perfect matching given by the blocks through 0 and 1.
    seed = [frozenset((0, 1, i, i + 1)) for i in (2, 4, 6, 8)]

    def extend(free, chosen):
        if not free:
            yield chosen
            return
        t = next(t for t in TRIPLES if t in free)
        for b in options[t]:
            if triples[b] <= free:
                yield from extend(free - triples[b], chosen + [b])

    covered = {t for b in seed for t in triples[b]}
    yield from extend(set(TRIPLES) - covered, seed)


def constraints(missing):
    """Each mask names three present blocks that cannot all agree in color."""
    present = (b for b in BLOCKS if b not in missing)
    bit = {b: 1 << j for j, b in enumerate(present)}
    for a in missing:
        for x, y in combinations(sorted(X - a), 2):
            b = X - a - {x, y}
            if b in bit:
                for z in sorted(a):
                    t = a - {z}
                    yield bit[b] | bit[t | {x}] | bit[t | {y}]


def colorable(masks):
    def search(low, high):
        while True:
            old = low | high
            pivot = 0
            for mask in masks:
                if mask & low and mask & high:
                    continue
                free = mask & ~(low | high)
                if not free:
                    return False
                if free.bit_count() == 1:
                    if mask & low:
                        high |= free
                    else:
                        low |= free
                elif free.bit_count() == 2 or not pivot:
                    pivot = free & -free
            if old == low | high:
                break
        if not pivot:
            return True
        return search(low | pivot, high) or search(low, high | pivot)

    return search(1, 0)  # Interchange the colors to fix the first block.


def verify():
    count = 0
    for missing in omissions():
        count += 1
        masks = list(constraints(missing))
        if len(missing) != 30 or len(masks) != 1440 or any(m.bit_count() != 3 for m in masks):
            raise ValueError("Unexpected missing family or color constraints")
        if colorable(masks):
            raise ValueError("A coloring survived", missing)
    if count != 24:
        raise ValueError(count)
    print("24 missing families, 1440 constraints each, no colorings")


if __name__ == "__main__":
    verify()
