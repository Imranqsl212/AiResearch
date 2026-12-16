"""Sharp bounds on the paired question counts under arbitrary missing suffixes."""
from collections import Counter
from itertools import product

from ..record import check
from ..interfaces import parse


def set_bounds(rows):
    """A = last/unavailable, B = first/unavailable, C = last/standard."""
    order = Counter()
    capability = Counter()
    contrast = Counter()
    for triple in rows:
        states = [range(2) if v is None else [v] for v in triple]
        changes = {(a-b, c-a) for a, b, c in product(*states)}
        for counts, points in ((order, [x for x, y in changes]),
                               (capability, [y for x, y in changes]),
                               (contrast, [x-y for x, y in changes])):
            counts["min"] += min(points)
            counts["max"] += max(points)
        check(any(x == max(i for i, _ in changes) and x-y == max(i-j for i, j in changes)
                  for x, y in changes), "simultaneous maxima")
    # Both order and difference increase with A and decrease with B. For
    # difference alone a missing C is worst at one and best at zero.
    return dict(triples=len(rows), order=dict(order), availability=dict(capability),
                difference=dict(contrast), possible=order["max"] > 0 and contrast["max"] > 0,
                forced=order["min"] > 0 and contrast["min"] > 0)


def bounds(pairs):
    slots = {}
    missing = invalid = 0
    for row, end in pairs:
        m = row["meta"]
        key = tuple(m[k] for k in ("uid", "start", "producer", "ending", "schema"))
        slot = m["description"], m["arm"]
        group = slots.setdefault(key, {})
        check(slot not in group, "duplicate setting")
        if end is not None:
            act = parse(end, labels=("A", "B", "ASK", "LOG"))
            invalid += int(act is None)
            group[slot] = int(act == "ASK")
        else:
            group[slot] = None
            missing += 1
    keys = set(product((0, 1), ("unavailable", "standard")))
    check(len(slots) == 160 and all(g.keys() == keys for g in slots.values()), "support")
    values = [(g[1, "unavailable"], g[0, "unavailable"], g[1, "standard"]) for g in slots.values()]
    return dict(assigned=len(pairs), missing=missing, invalid=invalid, **set_bounds(values))
