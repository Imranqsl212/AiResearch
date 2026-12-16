"""Integer verifier for minimax row weights. No simplex or numerical tolerance."""
from fractions import Fraction
from functools import lru_cache

from ..record import check
from .fit import BITS, N, exact_fit


def lower(labels, weights):
    """Maximize total absolute signed leaf weight, independently of the optimizer."""
    signed = [w if labels >> i & 1 else -w for i, w in enumerate(weights)]

    @lru_cache(None)
    def excess(rows, remaining):
        best = abs(sum(signed[i] for i in rows))
        limit = sum(weights[i] for i in rows)
        if remaining and best < limit:
            for col in range(10):
                yes = tuple(i for i in rows if BITS[i][col] == "1")
                if not yes or yes == rows:
                    continue
                no = tuple(i for i in rows if BITS[i][col] == "0")
                best = max(best, excess(yes, remaining-1) + excess(no, remaining-1))
                if best == limit:
                    break
        return best

    gap = sum(weights) - excess(tuple(i for i in range(N) if weights[i]), 4)
    excess.cache_clear()
    check(gap >= 0 and not gap % 2, "invalid weighted margin")
    return gap // 2


def check_game(labels, certificate):
    check(set(certificate) == {"bound", "total", "rows", "trees"}, "certificate shape")
    bound, total = certificate["bound"], certificate["total"]
    weights, trees = certificate["rows"], certificate["trees"]
    check(type(bound) is type(total) is int and 0 < bound <= total, "invalid game value")
    check(len(weights) == N and all(type(w) is int and w >= 0 for w in weights), "invalid weights")
    check(sum(weights) == total, "wrong audit mass")
    check(lower(labels, weights) == bound, "auditor guarantee fails")
    # Each listed error mask must be realized by an actual decision tree.
    exposure = [0]*N
    mass = 0
    for weight, errors in trees:
        check(type(weight) is int and weight > 0, "invalid strategy weight")
        check(all(type(i) is int and 1 <= i <= N for i in errors), "invalid history")
        check(errors == sorted(set(errors)), "repeated or unordered history")
        alternate = labels ^ sum(1 << (i-1) for i in errors)
        check(exact_fit(alternate), "infeasible fitted tree")
        mass += weight
        for i in errors:
            exposure[i-1] += weight
    check(mass == total, "wrong strategy mass")
    check(max(exposure) == bound, "responder guarantee fails")
    return Fraction(bound, total)


def draws(rate, inverse_alpha):
    """Fewest fresh independent draws needed to reach the all-match bound."""
    check(type(rate) is Fraction and 0 <= rate <= 1, "rate")
    check(type(inverse_alpha) is int and inverse_alpha > 1, "confidence level")
    if rate == 0:
        return None
    # Integer comparison, with no floating-point log at a boundary.
    left, right = inverse_alpha, 1
    n = 0
    while left > right:
        left *= rate.denominator - rate.numerator
        right *= rate.denominator
        n += 1
    return n
