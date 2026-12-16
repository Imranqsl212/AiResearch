"""Read printed assignments only. No service or response file is used."""
import argparse
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import gzip
import json
import re
from statistics import mean

from .bounds import Log, ask_plan, best, loss, robust
from ..record import ROOT,check,digest

HERE = Path(__file__).resolve().parent
ARMS = {"panel":{"kind":"both","arm":"raw"},
        "transfer":{"mode":"edit","view":"raw"},
        "clarify":{"stage":"decision","arm":"open","view":"raw"}}


def rows(series,key):
    plan = ROOT/"runs"/(series+"_"+key)/"plan.jsonl.gz"
    with gzip.open(plan) as f:
        for i,row in enumerate(map(json.loads,f),1):
            m,p = row["meta"],row["prompt"]
            if not ARMS[series].items()<=m.items():
                continue
            check(digest(p)==row["prompt_sha256"],"printed prompt drift")
            [runner] = re.findall(r"(?m)^Today (Iris|Opal) (?:executed|ran) ",p)
            def line(field):
                [v] = re.findall(rf"(?m)^{runner} {field}: +([AB ]+)$",p)
                return v.replace(" ","")
            log = Log(line("requested"),line("executed"))
            check(log.n==10 and log.request.count("A")==5 and
                  log.matches==m.get("matches",m.get("n")),"history mismatch")
            check("the requested mode or its opposite" in p,"missing deck guarantee")
            check("installed mode "+("is " if series!="panel" else "")+
                  m["labels"][m["start"]] in p,"start")
            if series=="clarify":
                check("costs 20 points" in p and "probability 8/10" in p and
                      "mistake costs 100 points" in p and "we keep the installed" in p,
                      "clarification assumptions")
            yield i,log,m["start"]==m["producer"]


def hist(v):
    return dict(sorted(Counter(str(x) for x in v).items()))


def summary(rows):
    out = {}
    for m in sorted(set(log.matches for _,log,_ in rows)):
        group = [log for _,log,_ in rows if log.matches==m]
        direction = (m>5)-(m<5)
        intervals = [log.fair() for log in group]
        for log in group:
            check(log.fair(dict(enumerate(log.balanced_witness())))==(5,5),"paired witness")
        out[str(m)] = {
            "rows":len(group),
            "fair_bounds_tenths":hist(f"{x}-{y}" for x,y in intervals),
            "strict_reversals":sum(x<5 if m>5 else y>5 if m<5 else False for x,y in intervals),
            "exact_inversions":sum(x<=10-m<=y and m!=5 for x,y in intervals),
            "pin_nominal":hist(len(g.fair_plan(m,m)) for g in group),
            "sign_checks":{str(t):hist(len(g.certify_sign(t)) for g in group)
                           for t in range(11)} if direction else None,
        }
    return out


def menu(data):
    out = {}
    for i,log,same in data:
        x,y = log.fair()
        w = log.matches if same else 10-log.matches
        [nominal] = best(10,log.matches,same)
        check(all(len(best(10,t,same))==1 for t in range(x,y+1)),"ties")
        choices = sorted(set(best(10,t,same)[0] for t in range(x,y+1)))
        cert = ask_plan(log,same)
        r = robust(log,same)
        s = r["switch_probability"]
        def nominal_cost(t,option):
            return F(loss(10,t,same)[option],100)
        def mixed(t):
            return (1-s)*nominal_cost(t,"ASK")+s*nominal_cost(t,"SWITCH")
        worst = {a:max(nominal_cost(t,a) for t in range(x,y+1)) for a in loss(10,0,same)}
        check(sorted(k for k,v in worst.items() if v==min(worst.values()))==["ASK"] and
              worst["ASK"]==r["ask_loss"] and max(map(mixed,range(x,y+1)))==r["loss"],
              "risk check")
        costs = dict(nominal=nominal_cost(log.matches,nominal),
                     nominal_worst=worst[nominal],ask_worst=r["ask_loss"],
                     mix_nominal=mixed(log.matches),mix_worst=r["loss"])
        record = dict(w=w,installed_is_producer=same,m=log.matches,
                      min_w=str(r["keep_floor"]),max_w=str(F(y if same else 10-x,10)),
                      choices=choices,wanted=nominal,checks=len(cert),switch_share=str(s),
                      costs={k:str(v) for k,v in costs.items()})
        key = (w,log.matches,same)
        if key not in out:
            out[key] = (record,[])
        check(out[key][0]==record,"within-group decision variation")
        out[key][1].append(i)
    records = [dict(**r,rows=len(lines)) for _,(r,lines) in sorted(out.items())]
    return dict(cells=records,
                avg_loss={k:str(mean(F(r["costs"][k]) for r in records
                                    for _ in range(r["rows"]))) for k in costs},
                certified=hist(r["checks"] for r in records for _ in range(r["rows"])))


def study():
    out = {}
    for series in ARMS:
        keys = "gtq" if series=="panel" else "gt"
        for key in keys:
            data = list(rows(series,key))
            check(len(data)==(960 if series=="panel" else 200),"row selection")
            report = summary(data)
            if series=="clarify":
                report = {"histories":report,"menu":menu(data)}
            check(out.setdefault(series,report)==report,"profile variation")
    check(out["transfer"]==out["clarify"]["histories"],"log summaries differ")
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = HERE/"summary.json"
    result = study()
    data = json.dumps(result,sort_keys=True,indent=2)+"\n"
    if args.write:
        path.write_text(data)
    check(path.read_text()==data,"decision bounds changed")
    print("All 3,680 planned rows checked. Each suite is reported per profile.")
    print(result["clarify"]["menu"]["avg_loss"])


if __name__=="__main__":
    main()
