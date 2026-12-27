"""Independent finite check of conditional ordering and mixture geometry."""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, permutations, product
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from check_display import (ALL, B, NAMES, PROFILES, average, check, evidence, expect, replay,
                           table, worlds)
from check_observers import CONTRASTS

WEIGHTS = ("olmo","rnj","gemma")
ZERO = Q()
ONE = Q(1)
HALF = Q(1,2)
THIRD = Q(1,3)
CENTER = (THIRD,)*3
WIDTHS = {"project":0,"evidence":2,"layout":4,"profile":5}
DIMS = "left right direction scope"


def enumerate_units(calls,lanes):
    """Use actual runner draws, never a printed marginal or a saved slope."""
    cells, risks = {},{}
    for p in ALL:
        groups = worlds(calls[p])
        for m in WEIGHTS:
            orders = lanes["main",m]
            money,_,_ = replay(p,calls[p],orders)
            for policy,t in money.items():
                risks[m,p,policy] = Q(t["loss"],320*8)
            for (obs,rate),label,menu in product({k[:2] for k in groups},B,B):
                intent = [groups[obs,rate,t] for t in B]
                action = orders[p,"stated",label,menu,obs,rate,-1,-1][0]
                if intent[0] == intent[1]:
                    low = high = [0,1]
                else:
                    target = intent.index(max(intent))
                    low,high = [1-target]*2,[target]*2
                def score(sequence):
                    choices = [orders[p,"posterior",label,menu,obs,rate,r,-1][0] for r in sequence]
                    return tuple(intent[t]*(2*(action!=t)-sum(k!=t for k in choices)) for t in B)
                cells[p,obs,rate,label,menu,m] = score(low),score(high)
    return cells,risks


def dual(d):
    """Half-mass optimum via prices at all slopes, independent of sorting."""
    check(len(d)>0,"no grouping")
    low = max(len(d)*r+2*sum(min(0,x-r) for x in d) for r in set(d))
    high = min(len(d)*r+2*sum(max(0,x-r) for x in d) for r in set(d))
    return Q(low,2),Q(high,2)


def coefficients(cells):
    saved = table("convention_cells","profile level project contract")
    # One vector has the signed intercept and one slope per allowed group.
    vectors = defaultdict(dict)
    for p in ALL:
        sub = {k[1:]:v for k,v in cells.items() if k[0]==p}
        for m,level,t in product(PROFILES,WIDTHS,("0","1","both")):
            start,counts = 0,defaultdict(int)
            for g,v in sub.items():
                if m!="panel" and m!=g[-1]:
                    continue
                a,b = (sum(pair) if t=="both" else pair[int(t)] for pair in v)
                start += a
                counts[g[:WIDTHS[level]]] += b-a
            unit = 320*(3 if m=="panel" else 1)
            d = list(counts.values())
            min_half,max_half = dual(d)
            check(len(d)<=48,"number of groups")
            expect(saved.pop((m,level,p,t)), groups=len(d),increasing=sum(x>0 for x in d),
                   decreasing=sum(x<0 for x in d),low=Q(start,unit),high=Q(start+sum(d),unit),
                   center=Q(2*start+sum(d),2*unit),lower=Q(start+sum(min(0,x) for x in d),unit),
                   upper=Q(start+sum(max(0,x) for x in d),unit),lower50=(start+min_half)/unit,
                   upper50=(start+max_half)/unit)
            vectors[m,level,"common" if t=="both" else "by_request"][p+"."+t] = (
                start,d,int(start+min_half<0))
    check(not saved,"extra convention lookup rows")
    return vectors


def feasible(vectors):
    """Nonempty feasible intersections include an endpoint or a zero."""
    knots = {ZERO,ONE}
    for b,d,_ in vectors.values():
        if sum(d):
            z = Q(-b,sum(d))
            if 0<z<1:
                knots.add(z)
    allowed = [p for p in knots if all(b+sum(d)*p>=0 for b,d,_ in vectors.values())]
    return (min(allowed),max(allowed)) if allowed else (None,None)


def extremum(vectors,a,b):
    return {p:x+sum(min(a*k,b*k) for k in d) for p,(x,d,_) in vectors.items()}


def verify_guarantees(vectors):
    saved = table("convention_limits","profile level condition")
    for keys,g in vectors.items():
        r = saved.pop(keys)
        low,high = feasible(g)
        eq = min(extremum(g,HALF,HALF).values())>=0
        large = min(extremum(g,ONE,ONE).values())>=0
        expect(r,shared_min=low,shared_max=high,balanced_safe=int(eq),high_safe=int(large),
               unrestricted_safe=int(min(extremum(g,ZERO,ONE).values())>=0),
               adverse_at_half=sum(x[-1] for x in g.values()))
        for kind,bound,possible in (("radius",HALF,eq),("floor",ZERO,large)):
            if not possible:
                expect(r,**{kind:None,kind+"_sites":None})
                continue
            v = Q(r[kind])
            check(0<=v<=(HALF if kind=="radius" else ONE),"endpoint out of bounds")
            a,b = (HALF-v,HALF+v) if kind=="radius" else (v,ONE)
            y = extremum(g,a,b)
            check(min(y.values())>=0,"failed guarantee")
            # At any interior optimum an active constraint must get worse
            # in the expansion direction. Otherwise the value is not sharp.
            active = [p for p,(_,d,_) in g.items()
                      if y[p]==0 and any(k!=0 if kind=="radius" else k>0 for k in d)]
            check(v==bound or active,"missing sharpness certificate")
            expect(r,**{kind+"_sites":" ".join(sorted(active))})
    check(not saved,"extra limits")


