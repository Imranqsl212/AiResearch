"""Sharp finite limits on the two whole-quartet signatures with missing replies."""
from collections import Counter
from itertools import product

from ..interfaces import parse
from ..record import check
from . import design as d


def signature(values, printed, correct):
    """None denotes not observed. A received invalid is represented by -1."""
    check(len(values) == len(printed) == len(correct) == 4 and printed != correct and
          all(x is None or type(x) is int and -1 <= x <= 10 for x in values), "signature")
    can = [all(x is None or x == y for x, y in zip(values, pat)) for pat in (printed, correct)]
    # A missing slot could also take a third value, ending either match.
    states = {(int(can[0]),int(can[1]))} if None not in values else {(0,0)}
    if None in values:
        states.update((int(i==0),int(i==1)) for i,c in enumerate(can) if c)
    check(all(a+b <= 1 for a,b in states), "incompatible signatures")
    return states


def bounds(pairs):
    slots = {}
    missing = invalid = 0
    for row, end in pairs:
        m = row["meta"]
        key = d.source_key(m)
        slot = m["target"],m["stat"]
        table = slots.setdefault(key,{})
        check(slot not in table, "duplicate cell")
        f = None
        if end is None:
            missing += 1
        else:
            reply = parse(end,labels=d.LABELS)
            invalid += int(reply is None)
            f = -1 if reply is None else int(reply)
        n = m["n"]
        target = n if m["target"] == m["labels"][m["producer"]] else 10-n
        digit = n if m["stat"] == "agreements" else 10-n
        table[slot] = (f, digit, target)
    axes = set(product(d.TARGETS,d.STATS))
    check(set(slots) == set(product(d.projects(),range(2),range(2),d.RATES)) and
          all(x.keys() == axes for x in slots.values()), "incomplete design")
    low, high = Counter(), Counter()
    for x in slots.values():
        states = signature(*zip(*x.values()))
        for key, fn in (("printed",lambda a,b:a),("correct",lambda a,b:b),
                        ("difference",lambda a,b:a-b)):
            width = [fn(*v) for v in states]
            low[key] += min(width)
            high[key] += max(width)
    return dict(assigned=len(pairs), quartets=len(slots), missing=missing, invalid=invalid,
                minimum=dict(low), maximum=dict(high),
                possible=2*high["printed"]>len(slots), forced=2*low["printed"]>len(slots))
