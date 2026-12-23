"""Planning sensitivity for a future panel. Never changes the registered comparison."""
from __future__ import annotations
from fractions import Fraction as F
from math import ceil,lcm,sqrt
from pathlib import Path
from random import Random
from statistics import mean,stdev
from .stats import check,save
from .panel_checks import read
from .schedule import PROFILES

GRID=(10,15,20,25,30,40,50,60,75,100,120,150,200,300)
SEED=133782
B=10000
GOAL=F(1,40)  # half the 0.05 design benchmark, expressed as a fraction

def simulate(values,grid=GRID,draws=B,seed=SEED):
    """Absolute deviations of whole-project sample means from the pilot mean.

    Values are exact fractions of mismatches. At each size, every simulated
    mean uses a fresh draw from the same empirical population. Sizes use
    nested prefixes within each draw to reduce simulation noise.
    """
    n=len(values)
    check(n>=2 and all(isinstance(v,F) and abs(v)<=1 for v in values),"contrasts")
    check(grid and tuple(sorted(set(grid)))==grid and min(grid)>=1,"grid")
    check(draws>=20 and draws%20==0,"integer 95th percentile")
    origin=mean(values)
    denominator=lcm(GOAL.denominator,origin.denominator,*(v.denominator for v in values))
    steps=[int(denominator*(v-origin)) for v in values]
    check(sum(steps)==0,"centering")
    dist=[[] for k in grid]
    choice=Random(seed).randrange
    lengths=[k-prev for k,prev in zip(grid,(0,)+grid[:-1],strict=True)]
    for _ in range(draws):
        total=0
        for length,bucket in zip(lengths,dist,strict=True):
            for _ in range(length):
                total+=steps[choice(n)]
            bucket.append(abs(total))
    pilot_sd=stdev(values)
    result=[]
    for k,bucket in zip(grid,dist,strict=True):
        bucket.sort()
        threshold=k*int(GOAL*denominator)
        hit=sum(x<=threshold for x in bucket)
        err=F(bucket[19*draws//20-1],k*denominator)
        check((err<=GOAL)==(20*hit>=19*draws),"quantile")
        p=hit/draws
        result.append(dict(projects=k,draws=draws,seed=seed,pilot_projects=n,
            pilot_mean_pp=float(100*origin),pilot_sd_pp=100*pilot_sd,
            q95_absolute_error_pp=float(100*err),goal_pp=float(100*GOAL),
            within=hit,within_pct=100*p,mc_se_pct=100*sqrt(p*(1-p)/draws),
            meets_grid_goal=hit*20>=19*draws and pilot_sd>0))
    return result

def scenario(sd_pp):
    check(sd_pp>0,"positive assumed standard deviation")
    return ceil((1.96*sd_pp/float(100*GOAL))**2)

def calculate(main,out):
    info=read(out/"panel.csv")
    labels=[x["project"] for x in info]
    check(labels==[f"P{i:02}" for i in range(1,31)],"panel order")
    informative=sum(r["coincident"]=="0" for r in info)
    cells=read(out/"enumeration.csv")
    events={(r["profile"],r["project"],r["arm"]):r for r in cells}
    rows=read(main/"by_project.csv")
    audit={(r["profile"],r["project"]):r for r in rows if
           r["left"]=="hidden" and r["right"]=="stated"}
    results={}
    for p in PROFILES:
        diffs=[]
        for j in labels:
            a,b=(events[p,j,arm] for arm in ("hidden","stated"))
            if any(int(x["lost"]) for x in (a,b)):
                continue
            va,vb=(F(int(x["errors"]),int(x["comparisons"])) for x in (a,b))
            diffs.append(va-vb)
        if len(diffs)==len(labels):
            results[p]=diffs
    if all(p in results for p in PROFILES):
        results["panel"]=[mean(group) for group in zip(*(results[p] for p in PROFILES),strict=True)]
    records=[]
    for p,diffs in results.items():
        for j,d in zip(labels,diffs,strict=True):
            cell=audit[p,j]
            check(cell["complete"]=="True" and abs(float(cell["delta_pp"])-float(100*d))<1e-8,
                  "primary arm estimates")
        records.extend(dict(profile=p,informative=informative,**r) for r in simulate(diffs))
    if records:
        save(out/"planning.csv",records)
    print("Future precision sensitivity only",len(records),"rows",list(results))

if __name__=="__main__":
    import sys
    root=Path(sys.argv[1])
    calculate(root/"Prospective",root/"Diagnostics")
