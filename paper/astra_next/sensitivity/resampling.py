"""Exact paired owner resampling. Describes changes of composition, not population coverage."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement
import json
from math import factorial,prod,comb
from argparse import ArgumentParser

from ..planning.pilot import ORGS,extract
from ..record import ROOT,check,create

HERE = ROOT/"sensitivity"


def enumerator(n):
    den = factorial(n)
    for draw in combinations_with_replacement(range(n),n):
        yield draw,den//prod(factorial(w) for w in Counter(draw).values())


def quantile(counter,num,den):
    need = counter.total()*num
    count = 0
    for x in sorted(counter):
        count += counter[x]
        if den*count>=need:
            return x
    raise ValueError("empty distribution")


def score(rows,point):
    total = rows.total()
    xs,ys,dist = Counter(),Counter(),Counter()
    passes = 0
    for (x,y),n in rows.items():
        xs[x] += n
        ys[y] += n
        dist[max(abs(x-point[0]),abs(y-point[1]))] += n
        passes += n*(x>=5 and y>-5)
    radius = quantile(dist,19,20)
    inside = sum(n for d,n in dist.items() if d<=radius)
    check(20*(inside-dist[radius])<19*total<=20*inside,"joint coverage rank")
    return {"estimate":list(map(str,point)),
            "marginal":[[str(quantile(c,p,40)) for p in (1,39)] for c in (xs,ys)],
            "radius":str(radius),"inside":inside,"total":total,"pass":passes}


def table(points,groups=ORGS):
    # Convert integer project effects in percentage points into group numerators
    # and counts for the two weighting rules. Owners never split across draws.
    n = len(groups)
    series = [[points[p] for p in ids] for ids in groups]
    props = {key:[] for key in ("project","owner")}
    for group in series:
        x,y = list(zip(*group))
        props["project"].append((sum(x),sum(y),len(x)))
        props["owner"].append((F(sum(x),len(x)),F(sum(y),len(y)),1))
    def average(source,draw):
        a,b,mass = map(sum,zip(*(source[j] for j in draw)))
        return F(a,mass),F(b,mass)
    hist = {k:Counter() for k in props}
    size = 0
    for draw,copies in enumerator(n):
        size += 1
        for k,source in props.items():
            hist[k][average(source,draw)] += copies
    check(size==comb(2*n-1,n),"multiplicity vectors")
    result = {}
    for k,data in hist.items():
        check(data.total()==n**n,"draw count")
        result[k] = score(data,average(props[k],range(n)))
    return result


def analyze(data):
    both = {}
    profiles = data["by_profile"]
    check(set(profiles)=={"t","g"},"both profiles required")
    for k,other in (("t","g"),("g","t")):
        points,_,_ = extract(dict(data,by_profile={"t":profiles[k],"g":profiles[other]}))
        converted = {u:[F(str(x))*100 for x in pair] for u,pair in points.items()}
        check(all(x.denominator==1 for row in converted.values() for x in row),"integer increments")
        both[k] = table({u:tuple(map(int,row)) for u,row in converted.items()})
    return both


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--sealed",action="store_true",required=True)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    output = HERE/"mix.json"
    data = analyze(json.loads((ROOT/"transfer/results.json").read_bytes()))
    if args.write:
        create(output,json.dumps(data,sort_keys=True,indent=2)+"\n")
    check(data==json.loads(output.read_bytes()),"different composition summary")
    print(json.dumps(data,sort_keys=True))
