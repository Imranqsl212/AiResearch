"""Expected and realized retention controls for the balanced transfer design."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from ..record import check

GAIN=F(1,20)
MARGINS=(GAIN,GAIN/2)
LEVELS=(F(0),GAIN,2*GAIN,4*GAIN,F(1,2),F(1))
FAULT=tuple(F(i,10) for i in (9,6,5,4,1))
HIT=2*sum(b*b for b in FAULT)/len(FAULT)
SIGNALS={"blind":((F(1),F(1)),),
         "one_card":((1-HIT,HIT),(HIT,1-HIT)),
         "full_b":tuple(((1-b)*F(2,5),b*F(2,5)) for b in FAULT)}


def probability(v):
    check(type(v) in (int,F) and 0<=v<=1,"expected exact probability")
    return F(v)


def inputs(s,r):
    s,r=map(probability,(s,r))
    check(s+r<=1,"incompatible outcomes")
    return s,r


def threshold(s,r,margin,gain=GAIN):
    s,r=inputs(s,r)
    loss=1-s
    gain,margin=map(probability,(gain,margin))
    check(gain>0 and margin>0,"positive thresholds")
    if loss<gain or gain*r>=margin*loss:
        return None
    return gain/loss,min(F(1),margin/r) if r else F(1),r<margin


def hold(s,r,q):
    s,r=inputs(s,r)
    q=probability(q)
    return q*(1-s),-q*r


@lru_cache(maxsize=None,typed=True)
def pass_chance(n,d,f,q,margin,gain=GAIN):
    """One independent veto per proposal shared across its five rates."""
    check(all(type(k) is int and k>=0 for k in (n,d,f)) and n>0 and d+f<=n,"counts")
    q,margin,gain=map(probability,(q,margin,gain))
    check(gain>0 and margin>0,"positive thresholds")
    # Only vetoes on changed behavior affect preservation. Compute joint
    # tails exactly as an integer numerator with a common denominator.
    a,b=q.numerator,q.denominator-q.numerator
    def outcome(k,i):
        return comb(k,i)*a**i*b**(k-i)
    favorable=sum(outcome(d,i)*outcome(f,j)
                  for i in range(d+1) if i<n*margin
                  for j in range(f+1) if i+j>=n*gain)
    return F(favorable,q.denominator**(d+f))


def repair_limits(s,r,p):
    """Common release probabilities in decreasing signal likelihood ratio."""
    s,r=inputs(s,r)
    check(type(p) in (F,int),"expected exact target")
    if not s<=p<=1:
        return None
    cap=(1-p)/(1-s) if s<1 else F(0)
    limits={}
    for name,bins in SIGNALS.items():
        rest=cap
        score=F()
        for working,faulty in bins:
            take=min(working,rest)
            score+=r*faulty*take/working
            rest-=take
        check(rest==0 and 0<=score<=r,"allocation")
        limits[name]=score
    check(limits["blind"]<=limits["one_card"]<=limits["full_b"],"information ordering")
    return limits


def encode(item):
    if isinstance(item,F):
        return str(item)
    if isinstance(item,dict):
        return {str(k):encode(v) for k,v in item.items()}
    if isinstance(item,(list,tuple)):
        return list(map(encode,item))
    return item
