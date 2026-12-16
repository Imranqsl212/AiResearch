"""Incidence bounds for the unresolved intermediate depths. Run as a script."""
from functools import cache
from math import comb
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from critical import add, fits, max_hits, pareto, repeat

# No queried count above 50 enters any smaller recursive budget.
CAP = 50


@cache
def frontier(a, b, d, t):
    n = a + b + 2
    if a > b or (a == b and 2 * t > n):
        return pareto((y, x) for x, y in frontier(b, a, d, n - t))
    if d == 0:
        return ((1, 1),)
    out = []
    hi = min(CAP, comb(n, a + 2))
    for p in range(1, min(CAP, comb(n, a)) + 1):
        if not possible(a, b, d, t, p, hi):
            continue
        lo = 1
        while lo < hi:
            mid = (lo + hi) // 2
            if possible(a, b, d, t, p, mid):
                hi = mid
            else:
                lo = mid + 1
        out.append((p, lo))
        hi = lo - 1
        if not hi:
            break
    return tuple(out)


@cache
def group(a, b, d, lo=0, hi=10):
    if min(a, b) < 0 or a + b < d:
        return ()
    return pareto(pair for t in range(lo, min(hi, a + b + 2) + 1) for pair in frontier(a, b, d, t))


def single(n, d):
    # A graph on n available positions must have independence number at most k.
    k = n - 1 - d
    if k <= 0:
        return CAP + 1
    return (n * (n - k) + 2 * k - 1) // (2 * k)


def possible(a, b, d, t, p, q):
    n = a + b + 2
    if p + q < (2, 3, 4, 7, 10, 14, 15, 16)[d]:
        return False
    # The 14-row exclusions on ten bits are proved first. At t <= 3
    # or t >= 7 they come from this test using only depth-four children.
    if d == 5 and p + q == 14 and (n < 10 or t in (4, 5, 6)):
        return False
    if (p == 1 and q < single(b + 2, d)) or (q == 1 and p < single(a + 2, d)):
        return False
    if d == 2 and p == q == 2:
        return False
    if t == a + 1 and (n, d, p + q) in ((8, 3, 7), (9, 4, 10)):
        return False
    for v in (0, 1):
        count = t if v else n - t
        if not count:
            continue
        c, e = a - v, b - 1 + v
        if min(c, e) < 0:
            return False
        lo, hi = 0, n - 1
        if d >= 2:
            if not fits(add(group(a - 1, b, d - 1), group(c, e - 1, d - 2)), p, q):
                lo = t - v
            if not fits(add(group(a, b - 1, d - 1), group(c - 1, e, d - 2)), p, q):
                hi = t - v
        candidates = tuple((x, y) for x, y in group(c, e, d - 1, lo, hi) if x <= p and y <= q)
        low, high = max_hits(n, a, t)[p], max_hits(n, a + 2, t)[q]
        if not v:
            low += (n - t - a) * p
            high += (n - t - a - 2) * q
        if not fits(repeat(candidates, count), low, high):
            return False
    return True


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    for depth, bound in ((5, 15), (6, 19), (7, 33)):
        lower = [min((x + y for x, y in frontier(4, 4, depth, t)), default=CAP + 1) for t in range(11)]
        print("Depth", depth, "lower bounds by center weight", lower)
        assert min(lower) >= bound
