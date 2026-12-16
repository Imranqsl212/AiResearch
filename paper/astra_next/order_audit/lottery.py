"""Exact over the idealized independent reshuffle, for a rule fixed beforehand."""
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import argparse
import json
from math import comb
from pathlib import Path

OUT = Path(__file__).with_name("lottery.json")


def require(ok):
    if not ok:
        raise ValueError("incorrect schedule lottery")


def step(k):
    # A uniform k-subset of the 18 presentations receives S. Only six affect the pilot.
    options = Counter()
    for row in product(range(2), repeat=6):
        mask,*raw = row
        remaining = k-sum(row)
        if remaining<0 or remaining>12:
            continue
        offset = sum(raw)-5*mask
        centered = sum(v*x for v,x in zip((-4,-1,0,1,4),raw,strict=True))
        options[offset,centered] += comb(12,remaining)
    require(options.total()==comb(18,k))
    return options


def distribution(k,n):
    options = step(k)
    count = comb(18,k)**n
    # Pack the coefficients for centered totals into one integer per offset.
    # No coefficient at any step exceeds count. The lowest digit at t steps
    # represents -5t. Every addition thus has nonnegative exponents, no carry.
    bits = (count.bit_length()+7)//8*8
    tab = {0:1}
    for _ in range(n):
        out = defaultdict(int)
        for (u,v),p in options.items():
            shift = bits*(v+5)
            for d,z in tab.items():
                out[d+u] += (p*z)<<shift
        tab = out
    size = bits//8
    for d,z in tab.items():
        stream = z.to_bytes(size*(10*n+1),"little")
        for index in range(10*n+1):
            a = index*size
            p = int.from_bytes(stream[a:a+size],"little")
            if p:
                c = index-5*n
                yield (5*d+c,-5*d+c),p


def measure(k,n):
    weights = [0,0,0,0]
    mass = sx = sy = 0
    for (x,y),p in distribution(k,n):
        mass += p
        sx += x*p
        sy += y*p
        for idx,(a,b) in enumerate(((x,y),(-x,-y))):
            if 100*a >= 5*25*n:
                weights[2*idx] += p*(100*b > -5*25*n)
                weights[2*idx+1] += p*(200*b > -5*25*n)
    require(mass==comb(18,k)**n and sx==sy==0)
    return weights[:2],weights[2:]


def report(n=40):
    rows = {}
    for k in range(10):
        den = comb(18,k)**n
        for m,(standard,tighter) in zip((k,18-k),measure(k,n),strict=True):
            item = dict(total=den,standard=standard,tighter=tighter,
                        p_standard=float(F(standard,den)),p_tighter=float(F(tighter,den)))
            require(rows.setdefault(m,item)==item and 0<=tighter<=standard<=den)
    optima = {}
    for key in ["standard","tighter"]:
        optima[key]=max(rows,key=lambda m:F(rows[m][key],rows[m]["total"]))
    return json.dumps(dict(n=n,k=rows,best=optima),sort_keys=True,indent=2)+"\n"


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    text = report()
    if args.write:
        with OUT.open("x") as f:
            f.write(text)
    require(OUT.read_text()==text)
    for k,r in json.loads(text)["k"].items():
        print(k,r["p_standard"],r["p_tighter"])
