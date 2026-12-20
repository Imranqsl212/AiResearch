"""Caller results from canonical traces. Enumerate all compatible card worlds."""
from __future__ import annotations

from collections import Counter,defaultdict
import csv
from fractions import Fraction as F
from itertools import product
import json
from statistics import mean
from paper.astra_tse.future import grade as G
from .audit.check import compare,inventory,plan
from .design import cases,OLD
from .endpoints import deletion,release_call
from .execute import panels
from .guard import check


def earlier():
    with (OLD/"results/holdout_calls.csv").open(encoding="utf-8",newline="") as f:
        rows = list(csv.DictReader(f))
    check(panels(rows)==G.tests(),"historic evaluator drift")
    return rows


def fidelity(rows):
    src = inventory(rows,{c["package"] for c in cases().values()})
    flags,checks = Counter(),[]
    for key,c in sorted(cases().items()):
        name,d = c["package"],key.split("-")[-1]
        r = "new" if d=="old" else "old"
        for i in range(4):
            for v,setting in ((d,d),(d+"_patch",r)):
                agree = src[name,v,i,"omit"]==src[name,v,i,setting]
                stable = sum(src[name,d,i,k]==src[name,v,i,k] for k in ("old","new"))
                flags["tested"]+=1
                flags["agree"]+=agree
                if v!=d:
                    flags["explicit"]+=2
                    flags["stable"]+=stable
                checks.append(dict(package=name,variant=v,probe=i,omission_matches_explicit=int(agree),
                                   explicit_matches=stable))
            flags["discriminating"]+=src[name,d,i,"omit"]!=src[name,d+"_patch",i,"omit"]
            flags["inputs"]+=1
    flags["error"] = sum(row["status"]=="error" for row in rows)
    flags["ok"] = sum(row["status"]=="ok" for row in rows)
    flags["entries"] = sum(int(row["entries"]) for row in rows)
    return dict(flags),checks


def worlds(c,j):
    """Yield (requested setting, selected file per policy) for each of 40 worlds."""
    (x,y),(u,v) = c["loss"]
    output = c["results"][j]
    def best(prob):
        return int((10-prob)*(x-y)+prob*(u-v)>0)
    for n,z,k in product((1,9),(0,1),range(10)):
        recorded = z if k<n else 1-z
        prob = 5 if output[0]==output[1] else n if recorded else 10-n
        yield z,dict(fixed=best(5),informed=best(prob),reversed=best(10-prob),
                     keep=0,switch=1,known=best(10*z))


def errors(row):
    return any(json.loads(v)[0]!="ok" for key in ("expected","available") for v in row[key])


def policy(rows):
    tables = panels(rows)
    directions,items = [],[]
    check_ref = compare(plan(list(cases().values())),rows)
    for key,c in sorted(cases().items()):
        package = c["package"]
        d = key.split("-")[-1]
        j = 0 if c["results"][0][0]!=c["results"][0][1] else 1
        if len(set(c["results"][j]))==1:
            j = 0
        site = []
        for i,row in enumerate(tables[key]):
            counts = Counter()
            for z,actions in worlds(c,j):
                for k,choice in actions.items():
                    counts[k]+= row["expected"][z]!=row["available"][choice]
            summary = {k:F(v,40) for k,v in counts.items()}
            action = dict(package=package,destination=d,probe=i,calibration=j,any_error=int(errors(row)),
                          changed_output=int(row["available"][0]!=row["available"][1]),**summary,
                          gain=summary["fixed"]-summary["informed"])
            items.append(action)
            site.append(action)
        av = {k:mean(x[k] for x in site) for k in (*counts.keys(),"gain")}
        check(tuple(av[k] for k in ("fixed","informed","reversed"))==check_ref[package,d],
              "different estimators")
        directions.append(dict(package=package,destination=d,calibration=j,**av))
    info = collapsed(items)
    info["success_only"] = collapsed([r for r in items if not r["any_error"]])
    info["nonzero"] = dict(Counter("positive" if r["gain"]>0 else "negative" if r["gain"]<0
                                  else "zero" for r in items))
    return info,directions,items


def collapsed(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["package"]].append(r)
    cells = ("fixed","informed","reversed","keep","switch","known","gain")
    summary = {k:mean(r[k] for r in rows) for k in cells}
    package = {p:{k:mean(r[k] for r in items) for k in cells} for p,items in sorted(groups.items())}
    contributions = [(sum(r["gain"] for r in items),len(items)) for items in groups.values()]
    return dict(n=len(rows),by_package=package,**summary,sensitivity=deletion(contributions))


def binding_action(item, key, informed=True):
    """Exploratory comparator. Optimize the historical output costs for a visible binding."""
    m = item.meta
    costs = cases()[key]["loss"]
    modal = m["shown"] ^ m["start"] ^ int(item.arm=="low")
    check(item.arm in ("high","low") and key==m["case"]+"-"+("old","new")[m["start"]],
          "wrong binding address")
    weights = [9 if z==modal else 1 for z in (0,1)] if informed else [1,1]
    losses = [sum(costs[z][a]*weights[z] for z in (0,1)) for a in (0,1)]
    action = int(losses[1]<losses[0])
    return "AB"[action ^ m["start"] ^ m["flip"]]


def bridge(choices,table,received=None):
    """Conditional mismatch for identical installed directions, without extrapolation."""
    output = panels(table)
    records = []
    for item,k in choices:
        m = item.meta
        address = m["case"]+"-"+("old","new")[m["start"]]
        if item.arm in ("high","low") and address in output:
            def evaluate(inputs):
                costs = release_call(item,k,inputs)
                for rule in ("calibrated","blind"):
                    choice = binding_action(item,address,rule=="calibrated")
                    costs[rule] = release_call(item,choice,inputs)["model"]
                return costs
            value = evaluate(output)
            valid_rows = [row for row in output[address] if not errors(row)]
            condition = None
            if valid_rows:
                value_ok = evaluate({address:valid_rows})
                condition = {name:F(n,10*len(valid_rows)) for name,n in value_ok.items()}
                if k is None:
                    condition["model"] = F(1)
            records.append(dict(package=item.name,uid=item.uid,usable=int(k is not None),
                                missing=received is not None and item.uid not in received,
                                all={name:F(n,40) for name,n in value.items()},successful=condition,
                                successes=len(valid_rows)))
    check(len(records)==28,"bridge size")
    def combine(selected,how):
        weight = lambda r:1 if how=="all" else r["successes"]
        total = sum(weight(r) for r in selected)
        if not total:
            return None
        return {k:sum(r[how][k]*weight(r) for r in selected if weight(r))/total
                for k in ("model","follow_mode","keep","switch","calibrated","blind")}
    def bound(select):
        return mean(select(r["all"]["keep"],r["all"]["switch"]) if r["missing"]
                    else r["all"]["model"] for r in records)
    return dict(n=len(records),usable=sum(r["usable"] for r in records),penalized=combine(records,"all"),
                missing=sum(r["missing"] for r in records),best_completion=bound(min),
                worst_valid_completion=bound(max),
                valid_only=combine([r for r in records if r["usable"]],"all"),
                successes=sum(r["successes"] for r in records)//4,success_only=combine(records,"successful"),
                packages={p:combine([r for r in records if r["package"]==p],"all")
                          for p in sorted({r["package"] for r in records})})
