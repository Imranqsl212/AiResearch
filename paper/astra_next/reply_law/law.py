"""Exact masses of the observed transcript under specified repeat-service nulls."""
from collections import Counter
from fractions import Fraction as F
from math import comb, prod


def optimum(b,limit):
    """Largest product of probabilities with a weighted upper constraint."""
    if min(b)<0 or limit<=0:
        raise ValueError("nonnegative weights and positive limit required")
    if sum(b)<=limit:
        return [F(1) for _ in b]
    # Solve sum(min(b_i,t)) == limit by linear interpolation within one interval.
    ordered = sorted(b)
    left = limit
    for i,x in enumerate(ordered):
        t = F(left,len(b)-i)
        if t<=x:
            break
        left -= x
    p = [min(F(1),t/v) if v else F(1) for v in b]
    verify(b,limit,p)
    return p


def verify(b,limit,p):
    """An AM–GM certificate. For feasible q, sum(q_i/p_i - 1) is nonpositive."""
    if len(b)!=len(p) or any(not 0<x<=1 for x in p):
        raise ValueError("invalid probabilities")
    if sum(a*x for a,x in zip(b,p))!=limit:
        raise ValueError("slack budget")
    free = {w*x for w,x in zip(b,p) if x<1}
    if len(free)!=1:
        raise ValueError("different interior products")
    t = next(iter(free))
    if t<=0 or any(w>t for w,x in zip(b,p) if x==1):
        raise ValueError("invalid threshold")


def grouped(weights,limit):
    p = optimum(weights,limit)
    return dict(weights={str(k):n for k,n in sorted(Counter(weights).items())},
                matched={str(k):str(x) for k,x in sorted(zip(weights,p))},
                mass=str(prod(p)))


def binomial(n,p,target):
    return sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(target,n+1))


def two_bounds(weights,limit,x,y,z):
    # One common repeat probability per context. Weighted AM-GM gives an upper
    # certificate using positive multipliers for the two separate mean limits.
    p = {(3,2):x,(2,3):y,(3,3):z}
    v = [p.get(key,F(1)) for key in weights]
    if any(q<0 or q>1 for q in v) or any(
            sum(k[i]*q for k,q in zip(weights,v))>limit for i in (0,1)):
        raise ValueError("infeasible shared repeat mass")
    a,b = (3/x-2/y)/5,(3/y-2/x)/5
    if min(a,b)<=0:
        raise ValueError("nonpositive dual multiplier")
    alpha = [a*i+b*j for i,j in weights]
    beta = [max(F(1),u) for u in alpha]
    n = len(weights)
    total = (a+b)*limit+sum((v-u) for u,v in zip(alpha,beta))
    return prod(v),(total/n)**n/prod(beta)


def joint(weights,limit):
    # Rational rounding on the feasible line, with a rational dual certificate.
    # The analytic optimum has y = (17+sqrt(673))/48.
    from math import isqrt
    k = 10**10
    y = (17+F(isqrt(673*k*k),k))/48
    x,z = (2+4*y)/7,20*(1-y)/3
    lo,hi = two_bounds(weights,limit,x,y,z)
    if not F(9,100)<lo<=hi<lo+F(1,10**10):
        raise ValueError("loose simultaneous bounds")
    # Round outwards to keep the data product small.
    return dict(x=str(x),y=str(y),z=str(z),scale=k,lower=int(lo*k),upper=-((-hi*k)//1))
