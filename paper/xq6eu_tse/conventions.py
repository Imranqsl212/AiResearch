"""Finite, post hoc sensitivity to interface mixtures and profile weights.

Only the saved order pairs are used. No policy is fitted for deployment.
"""
from __future__ import annotations

from collections import defaultdict
import argparse
from fractions import Fraction as F
from itertools import combinations, product
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import PROFILES, grid
from estimands import mean
from observers import COMPARISONS, NAMES, OUT, rows
from records import PIDS, render, require, tabulate

HALF = F(1,2)
EQUAL = (F(1,3),)*3
LEVELS = {"project":0,"evidence":2,"layout":4,"profile":5}
JOINT = ("both","0","1")


def order_pairs():
    groups = defaultdict(dict)
    for r in rows("sort_links"):
        if r["mode"]!="main":
            continue
        p = r["project"]
        key = tuple(int(r[k]) for k in ("obs","rate","flip","menu"))+(r["profile"],)
        obs,rate,flip,menu,model = key
        require(key not in groups[p], "duplicate order coordinate")
        s,a,b = (int(r[k]) for k in ("choice_s","choice_first0","choice_first1"))
        p0 = int(r["p0"])
        require(p0==(5 if obs==2 else (rate if obs==0 else 10-rate))
                and {s,a,b}<={0,1}, "order lookup")
        selections = [a,b]
        if p0==5:
            orientations = ((a,b),(a,b))
        else:
            top = int(p0<5)
            orientations = ((selections[1-top],)*2,(selections[top],)*2)
        # Stated minus displayed per true request, in twentieths. For ties the
        # two orders are averaged even under the endpoint conventions.
        groups[p][key] = tuple(tuple(w*sum((s!=t)-(x!=t) for x in acts)
                                    for t,w in enumerate((p0,10-p0))) for acts in orientations)
    require(set(groups)==set(PIDS), "order roster")
    for p,d in groups.items():
        expected = {(t.obs,t.rate,t.flip,t.menu,m) for t in grid(p,p in ("P05","P10","P25"))
                    if t.arm=="stated" for m in PROFILES}
        require(d.keys()==expected,"order support "+p)
    return groups


def project_bounds(data,level,profile,contract):
    """For each visible stratum, orient its lookup by p_g in [0,1]."""
    grouped = defaultdict(int)
    sizes = defaultdict(int)
    start = size = 0
    for key,options in data.items():
        if profile not in ("panel",key[-1]):
            continue
        low,high = (sum(q) if contract=="both" else q[int(contract)] for q in options)
        start += low
        grouped[key[:LEVELS[level]]] += high-low
        sizes[key[:LEVELS[level]]] += 1
        size += 20
    require(size and grouped,"empty stratum")
    low = F(start,size)
    down = F(sum(min(x,0) for x in grouped.values()),size)
    up = F(sum(max(x,0) for x in grouped.values()),size)
    high = low+down+up
    require(len(set(sizes.values()))==1,"unbalanced group sizes")
    # With equal group weights, fixing the marginal p at 1/2 fills exactly
    # half the groups. A single group has to be mixed equally.
    changes = sorted(grouped.values())
    i = len(changes)//2
    extra = changes[i] if len(changes)%2 else 0
    lo50 = low + F(2*sum(changes[:i])+extra,2*size)
    hi50 = low + F(2*sum(changes[len(changes)-i:])+extra,2*size)
    require(lo50+hi50==low+high and low+down<=lo50<=hi50<=low+up, "fixed-marginal bounds")
    return dict(groups=len(grouped),increasing=sum(x>0 for x in grouped.values()),
                decreasing=sum(x<0 for x in grouped.values()), low=low,high=high,
                center=(low+high)/2,lower=low+down,upper=low+up,lower50=lo50,upper50=hi50)


def shared_interval(points):
    """Intersect b(1-p)+ap >= 0 over the whole project/contract roster."""
    low,high = F(0),F(1)
    for b,a in points:
        if a>b:
            low = max(low,-b/(a-b))
        elif b>a:
            high = min(high,b/(b-a))
        elif b<0:
            return None,None
    return (low,high) if low<=high else (None,None)


