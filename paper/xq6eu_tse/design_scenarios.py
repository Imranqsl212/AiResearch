"""Decision probabilities for hypothetical two-point project distributions.

Inputs are design constants. This module neither reads nor simulates model
answers. Percentiles of the empirical law, random Monte Carlo ranks and two
specified deterministic seeded orders are distinct calculations.
"""
from __future__ import annotations

import argparse
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from pathlib import Path
from random import Random
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from records import HERE, render, require, tabulate

RANKS=(250,9750)
M=10000
N=(30,60,120)
A=(F(1,10),F(2,10),F(3,10))
MEANS=(F(0),F(1,20),F(1,10))
TESTS=("direction","benchmark","negative")


def decimal(x):
    return D(x.numerator)/x.denominator


@lru_cache(maxsize=1024)
def pmf(n,p):
    require(0<=p<=1 and n>0,"two-point distribution")
    x,y=p.numerator,p.denominator
    out=tuple(F(comb(n,i)*x**i*(y-x)**(n-i),y**n) for i in range(n+1))
    require(sum(out)==1,"probability mass")
    return out


@lru_cache(maxsize=4096)
def binomial_tail(p,limit,n=M):
    """P(Bin(n,p) <= limit), with two independent directions of summation."""
    require(0<=p<=1 and 0<=limit<n,"tail arguments")
    if p==0 or p==1:
        return D(1-int(p))
    with localcontext() as ctx:
        ctx.prec=65
        ctx.Emin,ctx.Emax=-10000000,10000000
        # Convert both probabilities independently to retain tiny mass near one.
        x,y=decimal(p),decimal(1-p)
        term=y**n
        total=term
        for j in range(1,limit+1):
            term=term*x*(n-j+1)/(y*j)
            total+=term
        other=D(comb(n,limit))*(x**limit)*(y**(n-limit))
        term=other
        for j in range(limit,0,-1):
            term=term*y*j/(x*(n-j+1))
            other+=term
        require(abs(other-total)<=D("1e-53")*max(total,other)
                and min(other,total)>=0 and total<=1+D("1e-53"),"tail recurrence")
        return min(total,D(1))


def contrast(n,a,count):
    return a*F(2*count-n,n)


def decide(low,high):
    return (low>0,low>=F(1,20),high<0)


def rank(values,weights,p):
    seen=F()
    for x,w in zip(values,weights,strict=True):
        seen+=w
        if seen>=p:
            return x
    raise ValueError("quantile")


@lru_cache(maxsize=1024)
def conditional(n,a,positive):
    """Given the observed number of +a projects, integrate the resampling law."""
    probs=pmf(n,F(positive,n))
    values=[contrast(n,a,b) for b in range(n+1)]
    sides=[sum((w for x,w in zip(values,probs,strict=True) if flag(x)),F())
           for flag in (lambda x:x<=0,lambda x:x<F(1,20),lambda x:x>=0)]
    ideal=decide(rank(values,probs,F(1,40)),rank(values,probs,F(39,40)))
    require(ideal==(sides[0]<F(1,40),sides[1]<F(1,40),sides[2]<=F(1,40)),"discrete boundary")
    finite=tuple(binomial_tail(p,m) for p,m in zip(sides,(249,249,250),strict=True))
    require(finite[1]<=finite[0]+D("1e-50"),"direction prerequisite")
    return ideal,finite


def seeded(n=30):
    """Share the registered index vectors across both fixed order examples."""
    random=Random(20261222)
    counts=[[] for _ in range(n+1)]
    for _ in range(M):
        freq=[0]*n
        for _ in range(n):
            freq[random.randrange(n)]+=1
        hits=0
        counts[0].append(0)
        for i,v in enumerate(freq,1):
            hits+=v
            counts[i].append(hits)
    orders={}
    for label in ("first","last"):
        bounds=[]
        for k in range(n+1):
            xs=counts[k] if label=="first" else [n-j for j in counts[n-k]]
            xs=sorted(xs)
            bounds.append(tuple(xs[j-1] for j in RANKS))
        orders[label]=bounds
    return orders


def rules(n,a,orders):
    total={}
    for i in range(n+1):
        ideal,integrated=conditional(n,a,i)
        current=dict(exact_law=ideal,finite_draws=integrated)
        for label,bounds in orders.items():
            current[label]=decide(*(contrast(n,a,x) for x in bounds[i]))
        total[i]=current
    return total


def percent(p):
    return format((100*p).quantize(D("0.00000001")),"f")


def run():
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11),"CPython 3.11")
    scenarios=[]
    thresholds=[]
    with localcontext() as ctx:
        ctx.prec=60
        ctx.Emin,ctx.Emax=-10000000,10000000
        for n in N:
            orders=seeded(n) if n==30 else {}
            for a in A:
                paths=rules(n,a,orders)
                for rule in paths[0]:
                    for target in MEANS:
                        p=(a+target)/(2*a)
                        require(a*(2*p-1)==target and 0<=p<=1,"hypothetical mean")
                        law=pmf(n,p)
                        estimates=[]
                        for j,tag in enumerate(TESTS):
                            vals=[D(paths[i][rule][j]) for i in range(n+1)]
                            # Forward/backward tail sums can differ at the 62nd
                            # decimal near one. Keep the values unaltered.
                            check=vals[::-1] if tag=="negative" else vals
                            require(all(x<=y+D("1e-53") for x,y in zip(check,check[1:])),"count monotonicity")
                            if rule!="finite_draws" and target==0:
                                hits=[i for i,v in enumerate(vals) if v]
                                thresholds.append(dict(n=n,amplitude_pp=int(100*a),method=rule,
                                                       event=tag,min_positive=min(hits),max_positive=max(hits)))
                            v=sum((decimal(w)*x for w,x in zip(law,vals,strict=True)),D())
                            estimates.append(v)
                        d,b,neg=estimates
                        require(b<=d+D("1e-50") and d+neg<=1+D("1e-50"),"disjoint decisions")
                        scenarios.append(dict(n=n,amplitude_pp=int(100*a),mean_pp=int(100*target),
                                 p_positive=str(p),method=rule,direction_pct=percent(d),
                                 benchmark_pct=percent(b),negative_pct=percent(neg),
                                 inconclusive_pct=percent(max(D(),1-d-neg))))
    return scenarios,thresholds


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    scenarios,thresholds=run()
    for name,rows in (("design_scenarios",scenarios),("design_thresholds",thresholds)):
        render(HERE/"results"/(name+".csv"),tabulate(rows),args.write)
    print(len(scenarios),"hypothetical decision scenarios,",len(thresholds),"ordered decision rules.")
    print("No stored observations enter this calculation.")


if __name__=="__main__":
    main()
