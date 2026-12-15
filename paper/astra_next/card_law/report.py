"""Numerical cross-checks and conditional evaluation with one shared deck per block."""
import argparse
from collections import defaultdict,Counter
from fractions import Fraction as F
import json
import gzip

from .study import study,HERE
from .blocks import planned,design,frontier,guarantees,values
from ..record import ROOT,check,finished


def reconcile():
    local = study()
    other = json.loads((ROOT/"card_check"/"evidence.json").read_bytes())
    for name,profile in other["profiles"].items():
        series = local[name.split("_")[0]]
        for m,report in profile["by_rate"].items():
            for k in ["rows","strict_reversals","fair_bounds_tenths"]:
                check(report[k]==series[m][k],"independent bound "+name+" "+m+" "+k)
            if m!="5":
                for method,tol in [("fair","0"),("free","10")]:
                    check(report["minimum_checks_"+method]==series[m]["sign_checks"][tol],
                          "probe disagreement")
    check(len(other["profiles"])==5,"independent comparison")
    common = design()
    joint = json.loads((ROOT/"coupled_check"/"results.json").read_bytes())["shared"]
    check(joint["minimum_probes_per_profile"]==common["shared_probes"] and
          joint["frontier"]==common["ideal_corners"][::-1],"independent ticket bounds")
    for m,y in joint["by_match_count"].items():
        check(common["shared_by_count"][m]=={str(y["minimum_probes"]):10},"block probes")
    costs = local["clarify"]["menu"]["avg_loss"]
    for k in ["nominal","ask"]:
        check(joint["policies"][k]["separate_row_worst"]==costs[k+"_worst"],"row risk")
    return common


def policy(blocks):
    def measure(scores,tickets,expected):
        means,table = values(blocks,tickets,scores)
        check(abs(float(means["nominal"])-expected)<1e-10,"clarification loss drift")
        g = list(tickets.values()).count("other")
        limit = guarantees(g,means["nominal"])
        check(means["high"]>=limit,"below the frontier")
        grouped = defaultdict(Counter)
        for r in table:
            log = blocks[r["project"],r["m"]][0,0][0]
            grouped[log].update(lo=r["at_floor"],hi=r["at_ceiling"])
        shared = F(sum(max(v.values()) for v in grouped.values()),200)
        check(limit<=shared<=means["high"],"reused history")
        return dict(mean_points=means,pessimistic_grouped_by_log=shared,
                    oracle_corners=frontier(blocks,tickets),
                    oracle_worst_at_nominal_budget=limit,
                    above_oracle=means["high"]-limit,blocks=table)
    return measure


def evaluate():
    for k in "gt":
        finished(ROOT/"runs"/("clarify_"+k))
    saved = json.loads(gzip.decompress((ROOT/"clarify"/"results.json.gz").read_bytes()))
    reports = {}
    for k in "gt":
        blocks = planned(k)
        q = saved["models"][k]
        source = q["arms"]["open"]
        names = {t:l for b in blocks.values() for _,t,l in b.values()}
        a = {r["trial_id"]:r["action"] for r in source["paths"]}
        check(len(source["paths"])==len(a)==200 and a.keys()==names.keys(),"menu paths")
        actions = {t:("invalid" if x is None else x if x in ("ASK","LOG") else
                    ("KEEP" if x==names[t] else "SWITCH")) for t,x in a.items()}
        check(all(x in (None,"A","B","ASK","LOG") for x in a.values()),"bad delivery")
        tickets = {}
        for r in q["tickets"]:
            start = r["start"]
            if r["confirmation"]==start:
                continue
            key = r["uid"],start
            check(key not in tickets and r["joint"] in [0,1,None],"ticket controls")
            t = r["joint"] if r["valid"] else start
            tickets[key] = {start:"same",1-start:"other",None:"neither"}[t]
        check(len(tickets)==20,"missing tickets")
        measure = policy(blocks)
        score = lambda v:source["all"][v]["observed"]["mean_loss"]
        reports[k] = dict(actions=dict(Counter(actions.values())),tickets=dict(Counter(tickets.values())),
                          selection=measure(actions,dict.fromkeys(tickets,"other"),score("selection")),
                          implementation=measure(actions,tickets,score("implementation")))
    return reports


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--sealed",action="store_true")
    opt = p.parse_args()
    d = evaluate() if opt.sealed else reconcile()
    name = HERE/("readout.json" if opt.sealed else "design.json")
    content = json.dumps(d,indent=2,sort_keys=True,default=str)+"\n"
    if opt.write:
        name.write_text(content)
    check(name.read_text()==content,"stale "+name.name)
    print("Shared-deck checks passed",name.name)
