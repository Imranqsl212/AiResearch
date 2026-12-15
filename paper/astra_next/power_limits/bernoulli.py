"""Exact one-sided randomized binomial power for independent bounded observations."""
from functools import lru_cache
from fractions import Fraction as F
from math import comb

from ..record import check


def ratio(p):
    return p.numerator,p.denominator-p.numerator


def above(n,cut,p):
    """Common denominator, numerator of Pr(S>cut), numerator of Pr(S=cut)."""
    a,b = ratio(p)
    mass = comb(n,cut)*a**cut*b**(n-cut)
    cell = mass
    tail = 0
    for j in range(cut,n):
        cell = cell*(n-j)*a//((j+1)*b)
        tail += cell
    return (a+b)**n,tail,mass


def boundary(n,p):
    """Each accepted k has positive rejection probability. Reject partly at the cut."""
    a,b = ratio(p)
    norm = (a+b)**n
    cell = a**n
    tail = 0
    for k in range(n,0,-1):
        if (cell+tail)*40>=norm:
            return k,norm-40*tail,40*cell
        tail += cell
        cell = cell*b*k//((n-k+1)*a)
    raise ValueError("cut unsupported")


@lru_cache(maxsize=96)
def component(n,null=F(1,2),alt=F(21,40)):
    """Rounding produces Bernoulli probabilities null, alt at their boundaries."""
    cut,u,v = boundary(n,null)
    norm,tail,pivot = above(n,cut,alt)
    check(0<u<=v,"randomization")
    return cut,F(u,v),F(v*tail+u*pivot,norm*v)


def achieved(n):
    a = component(n)
    b = component(n,F(19,40),F(1,2))
    for (k,_,_),null,alt in [(a,F(1,2),F(21,40)),(b,F(19,40),F(1,2))]:
        check(n*null<=k-1 and k<=n*alt-1,"both tails need one-count clearance")
    return a,b,a[2]+b[2]-1
