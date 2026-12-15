"""Exact changes of paired means under total variation from equal weights."""
from fractions import Fraction as F
from itertools import combinations, pairwise
from typing import NamedTuple


class Cut(NamedTuple):
    radius: F
    attained: bool


def mean(values, weights):
    return sum(x * w for x, w in zip(values, weights, strict=True))


def pair(points, weights):
    return tuple(mean(axis, weights) for axis in zip(*points, strict=True))


def upper(scores):
    """Maxima at TV budgets k/n. Interpolate linearly between knots."""
    ordered = sorted(scores)
    n = len(ordered)
    knots = [sum(ordered) * F(1, n)]
    for donor in ordered[:-1]:
        knots.append(knots[-1] + (ordered[-1] - donor) * F(1, n))
    return knots


def extreme(scores, radius):
    """An attaining distribution for a linear maximum at this TV budget."""
    n = len(scores)
    weights = [F(1, n)] * n
    *donors, top = sorted(range(n), key=scores.__getitem__)
    for i in donors:
        moved = min(weights[i], radius)
        weights[i] -= moved
        weights[top] += moved
        radius -= moved
        if not radius:
            break
    return tuple(weights)


def crossing(scores, threshold, strict):
    """First possible >= or >. None means unreachable even at full TV."""
    curve = upper(scores)
    for k, value in enumerate(curve):
        if value > threshold or (value == threshold and not strict):
            if k == 0:
                return Cut(F(0), True)
            start = curve[k - 1]
            part = (threshold - start) / (value - start)
            return Cut((k - 1 + part) / len(curve), not strict)
    return None


def normals(points):
    """All changes of rank in a*P + (1-a)*R, including the two axes."""
    knots = {F(0), F(1)}
    for (p, r), (q, s) in combinations(points, 2):
        if (p - q) * (r - s) < 0:
            knots.add(F(s - r, p - q + s - r))
    return sorted(knots)


def project(points, a):
    return [a*p + (1-a)*r for p, r in points]


def meet(points, preservation, repair):
    """First budget allowing P >= preservation AND R > repair."""
    cuts = []
    for a in normals(points):
        target = a*preservation + (1-a)*repair
        cut = crossing(project(points, a), target, strict=a < 1)
        if cut is None:
            return None
        cuts.append(cut)
    radius = max(c.radius for c in cuts)
    return Cut(radius, all(c.attained for c in cuts if c.radius == radius))


def miss(points, preservation, repair):
    """First budget allowing P < preservation OR R <= repair, and which axis."""
    options = []
    for i, limit in enumerate((preservation, repair)):
        cut = crossing([-point[i] for point in points], -limit, strict=i == 0)
        if cut is not None:
            options.append((cut, i))
    return min(options, key=lambda x: (x[0].radius, not x[0].attained), default=(None, None))


def frontier(points, radius, preservation):
    """Maximize R with P >= preservation, including equality for limit witnesses."""
    previous = None
    for left, right in pairwise(normals(points)):
        weights = extreme(project(points, (left + right) / 2), radius)
        p, _ = pair(points, weights)
        if p >= preservation:
            if previous is None or p == preservation:
                return weights
            # Both neighbors maximize the same score at the intervening knot.
            old_p, old_weights = previous
            share = (preservation - old_p) / (p - old_p)
            return tuple(x + share*(y - x) for x, y in zip(old_weights, weights, strict=True))
        previous = p, weights
    return None
