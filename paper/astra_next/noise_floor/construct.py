"""An exact random four-position scheme that can be silent on every planned repeat."""
from collections import Counter
from itertools import combinations, product

from ..record import check
from .fit import BITS, REPEATED

# Positions and prefixes here refer to agreement bits in the canonical deck.
# Read positions 1 and 2 and the chosen pair, all one based.
PAIRS = ((5, 6), (5, 7), (6, 7), (6, 9))
# For each prefix the four entries specify the flip at tail values 00, 01, 10, 11.
LOOKUP = {
    "00": ("0100", "0110", "1110", "1000"),
    "01": ("0001", "0110", "1101", "0100"),
    "10": ("1000", "0110", "1011", "0010"),
    "11": ("0010", "0110", "0111", "0001"),
}


def flips(bits):
    return tuple(int(table[int(bits[i-1]+bits[j-1], 2)])
                 for table, (i, j) in zip(LOOKUP[bits[:2]], PAIRS, strict=True))


def family(bits):
    """Rectangle or diagonal with extra point in the minority four-set."""
    minority = "1" if bits.count("1") == 4 else "0"
    x = [divmod(i, 3) for i in range(9) if bits[i] == minority]
    m = 2 if len(x) == 4 else 3
    return len({a for a, b in x}) == len({b for a, b in x}) == m


def verify():
    prefix = {BITS[i][:2]: i for i in REPEATED}
    check(set(prefix) == set(LOOKUP) and len(prefix) == 4, "repeat coverage")
    patterns = Counter()
    for i, bits in enumerate(BITS):
        row = flips(bits)
        check(sum(row) == (0 if i in REPEATED else 2), "wrong flip count")
        patterns["".join(map(str, row))] += 1
    for labels in product((0, 1), repeat=4):
        base = dict(zip(REPEATED, labels))
        for i, bits in enumerate(BITS):
            responses = [base[prefix[bits[:2]]]^f for f in flips(bits)]
            check((responses == [base[i]]*4 if i in base else sum(responses) == 2), "repeat law")

    # Each adaptive decision-tree leaf reached in at most three reads tests
    # a cylinder with at most three coordinates fixed.
    halves = [[s for s in BITS if family(s) == j] for j in (0, 1)]
    check([len(x) for x in halves] == [30, 30], "family sizes")
    check(all(BITS[i] in halves[0] for i in REPEATED), "mixed repeat families")
    count = 0
    for k in (1, 2, 3):
        for indices in combinations(range(10), k):
            tables = [Counter(tuple(bits[j] for j in indices) for bits in part) for part in halves]
            check(tables[0] == tables[1], "unequal projections")
            count += 1
    return dict(anchors=[i+1 for i in REPEATED], anchor_patterns=16, projections=count,
                flip_patterns=dict(sorted(patterns.items())), pairs=[list(x) for x in PAIRS],
                flips_by_prefix={k: list(v) for k, v in LOOKUP.items()})
