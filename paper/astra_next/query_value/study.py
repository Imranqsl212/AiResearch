"""Leave out each repository owner when estimating the value of a question."""
import argparse
from collections import Counter
from fractions import Fraction as F
import gzip
import json
from itertools import product
from pathlib import Path

from ..record import ROOT, RUNS, check, create, digest
from ..clarify.plan import PANELS, PROFILES, base
from .rules import KEEP, TICKETS, decision, behavior, fit, minimax, regret, ticket_policy, shared

HERE = Path(__file__).resolve().parent
OUT = HERE/"results.json"
TAGS = ("keep","ideal_rule","other_owners","minimax","shared","oracle")


def owners():
    values = {u:info["repository"].split("/")[0].lower() for u,(_,info) in base.corpus().items()}
    check(len(values)==10 and len(set(values.values()))==9,"owner mapping")
    return values


def to_tickets(jobs,org):
    seen = set()
    grades = {}
    for t in jobs:
        u,s,y = t['uid'],t['start'],t['confirmation']
        check(t['trial_id'] not in seen and t["stage"]=="ticket","duplicate or wrong ticket")
        seen.add(t['trial_id'])
        check(u in org and s in (0,1) and y in (0,1) and t['joint'] in (0,1,None)
              and type(t["valid"]) is bool,"invalid ticket grade")
        if s!=y:
            delivered = t["joint"] if t["valid"] else s
            grades[u,s] = "repair" if delivered==y else ("retain" if delivered==s else "fail")
    check(len(jobs)==40 and {(j['uid'],j['start'],j['confirmation']) for j in jobs}
          ==set(product(org,(0,1),(0,1))) and len(grades)==20,"incomplete tickets")
    return grades


def summarize(rows):
    n = len(rows)
    total = {k:sum(r[k] for r in rows) for k in rows[0]}
    check(total['working']==total['faulty']==F(n,2),"expectation balance")
    check(total['loss']==n-total['repaired']-total['kept']+total['fee'],"loss accounting")
    return dict(n=n,**total,mean_points=100*total["loss"]/n)


def replay_arm(tickets,org,a,c):
    rates = [F(r,10) for r in base.MATCH]
    check(sorted(1-b for b in rates)==rates,"posterior weights")
    bound,t,mixture = shared([(b,a,c) for b in rates])
    policies = dict(zip(rates,mixture,strict=True))
    calibrated = {o:fit(tickets,org,o) for o in sorted(set(org.values()))}
    rows = {name:[] for name in TAGS}
    groups = []
    for u,s,z,r in product(org,(0,1),(0,1),base.MATCH):
        b = F(r if s!=z else 10-r,10)
        cls = tickets[u,s]
        choices = dict(keep=KEEP,ideal_rule=decision(b,a,c),other_owners=decision(b,a,c,*calibrated[org[u]]),
                       minimax=minimax(b,a,c),shared=policies[b],oracle=ticket_policy(b,a,c,cls))
        lower = behavior(choices["oracle"],b,a,c,cls)['loss']
        for tag,act in choices.items():
            scores = behavior(act,b,a,c,cls)
            check(0<=scores['loss']-lower<=regret(act,b,a,c),"oracle or regret")
            rows[tag].append(dict(**scores,excess=scores['loss']-lower))
        groups.append(org[u])
    check(len(groups)==200,"offer count")
    totals = {k:summarize(v) for k,v in rows.items()}
    check(totals["shared"]["excess"]<=200*bound,"shared bound violated")
    by_owner = {o:{k:summarize([r for i,r in zip(groups,v,strict=True) if i==o])["mean_points"]
                   for k,v in rows.items()} for o in calibrated}
    owner_mean = {k:sum(g[k] for g in by_owner.values())/len(by_owner) for k in TAGS}
    return dict(totals=totals,by_owner_points=by_owner,equal_owner_points=owner_mean,
                minimax_per_ticket=dict(bound=bound,dual=t,policy=mixture))


def crosscheck(offer,reported):
    for tag,key in (("ideal_rule","threshold"),("keep","keep")):
        expected = reported["all"]["implementation"][key]
        actual = offer["totals"][tag]
        for field in ("working","faulty","kept","repaired","informative","loss","orders","fee"):
            check(100*actual[field]==expected["price" if field=="fee" else field],"ticket crosscheck "+field)


def profile(data,org):
    jobs = to_tickets(data["tickets"],org)
    result = {}
    for arm,(_,price,rate) in PANELS.items():
        result[arm] = replay_arm(jobs,org,F(rate,10),F(price,100))
        crosscheck(result[arm],data["arms"][arm])
    check(result["open"]==result["standard"],"presentation changed policy")
    controls = data["ticket_controls"]["switch"]
    counts = Counter(jobs.values())
    check(counts["repair"]==controls["guarded"] and controls["rows"]==20,"guarded tickets")
    return dict(switch_tickets={k:counts[k] for k in TICKETS},
                calibration={o:fit(jobs,org,o) for o in sorted(set(org.values()))},arms=result)


def study():
    check(all((RUNS/("clarify_"+k)/"seal.json").is_file() for k in PROFILES),"clarification not closed")
    raw = gzip.decompress((ROOT/"clarify/results.json.gz").read_bytes())
    data = json.loads(raw)["models"]
    org = owners()
    check(set(data)==set(PROFILES),"profiles")
    return dict(clarification_sha256=digest(raw),owners=org,profiles={k:profile(data[k],org) for k in data})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    results = study()
    saved = json.dumps(results,default=str,sort_keys=True,indent=2)+"\n"
    if args.write:
        create(OUT,saved)
    check(saved.encode()==OUT.read_bytes(),"query policy drift")
    for k,m in results["profiles"].items():
        print(k,m["switch_tickets"])
        for a,d in m["arms"].items():
            print(a,{key:round(float(t["mean_points"]),3) for key,t in d["totals"].items()})


if __name__=="__main__":
    main()
