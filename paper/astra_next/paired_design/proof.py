"""Finite witnesses and independent checks for the odd group calculation."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import comb

from ..record import check


def choose(n,k):
    for js in combinations(range(n),k):
        yield sum(1<<j for j in js)


def optimum(m,k):
    check(m>0 and m%2==1 and 0<=k<=m,"odd group and valid budget")
    if not k:
        return F(1,2)
    q = k-(k%2==0)
    return (1+F(comb(m//2,q//2)**2,comb(m,q)))/2


def count_likelihoods(m,k):
    # Total correct on each possible observed sample count, using the best class.
    t = sum(max(comb(h,k1)*comb(m-h,k-k1) for h in (m//2,m//2+1))
            for k1 in range(k+1))
    return F(t, 2*comb(m,k))


def copy(x,m,s):
    # Copy agreement bits into B, independently of the queried positions.
    return x | (((x<<s)&((1<<m)-1) | x>>(m-s))<<m)


def rows(m, shifts):
    return [copy(x,m,s) for a in (m//2,m//2+1) for x in choose(m,a) for s in shifts]


def hidden_pair(group,m):
    # A witness on one of two components. Change just the uncovered latent bit.
    check(group.bit_count()==m and 0<group%(1<<m)<(1<<m)-1, "mixed positions")
    for s in (0,1):
        for j in range(m):
            u = 1<<j
            if not (copy(u,m,s)&group):
                low = (1<<(m//2))-1
                if low&u:
                    low = low^u | (1<<(m//2))
                return copy(low,m,s),copy(low|u,m,s)
    raise ValueError("no hidden bit")


def direct(m, words):
    # Compute an unconstrained optimal adaptive classifier without revealing a component.
    n = len(words)
    cols = [sum(1<<i for i,v in enumerate(words) if v>>j&1) for j in range(2*m)]
    low = sum(1<<i for i,v in enumerate(words) if v.bit_count()==m-1)

    @lru_cache(None)
    def mistakes(mask,k):
        wrong = min((mask&low).bit_count(),(mask&~low).bit_count())
        if wrong and k:
            for col in cols:
                z = col&mask
                if z and z!=mask:
                    wrong = min(wrong, mistakes(z,k-1)+mistakes(mask^z,k-1))
                    if wrong==0:
                        break
        return wrong

    result = [1-F(mistakes((1<<n)-1,k),n) for k in range(m+1)]
    mistakes.cache_clear()
    return result


def rank(m):
    """Lower bound over the rationals from the rank of branch equations modulo two."""
    h = m//2
    domain = {x:i for i,x in enumerate(choose(m,h))}
    n = len(domain)
    basis = {}
    branches = 0
    for i,j in combinations([1<<u for u in range(m)],2):
        allowed = [v for v in choose(m,h-1) if not (v&(i|j))]
        for H in allowed:
            for G in allowed:
                if G&H:
                    continue
                # a(H+i)-a(H+j) = b(G+i)-b(G+j)
                row = ((1<<domain[H|i])^(1<<domain[H|j])^
                       (1<<(n+domain[G|i]))^(1<<(n+domain[G|j])))
                branches += 1
                while row:
                    p = row.bit_length()-1
                    if p not in basis:
                        basis[p] = row
                        break
                    row ^= basis[p]
    # A shared linear part and two intercepts, with one redundant intercept.
    check(2*n-len(basis)==m+1, "branch equation rank")
    return dict(states=n,rows=branches,rank=len(basis))


def verify(m):
    h = m//2
    check(h>0 and m==2*h+1,"odd group of at least three")
    data = rows(m,(0,1))
    allowed = set(data)
    check(len(allowed)==len(data)==4*comb(m,h),"disjoint support")
    count = 0
    for group in choose(2*m,m):
        if group in ((1<<m)-1,((1<<m)-1)<<m):
            continue
        low,high = hidden_pair(group,m)
        check(low in allowed and high in allowed and low.bit_count()==m-1
              and high.bit_count()==m+1 and (low^high)&group==0,"mixed witness")
        count += 1
    check(count==comb(2*m,m)-2,"mixed group count")
    ceiling = [optimum(m,k) for k in range(m+1)]
    check(ceiling[m-1]==1-F(h+1,2*m),"last query")
    check(ceiling==[count_likelihoods(m,k) for k in range(m+1)],"likelihoods")
    if m<=7:
        check(direct(m,data)==ceiling, "adaptive optimum")
    return dict(m=m,minimum=2*comb(m,h),mixed_minimum=len(data),sets_checked=count,
                last_read=str(ceiling[-2]),accuracy=list(map(str,ceiling)),linear_check=rank(m))
