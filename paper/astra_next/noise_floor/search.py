"""Generate exact certificates by pricing columns in a finite packing LP."""
from math import gcd

from ..record import check
from .fit import N, positions, fitter


def ratio_key(adj, step, i, j):
    """Whether row i precedes row j under the lexicographic ratio test."""
    a, b = adj[i], adj[j]
    u, v = step[i], step[j]
    left, right = sum(a)*v, sum(b)*u
    if left != right:
        return left < right
    for x, y in zip(a, b):
        if x*v != y*u:
            return x*v < y*u
    raise ValueError("basis inverse is singular")


def exact_div(x, y):
    q, r = divmod(x, y)
    check(r == 0, "nonintegral adjugate")
    return q


def optimize(labels, limit=2000):
    """Find optimal independent draws against depth-four trees.

    The LP maximizes total weight of error columns, keeping the mass on
    each history <= 1. Slacks have cost zero. Store the basis inverse
    as its integer adjugate divided by its positive determinant.
    """
    price = fitter(labels)
    if not price([1]*N)[0]:
        return None
    adj = [[int(i == j) for j in range(N)] for i in range(N)]
    det = 1
    basis = [None]*N
    for _ in range(limit):
        prices = [0]*N
        for v, r in zip(basis, adj):
            if v is not None:
                prices = [a+b for a, b in zip(prices, r)]
        if min(prices) < 0:
            new = None
            support = [prices.index(min(prices))]
        else:
            loss, new = price(prices)
            if loss >= det:
                mixture = [(sum(r), v) for v, r in zip(basis, adj) if v is not None and sum(r)]
                factor = gcd(det, *prices, *(w for w, v in mixture))
                return dict(bound=det//factor, total=sum(prices)//factor,
                            rows=[w//factor for w in prices],
                            trees=[[w//factor, [i+1 for i in positions(v)]] for w, v in sorted(mixture)])
            support = list(positions(new))
        step = [sum(r[i] for i in support) for r in adj]
        pivot = None
        for i, s in enumerate(step):
            if s > 0 and (pivot is None or ratio_key(adj, step, i, pivot)):
                pivot = i
        check(pivot is not None, "packing is unbounded")
        grow = step[pivot]
        row = adj[pivot]
        for i, r in enumerate(adj):
            if i == pivot:
                continue
            adj[i] = [exact_div(grow*x-step[i]*y, det) for x, y in zip(r, row)]
        det = grow
        basis[pivot] = new
        check(all(sum(r) >= 0 for r in adj), "negative basic variable")
    raise ValueError("pivot limit")
