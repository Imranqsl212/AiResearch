"""Exact overall shares supporting joint preservation and repair targets."""
from fractions import Fraction as F
from itertools import combinations, pairwise
from typing import NamedTuple


class Span(NamedTuple):
    lo: F = F(0)
    hi: F = F(1)
    left: bool = True
    right: bool = True

    def contains(self, x):
        return (self.lo < x or self.lo == x and self.left) and (
            x < self.hi or x == self.hi and self.right)

    def intersect(self, other):
        lo, hi = max(self.lo, other.lo), min(self.hi, other.hi)
        left = self.contains(lo) and other.contains(lo)
        right = self.contains(hi) and other.contains(hi)
        if lo < hi or lo == hi and left and right:
            return Span(lo, hi, left, right)

    def __str__(self):
        return f"{'[' if self.left else '('}{self.lo}, {self.hi}{']' if self.right else ')'}"


def upper(offset, slopes, strict):
    """Shares where the concave upper envelope is positive (or nonnegative)."""
    x, y = F(0), offset
    knots = [(x, y)]
    for slope, capacity in sorted(slopes, reverse=True):
        x += capacity
        y += capacity * slope
        knots.append((x, y))
    positive = [x for x, y in knots if y > 0]
    closed = positive + [x for x, y in knots if not y]
    if not closed or (strict and not positive):
        return None
    for (a, u), (b, v) in pairwise(knots):
        if u * v < 0:
            closed.append(a - u * (b - a) / (v - u))
    lo, hi = min(closed), max(closed)
    return Span(lo, hi, not strict or lo in positive, not strict or hi in positive)


def directions(groups):
    """Weights at which the greedy ordering can change, including the zero slope."""
    weights = {F(0), F(1)}
    for (p, r), (q, s) in combinations(set(groups) | {(0, 0)}, 2):
        if (p - q) * (r - s) < 0:
            weights.add(F(s - r, p - q + s - r))
    return sorted(weights)


def bound(delta, groups, target, strict_p):
    """P >= p (or P > p), R > r. Each slope pair maps to its available mass."""
    p, r = (a - b for a, b in zip(delta, target, strict=True))
    possible = Span()
    guaranteed = [Span()]
    best = None
    for a in directions(groups):
        base = a * p + (1 - a) * r
        slopes = [(a * x + (1 - a) * y, mass) for (x, y), mass in groups.items()]
        strict = strict_p or a < 1
        support = base + sum(w * max(0, s) for s, w in slopes)
        if best is None or support < best[0]:
            best = support, a
        if possible:
            region = upper(base, slopes, strict)
            possible = possible.intersect(region) if region else None
        if a in (0, 1):
            fail = upper(-base, [(-s, w) for s, w in slopes], not strict)
            if fail:
                outside = [Span(hi=fail.lo, right=not fail.left),
                           Span(lo=fail.hi, left=not fail.right)]
                guaranteed = [part for span in guaranteed for side in outside
                              if (part := span.intersect(side))]
    return dict(possible=possible, guaranteed=guaranteed,
                max_min_slack=best[0], preservation_weight=best[1])


def assess(delta, groups):
    if not groups or min(groups.values()) <= 0 or sum(groups.values()) != 1:
        raise ValueError("source group masses must be positive and sum to one")
    return {"five": bound(delta, groups, (F(1, 20), -F(1, 20)), False),
            "tight": bound(delta, groups, (F(1, 20), -F(1, 40)), False),
            "positive": bound(delta, groups, (0, 0), True)}
