"""Exact value of reusing the same producer after an ambiguous program output."""
from fractions import Fraction as F
from itertools import combinations
from ..record import check


def partition(n):
    if not n:
        yield ()
    else:
        for tail in partition(n-1):
            for label in range(2+max(tail,default=-1)):
                yield (*tail,label)


def analytic(k,c,l,q):
    check(1<=l<=c<=k and k>=2 and 0<=q<=1,"wrong channel")
    b = (1-q)/(k-1)
    if q>=b:
        return b+(q-b)*l/c
    return F(1,k) if c==k and l==1 else b


def tickets(k,ids,pct,blocks):
    # For each request, every consistent producer contributes integer weight.
    cells = {}
    for z in ids:
        row = cells.setdefault(blocks[z],[0]*k)
        for t in range(k):
            row[t] += pct*(k-1) if t==z else 100-pct
    total = sum(sum(a) for a in cells.values())
    check(total==100*(k-1)*len(ids),"incorrect support")
    return F(sum(max(a) for a in cells.values()),total)


def verify():
    number = 0
    for k in (2,3,4):
        for c in range(1,k+1):
            for ids in combinations(range(k),c):
                for blocks in partition(k):
                    l = len({blocks[i] for i in ids})
                    for pct in range(101):
                        a = tickets(k,ids,pct,blocks)
                        b = analytic(k,c,l,F(pct,100))
                        check(a==b,"information mismatch")
                        number += 1
    check(number==101*(3*2+7*5+15*15),"partition count")
    return number


if __name__=="__main__":
    print("Checked",verify(),"finite cases for revealing another output.")