def guarantee(d):
    lower,upper = shared_interval([(r["low"],r["high"]) for r in d.values()])
    centered = all(x["center"]>=0 for x in d.values())
    larger = all(x["high"]>=0 for x in d.values())
    radius = floor = None
    radius_sites = floor_sites = ""
    if centered:
        limits = {p:r["center"]/(r["upper"]-r["lower"]) for p,r in d.items()
                  if r["upper"]>r["lower"]}
        radius = min([HALF,*limits.values()])
        radius_sites = " ".join(sorted(k for k,v in limits.items() if v==radius))
    if larger:
        limits = {p:-r["lower"]/(r["high"]-r["lower"]) for p,r in d.items()
                  if r["high"]>r["lower"]}
        floor = max([F(0),*limits.values()])
        floor_sites = " ".join(sorted(k for k,v in limits.items() if v==floor))
    return dict(shared_min=lower,shared_max=upper,radius=radius,radius_sites=radius_sites,
                floor=floor,floor_sites=floor_sites,balanced_safe=int(centered),
                high_safe=int(larger),unrestricted_safe=int(all(r["lower"]>=0 for r in d.values())),
                adverse_at_half=sum(r["lower50"]<0 for r in d.values()))


def extremal_lines(lines,interval):
    """Where the least or greatest typed project contrast changes identity."""
    knots = {F(0),HALF,F(1),*(v for v in interval if v is not None)}
    for (a,b),(c,d) in combinations(lines.values(),2):
        if b-a==d-c:
            continue
        point = (c-a)/(b-a-d+c)
        if 0<point<1:
            v = a+(b-a)*point
            values = [k+(l-k)*point for k,l in lines.values()]
            if v in (min(values),max(values)):
                knots.add(point)
    for p in sorted(knots):
        values = {k:(1-p)*a+p*b for k,(a,b) in lines.items()}
        low,high = min(values.values()),max(values.values())
        def matches(v):
            return " ".join(sorted(k for k,t in values.items() if v==t))
        yield dict(p=p,worst=low,worst_projects=matches(low),best=high,best_projects=matches(high),
                   average=mean(values.values()),worse=sum(x<0 for x in values.values()))


def convention_tables():
    data = order_pairs()
    slopes = {(r["project"],r["profile"],r["right"]):r for r in rows("observer_slopes")
              if r["left"]=="stated"}
    cells,summary,envelopes = [],[],[]
    policies = {(r["profile"],r["project"],r["policy"]):F(r["loss"]) for r in rows("sort_cells")
                if r["scope"]=="main"}
    for m in NAMES:
        lines = {}
        for level in LEVELS:
            line_set = {}
            for p in PIDS:
                k = int(slopes[p,m,"posterior"]["distinguishing"])
                for c in JOINT:
                    counts = project_bounds(data[p],level,m,c)
                    ref = "slope" if c=="both" else "joint"+c
                    for key,arm in (("low","low"),("high","high"),("center","posterior")):
                        require(counts[key]==F(slopes[p,m,arm][ref]),"observer slope")
                    line_set[p,c] = counts
                    cells.append(dict(profile=m,level=level,project=p,contract=c,**counts))
                    if c=="both" and level=="project":
                        lines[p] = tuple(counts[s]*k/8 for s in ("low","high"))
                    if c=="both" and level=="layout":
                        for policy in ("letterA","letterB","file0","file1","menu","reverse"):
                            delta = policies[m,p,"stated"]-policies[m,p,policy]
                            require(counts["lower50"]*k/8 <= delta <= counts["upper50"]*k/8,
                                    "violated observed layout bounds")
            for condition in ("common","by_request"):
                subset = {p+"."+c:v for (p,c),v in line_set.items()
                          if (c=="both")== (condition=="common")}
                limits = guarantee(subset)
                summary.append(dict(profile=m,level=level,condition=condition,**limits))
                if condition=="common" and level=="project":
                    interval = (limits["shared_min"],limits["shared_max"])
                    for r in extremal_lines(lines,interval):
                        envelopes.append(dict(profile=m,**r))
    return dict(convention_cells=cells,convention_limits=summary,convention_envelope=envelopes)


