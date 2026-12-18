"""Finite sign-test scenarios for a replication with independent projects.

The sampling assumptions and effect sizes are hypothetical. This is not a
power estimate fitted to the present sample. Ties are excluded by design.
"""
from functools import lru_cache
from math import comb, fsum


@lru_cache(None)
def cutoff(m,alpha_denominator):
    """Largest lower-tail rejection count for a two-sided exact test."""
    cumulative = 0
    for i in range(m//2+1):
        cumulative += comb(m,i)
        # 2 * Pr(null <= i) <= 1 / alpha_denominator
        if 2*cumulative*alpha_denominator > 2**m:
            return i - 1
    raise ArithmeticError("invalid sign-test level")


@lru_cache(None)
def reject(m,win_pct,alpha_denominator):
    """Rejection probability conditional on m non-tied projects."""
    k = cutoff(m,alpha_denominator)
    if k<0:
        return 0.0
    a,b = win_pct,100-win_pct
    numerator = sum(comb(m,i)*(a**i*b**(m-i)+b**i*a**(m-i)) for i in range(k+1))
    return numerator/(100**m)


def chance(n,win_pct,tie_pct,alpha_denominator=40):
    if not (0<=n<=400 and 0<=win_pct<=100 and 0<=tie_pct<=100 and alpha_denominator>1):
        raise ValueError("invalid planning scenario")
    if not tie_pct:
        return reject(n,win_pct,alpha_denominator)
    total = 100**n
    return fsum((comb(n,m)*tie_pct**(n-m)*(100-tie_pct)**m/total) *
                reject(m,win_pct,alpha_denominator) for m in range(n+1))


def grid():
    counts = (3,7,15,30,60,100,150,200)
    table = []
    for alpha in (20,40):
        for ties in (0,25):
            for win in (50,65,75,85):
                table.append(dict(win_given_difference_pct=win,tie_pct=ties,
                    two_sided_alpha=1/alpha,
                    rejection_probabilities={str(n):round(chance(n,win,ties,alpha),6) for n in counts}))
    return dict(current_informative_projects=3,minimum_two_sided_p=2/2**3,
                unit="independent project",scenarios=table)
