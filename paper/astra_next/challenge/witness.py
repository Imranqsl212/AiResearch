"""Pair the eight-query one-error certificates with the sharp full design."""
import argparse
from fractions import Fraction
from functools import cache
from itertools import combinations
from pathlib import Path

from ..adaptive_once.witness import rows
from ..eight_min.witness import HISTORIES
from ..record import check, dump
from .design import ALPHA

OUT = Path(__file__).with_name("supports.json")


def audit(words,depth=8):
    check(type(depth) is int and 0<=depth<=9,'budget')
    words=tuple(sorted(words))
    n=len(words)
    check(len(set(words))==n and all(0<=x<1024 and x.bit_count() in (4,6) for x in words),
          "not a test on the two layers")
    all_rows=(1<<n)-1
    low=sum(1<<i for i,x in enumerate(words) if x.bit_count()==4)
    by_bit=[sum(1<<i for i,x in enumerate(words) if x>>j&1) for j in range(10)]

    # A leaf can classify all its entries except one i precisely when i
    # is the only row of its label there. Propagate all possible choices.
    @cache
    def visit(s,budget):
        a,b=s&low,s&~low
        minimum=min(a.bit_count(),b.bit_count())
        if minimum==0:
            return 0,0
        possible=(a if a.bit_count()==1 else 0) | (b if b.bit_count()==1 else 0)
        if budget:
            for column in by_bit:
                t=s&column
                if not t or t==s:
                    continue
                x,x_errors=visit(t,budget-1)
                if x>minimum:
                    continue
                y,y_errors=visit(s^t,budget-1)
                if x+y==0:
                    return 0,0
                if x+y==1:
                    possible |= x_errors|y_errors
                minimum=min(minimum,x+y)
        return minimum,possible

    fixed=[]
    fixed_soles=0
    for d in range(11):
        best=n
        for ids in combinations(range(10),d):
            mask=sum(1<<i for i in ids)
            partitions={}
            for i,x in enumerate(words):
                key=x&mask
                partitions[key]=partitions.get(key,0)|(1<<i)
            leaves=[visit(s,0) for s in partitions.values()]
            loss=sum(u for u,_ in leaves)
            best=min(best,loss)
            if d==depth and loss==1:
                fixed_soles |= sum(v for _,v in leaves)
        fixed.append(best)
    adaptive=[visit(all_rows,d)[0] for d in range(10)]+[0]
    sole=visit(all_rows,depth)[1]
    visit.cache_clear()
    def calls(loss):
        if loss==0:
            return None
        p=Fraction(n-loss,n)
        k=1
        while p**k>ALPHA:
            k+=1
        return k
    return dict(size=n,low=low.bit_count(),high=n-low.bit_count(),
                words=[format(x,"010b") for x in words],
                fixed=fixed,adaptive=adaptive,
                fixed_sole=fixed_soles.bit_count(),adaptive_sole=sole.bit_count(),
                fixed_perfect_calls=calls(fixed[depth]),adaptive_perfect_calls=calls(adaptive[depth]))


def maxima():
    result=[]
    for t in range(11):
        center=(1<<t)-1
        scores=[]
        for x in range(1024):
            if x.bit_count() not in (4,6):
                continue
            u=(center&x).bit_count()
            v=10-(center|x).bit_count()
            scores.append(3*u+2*v if x.bit_count()==4 else 2*u+3*v)
        result.append(sum(sorted(scores,reverse=True)[:97]))
    return result


def verify(write=False):
    data={"fixed":audit(HISTORIES),"adaptive":audit(rows(8)),
          "full":audit([x for x in range(1024) if x.bit_count() in (4,6)]),
          "largest_97":maxima()}
    check(data["largest_97"]==[1164,1442,1608,1657,1635,1699,1635,1657,1608,1442,1164],
          "available incidences")
    f,a,b=(data[k] for k in ("fixed","adaptive","full"))
    check(f["fixed_sole"]==24 and a["adaptive_sole"]==98,"sole errors")
    check((f["fixed_perfect_calls"],a["adaptive_perfect_calls"],b["adaptive_perfect_calls"])==
          (87,360,21),"perfect response threshold")
    check(f["adaptive"][5]==0 and b["fixed"]==b["adaptive"] and b["adaptive"][8]==70,
          "comparison")
    for r in (f,a,b):
        print(r["size"],"fixed",r["fixed"],"adaptive",r["adaptive"])
    blob=(dump(data)+"\n").encode()
    if write:
        OUT.write_bytes(blob)
    check(OUT.read_bytes()==blob,"test support drift")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    verify(p.parse_args().write)
