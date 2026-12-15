"""An explicit 12 + 12 test. All calculations use only the Python standard library."""
from collections import Counter
from functools import cache
from itertools import combinations


# Point i has place value 2**i. The first side codes one-sets, the
# second side codes zero-sets. The high histories are their complements.
LOW = (92, 216, 29, 792, 356, 344, 340, 326, 332, 284, 649, 657)
HIGH = (354, 664, 102, 153, 674, 537, 294, 163, 547, 673, 643, 705)
FULL = (1 << 10) - 1
HISTORIES = LOW + tuple(FULL ^ x for x in HIGH)
ONES = [sum(1 << j for j, x in enumerate(HISTORIES) if x >> i & 1) for i in range(10)]


def fixed(mask):
    labels = [Counter(x & mask for x in part) for part in (HISTORIES[:12], HISTORIES[12:])]
    return sum((labels[0] & labels[1]).values())


@cache
def adaptive(rows, depth):
    low = (rows & 4095).bit_count()
    high = rows.bit_count() - low
    if not low or not high or not depth:
        return min(low, high)
    return min(adaptive(rows & field, depth - 1) + adaptive(rows & ~field, depth - 1)
               for field in ONES if 0 < rows & field < rows)


def verify():
    if not __debug__:
        raise ValueError("Use a Python interpreter with checks enabled")
    assert len(set(HISTORIES)) == 24 and len(LOW) == len(HIGH) == 12
    assert all(0 < x <= FULL and x.bit_count() == 4 for x in LOW+HIGH)
    omitted = Counter(FULL ^ l ^ h for l in LOW for h in HIGH if not l & h)
    pairs = {1 << i | 1 << j for i,j in combinations(range(10), 2)}
    assert set(omitted) == pairs
    assert all(fixed(FULL ^ pair) == omitted[pair] for pair in pairs)
    assert {pair: n for pair,n in omitted.items() if n > 1} == {24: 2}
    print("24 rows, 12 per label. 44 omissions force one error each, {3,4} forces two.")
    print("reads    fixed    adaptive")
    expected_fixed = [12,8,7,6,4,3,2,1,1,0,0]
    expected_adaptive = [12,8,6,4,1,0,0,0,0,0,0]
    for d in range(11):
        f = min(fixed(sum(1 << i for i in loc)) for loc in combinations(range(10),d))
        a = adaptive((1 << 24)-1, d)
        assert (f,a)==(expected_fixed[d],expected_adaptive[d])
        print(f"{d:>5} {f:>8} {a:>11}")


if __name__=="__main__":
    verify()