def dot(x,y):
    return sum(a*b for a,b in zip(x,y,strict=True))


def vertices(inequalities):
    """Vertices of a closed subset of the probability simplex in 3 weights."""
    axes = [(1,0,0),(0,1,0),(0,0,1)]
    rows = sorted(set(axes+list(inequalities)))
    corners = set()
    for (a,b,c),(d,e,f) in combinations(rows,2):
        # A line intersection in homogeneous barycentric coordinates.
        weights = (b*f-c*e,c*d-a*f,a*e-b*d)
        z = sum(weights)
        if not z or any(x*z<0 for x in weights):
            continue
        point = tuple(F(x,z) for x in weights)
        if all(dot(point,v)>=0 for v in rows):
            corners.add(point)
    return sorted(corners)


def distance(v):
    """Infimal mass to move from equal weights to a strict negative value.

    Return no distance when strict negativity is impossible. At a positive
    distance return the equality witness. A strict violation can be approached
    by moving an arbitrarily small further amount toward a negative profile.
    """
    if min(v)>=0:
        return None,None
    value = dot(v,EQUAL)
    if value<=0:
        return F(0),EQUAL
    order = sorted(range(3),key=v.__getitem__)
    target = order[0]
    w = list(EQUAL)
    transferred = F()
    for source in reversed(order[1:]):
        gain = v[source]-v[target]
        if not gain:
            continue
        amount = min(w[source],value/gain)
        w[source] -= amount
        w[target] += amount
        value -= gain*amount
        transferred += amount
        if value==0:
            require(dot(w,v)==0 and sum(w)==1,"boundary")
            return transferred,tuple(w)
    raise ValueError("negative profile must be reachable")


def region(constraints):
    points = vertices(constraints.values())
    base = all(dot(EQUAL,x)>=0 for x in constraints.values())
    reached = {}
    for p,x in constraints.items():
        cost,point = distance(x)
        if cost is not None:
            reached[p] = cost,point
    best = min((t[0] for t in reached.values()),default=None)
    witnesses = sorted(k for k,(t,_) in reached.items() if t==best)
    w = reached[witnesses[0]][1] if witnesses else (None,)*3
    if base:
        require(points and (not witnesses or all(dot(w,x)>=0 for x in constraints.values())),
                "equal weights or nearest boundary outside")
    return dict(feasible=int(bool(points)),equal=int(base),vertices=len(points),
                infimum=best,binding=" ".join(witnesses) if base else None,
                olmo=w[0],rnj=w[1],gemma=w[2]),points


def profile_tables():
    require(PROFILES==("olmo","rnj","gemma"),"profile order")
    d = {(r["left"],r["right"],r["profile"],r["project"]): F(r["typed"])
         for r in rows("observer_slopes")}
    summary,points = [],[]
    for (a,b),sign,scope in product(COMPARISONS,(1,-1),("every","average")):
        constraints = {p:tuple(sign*d[a,b,m,p] for m in PROFILES) for p in PIDS}
        if scope=="average":
            constraints = {"mean":tuple(mean(x[i] for x in constraints.values()) for i in range(3))}
        key = dict(left=a,right=b,direction="nonnegative" if sign==1 else "nonpositive",scope=scope)
        record,vertices_ = region(constraints)
        summary.append(dict(**key,**record))
        for i,(x,y,z) in enumerate(vertices_,1):
            points.append(dict(**key,vertex=i,olmo=x,rnj=y,gemma=z))
    return dict(profile_regions=summary,profile_vertices=points)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opts = parser.parse_args()
    out = {**convention_tables(),**profile_tables()}
    for name,data in out.items():
        render(OUT/(name+".csv"),tabulate(data),opts.write)
    print("Display and profile weighting checks:",{k:len(v) for k,v in out.items()})


if __name__=="__main__":
    main()
