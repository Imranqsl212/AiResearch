"""Post hoc decomposition of exact hits and squared error on the forecast pilot."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from ..forecast.study import clients, observations, TYPES
from ..record import RUNS, check, create, dump, finished

HERE = Path(__file__).resolve().parent
RATES = (1,4,5,6,9)
CODES = tuple("AB")


def loss(p,f):
    return p*(10-p)+(p-f)**2


def count(items,view):
    def tally(group):
        rows = [x for x in group if x[2] is not None]
        check(all(p==(q if a=="A" else 10-q) for a,q,f,p in rows),"mode orientation")
        same = sum(f==q for a,q,f,p in rows)
        return dict(n=len(group), valid=len(rows), exact=sum(f==p for a,q,f,p in rows),
                    copied=same if view=="count" else None,
                    Brier100=sum(loss(p,f) for a,q,f,p in rows),
                    rate_hits=same,
                    reinterpreted100=sum(loss(p,f if a=="A" else 10-f) for a,q,f,p in rows))
    def split(group):
        return {str(q):tally([x for x in group if x[1]==q]) for q in RATES}
    grouped = {a:[x for x in items if x[0]==a] for a in CODES}
    return dict(all=tally(items), eligible=tally([x for x in items if x[1]!=5]),
                producers={a:tally(grouped[a]) for a in CODES}, rates=split(items),
                by_producer_rate={a:split(grouped[a]) for a in CODES})


def floor(items,producer):
    """Least Brier risk possible with a real-valued decoder fitted on the same rows."""
    parts = defaultdict(list)
    for a,q,f,p in items:
        parts[a if producer else None,f].append(p)
    errors = F(0)
    for values in parts.values():
        mean = F(sum(values),len(values))
        cost = sum(loss(p,mean) for p in values)
        check(cost == len(values)*mean*(10-mean),"bin decomposition")
        errors += cost
    return dict(bins=len(parts),risk=str(errors/(100*len(items))))


def paired(grid):
    shifts = defaultdict(list)
    for raw,new in grid:
        a,q,f,p = raw
        b,r,g,t = new
        check((a,q,p)==(b,r,t) and None not in (f,g),"wrong or missing pair")
        v = loss(p,g)-loss(p,f)
        shifts["worse" if v>0 else "better" if v<0 else "tie"].append(v)
    return {k:dict(n=len(shifts[k]),hundredths=sum(shifts[k])) for k in ("better","tie","worse")}


def effects(profile,lookup,baseline):
    records = observations(finished(RUNS/("forecast_"+profile))[1],lookup)
    by_view = {v:{} for v in TYPES}
    for row in records:
        key = tuple(row[k] for k in ("uid","start","producer","n"))
        panel = by_view[row["view"]]
        check(key not in panel and row["forecast"] is not None,"paired coverage")
        panel[key] = (row["labels"][row["producer"]],row["n"],row["forecast"],row["p"])
    support = set(product({k[0] for k in lookup},range(2),range(2),RATES))
    check(len(support)==200 and all(set(d)==support for d in by_view.values()),"paired situations")
    data = {}
    lower = {}
    for v,mapping in by_view.items():
        rows = list(mapping.values())
        info = data[v] = count(rows,v)
        check(all(z["n"]==20 for group in info["by_producer_rate"].values() for z in group.values()),
              "producer imbalance")
        control = baseline["views"][v]["all"]
        check((info["all"]["exact"],info["all"]["Brier100"]) ==
              (control["exact"],control["losses_hundredths"]["total"]),"standalone totals")
        estimate = lower[v] = {"report":floor(rows,False),"both":floor(rows,True)}
        check(abs(float(F(estimate["report"]["risk"]))-(.25-control["resolution"]))<1e-12 and
              F(182,1000)<=F(estimate["both"]["risk"])<=F(estimate["report"]["risk"])<=F(1,4),
              "information nesting")
    def effect(keys):
        return paired([(by_view["raw"][i],by_view["count"][i]) for i in keys])
    by_project = {uid:effect(i for i in support if i[0]==uid) for uid in sorted({k[0] for k in support})}
    shifts = effect(support)
    check({k:v["n"] for k,v in shifts.items()}==baseline["pairs"] and
          sum(v["hundredths"] for v in shifts.values()) ==
          data["count"]["all"]["Brier100"]-data["raw"]["all"]["Brier100"], "paired changes")
    return dict(tables=data, lower=lower, changes=shifts, projects=by_project)


def study(write=False):
    check(all((RUNS/("forecast_"+p)/"seal.json").is_file() for p in "tg"),"need both seals")
    lookup = {(x["uid"],x["start"],x["producer"],x["n"]):x for x in clients()}
    primary = json.loads((HERE.parent/"forecast/results.json").read_bytes())
    result = {p:effects(p,lookup,primary[p]) for p in "tg"}
    path = HERE/"orientation.json"
    text = (dump(result)+"\n").encode()
    if write:
        create(path,text)
    check(path.read_bytes()==text,"orientation drift")
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    for k,z in study(parser.parse_args().write).items():
        print(k,z["changes"],z["lower"]["count"])
