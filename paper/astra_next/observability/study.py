"""How much can a truthful trace reveal on the other 64 task pairs' inputs?"""
from collections import Counter
from fractions import Fraction as F
import argparse
import json
from pathlib import Path

from ..record import check, ROOT
from ..retry_audit.verify import known
from .rule import miss, menu, schedule, horizons
from .census import cases

HERE = Path(__file__).resolve().parent
RATES = tuple(F(u,10) for u in (1,4,5,6,9))
COSTS = dict(probe=F(8,100),label=F(13,100),client=F(26,100))


def average(xs):
    xs = list(xs)
    return sum(xs,F())/len(xs)


def details(case):
    """First display sampled uniformly from the non-keyword, non-first examples."""
    m,n = case.counts()["ordinary"]
    d = n-m
    check(d>0,"need a separating example")
    p = F(m,n)
    info = dict(counts=case.counts(),language=case.language,repository=case.root)
    miss_k = [miss(n,d,k) for k in range(1,5)]
    prior = F(1,2)
    gain = average(abs(q-prior) for q in RATES)
    if m:
        follow = {}
        for q in RATES:
            # Already used one shared example. All d witnesses remain.
            action,cost = schedule(n-1,d,q,**COSTS)
            ways = menu(n-1,d,q,**COSTS)
            check(min(horizons(n-1,d,q,**COSTS))==cost,"interior cap helps")
            now = min(v for k,v in ways.items() if k!="replay")
            hit_advantage = now-min(q,1-q,now)
            alt = known(n-1,d,hit_advantage,COSTS["probe"])
            check(now-F(*alt["sequential"])==cost,"retry recursion mismatch")
            follow[str(q)] = dict(action=action,loss=cost,also=sorted(
                k for k,c in ways.items() if c==cost and k!=action))
        after = average(r["loss"] for r in follow.values())
        info.update(shared=follow,mean_extra_if_seeking=F(n,d+1))
    else:
        after = 0
    identified = average(min(q,1-q,COSTS["client"]) for q in RATES)
    immediate = min(prior,COSTS["client"])
    info["metric"] = dict(ambiguity=p,
        miss_two=miss_k[1],miss_three=miss_k[2],miss_four=miss_k[3],
        accuracy=prior+gain*(1-p),free_identity_gain=p*gain,
        cost_immediate=(1-p)*identified+p*immediate,
        cost_menu=(1-p)*identified+p*after,
        cost_free_identity=identified,
        cost_improvement=p*(immediate-after))
    return info


def aggregate(cases):
    counts = {}
    for subset in ("display","ordinary","keywords"):
        counts[subset] = tuple(sum(row["counts"][subset][j] for row in cases) for j in (0,1))
    roots = Counter(row["repository"] for row in cases)
    w = {"root":[F(1,roots[r["repository"]]) for r in cases],
         "task":[1]*len(cases),
         "input":[r["counts"]["ordinary"][1] for r in cases]}
    by_unit = {}
    for key,weights in w.items():
        by_unit[key] = {metric:sum((r["metric"][metric]*weight
                       for r,weight in zip(cases,weights,strict=True)),F())/sum(weights)
                       for metric in cases[0]["metric"]}
        check(by_unit[key]["accuracy"]+by_unit[key]["free_identity_gain"]==F(7,10),
              "ceiling inconsistent")
    check(sum(w["root"])==len(roots) and counts["ordinary"][1]==sum(w["input"]),
          "denominator")
    choices = {}
    for q in RATES:
        choices[str(q)] = dict(Counter(r["shared"][str(q)]["action"] for r in cases if "shared" in r))
    return dict(counts=counts,tasks=len(cases),roots=len(roots),if_shared=choices,
                tasks_with_shared=sum("shared" in r for r in cases),unit=by_unit)


def study(*,standalone=False):
    sample = cases()
    stats = {k:details(c) for k,c in sample.items()}
    if not standalone:
        from ..display_audit.check import rows
        independent = rows(ROOT)
        check(independent=={k:c.counts() for k,c in sample.items()},"independent display count")
    groups = {
        "all":aggregate(list(stats.values())),
        **{name:aggregate([r for k,r in stats.items() if k in members]) for name,members in [
            ("earlier",[f"C{i:02}" for i in range(1,7)]),
            ("js",[f"C{i:02}" for i in range(7,35)]),
            ("go_java",[f"C{i:02}" for i in range(35,51)]),
            ("python",[f"U{i:02}" for i in range(1,11)]),
            ("migrations",[f"M{i:02}" for i in range(1,5)])]}}
    return dict(assumption="Uniform remaining order for one persistent producer, known D",
                rates=RATES,prices=COSTS,groups=groups,tasks=stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result = study()
    path = HERE/"counts.json"
    wire = (json.dumps(result,indent=2,sort_keys=True,default=str,ensure_ascii=False)+"\n").encode()
    if args.write:
        path.write_bytes(wire)
    check(path.read_bytes()==wire,"display sensitivity drift")
    g = result["groups"]["all"]
    print("shared returns and totals",g["counts"],"over",g["tasks"],"pairs")
    for name,v in g["unit"].items():
        print(name,"accuracy",v["accuracy"],"free ID gain",v["free_identity_gain"])


if __name__=="__main__":
    main()