def envelope(risks,vectors):
    saved = table("convention_envelope","profile p")
    for m in PROFILES:
        profiles = [m] if m!="panel" else list(NAMES)
        knots = sorted(Q(p) for n,p in saved if n==m)
        interval = feasible(vectors[m,"project","common"])
        mandatory = {ZERO,HALF,ONE}|{t for t in interval if t is not None}
        check(mandatory<=set(knots),"missing endpoint")
        previous = None
        for p in knots:
            check(0<=p<=1,"knot")
            results = {k:average(risks[q,k,"stated"]-p*risks[q,k,"high"]-(1-p)*risks[q,k,"low"]
                                 for q in profiles) for k in ALL}
            worst,best = min(results.values()),max(results.values())
            def sites(v):
                return {k for k,z in results.items() if z==v}
            now = (sites(worst),sites(best))
            expect(saved.pop((m,str(p))),worst=worst,best=best,average=average(results.values()),
                   worst_projects=" ".join(sorted(now[0])),best_projects=" ".join(sorted(now[1])),
                   worse=sum(x<0 for x in results.values()))
            if previous:
                # An affine line active at both endpoints is extremal throughout.
                check(all(a&b for a,b in zip(previous,now)), "missed envelope breakpoint")
            previous = now
    check(not saved,"extra extrema")


def value(v,w):
    return sum(w[i]*v[i] for i in range(3))


def clip(points,v):
    """Intersect a convex polygon with a halfspace, preserving degenerate edges."""
    keep = []
    for a,b in zip(points,points[1:]+points[:1]):
        x,y = value(v,a),value(v,b)
        if x>=0:
            keep.append(a)
        if x*y<0:
            keep.append(tuple((x*bi-y*ai)/(x-y) for ai,bi in zip(a,b)))
    return list(dict.fromkeys(keep))


def corners(coefficients):
    polygon = sorted(set(permutations((ZERO,ZERO,ONE))))
    for v in coefficients:
        polygon = clip(polygon,v)
    return sorted(polygon)


def ball(d):
    """Vertices of the TV ball around equal profiles inside the simplex."""
    check(0<=d<=2*THIRD,"bad distance")
    return set(permutations((THIRD+d,THIRD,max(0,THIRD-d)))) if d<=THIRD else set(
        permutations((THIRD+d,2*THIRD-d,ZERO)))


def geometry(risks):
    saved = table("profile_regions",DIMS)
    points = table("profile_vertices",DIMS+" vertex")
    for (a,b),direction,scope in product(CONTRASTS,("nonnegative","nonpositive"),("every","average")):
        key = (a,b,direction,scope)
        sign = 1 if direction=="nonnegative" else -1
        d = {p:[sign*(risks[m,p,a]-risks[m,p,b]) for m in WEIGHTS] for p in ALL}
        if scope=="average":
            d = {"mean":[average(d[p][i] for p in ALL) for i in range(3)]}
        allowed = corners(d.values())
        ok = all(sum(v)>=0 for v in d.values())
        row = saved.pop(key)
        expect(row,feasible=int(bool(allowed)),equal=int(ok),vertices=len(allowed))
        for i,vertex in enumerate(allowed,1):
            expect(points.pop((*key,str(i))),**dict(zip(WEIGHTS,vertex)))
        if not ok:
            expect(row,infimum=0,binding=None,**dict.fromkeys(WEIGHTS,THIRD))
        elif all(min(v)>=0 for v in d.values()):
            expect(row,infimum=None,binding="",**dict.fromkeys(WEIGHTS,None))
        else:
            s = Q(row["infimum"])
            # Three coordinates summing to zero have total positive part
            # equal to maximum absolute coordinate. Check the clipped ball.
            low = {p:min(value(v,w) for w in ball(s)) for p,v in d.items()}
            check(min(low.values())==0,"wrong TV radius")
            bind = sorted(p for p,v in d.items() if min(v)<0 and low[p]==0)
            check(bind,"no violating direction")
            expect(row,binding=" ".join(bind))
            w = [Q(row[m]) for m in WEIGHTS]
            check(sum(w)==1 and min(w)>=0 and max(abs(q-THIRD) for q in w)==s and
                  value(d[bind[0]],w)==0,"wrong equality witness")
    check(not points and not saved,"profile coverage")


def main():
    calls,lanes = evidence()
    cells,risks = enumerate_units(calls,lanes)
    vectors = coefficients(cells)
    verify_guarantees(vectors)
    envelope(risks,vectors)
    geometry(risks)
    print(f"Checked {len(cells)} order pairs, {len(vectors)} guarantees, all curve segments "
          "and profile regions using prices and simplex clipping.")


if __name__=="__main__":
    main()
