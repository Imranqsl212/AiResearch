"""Exact prompt-only design and paired decisions for two-letter changes."""
import argparse
from collections import Counter
from itertools import chain
import json
from pathlib import Path

from ..record import RUNS, check, digest, dump, create
from .graph import key, context_rows, pairs, ceiling

HERE = Path(__file__).resolve().parent
PROFILES = ("q","g","t")


def pool(items):
    rows = list(items)
    check(rows and all(r.keys()==rows[0].keys() for r in rows),"different metrics")
    return {k:sum(r[k] for r in rows) for k in rows[0]}


def design():
    first = context_rows("q","both")
    edges = {k:pairs(v) for k,v in first.items()}
    for p in PROFILES:
        for layout in ("both","map"):
            records = context_rows(p,layout)
            check({k:pairs(v) for k,v in records.items()}==edges,"different swaps")
            for k,group in records.items():
                for j,row in group.items():
                    check(row[:3]==first[k][j][:3],"execution drift")
    totals = pool({k:len(v) for k,v in d.items()} for d in edges.values())
    check(totals==dict(swap=800,boundary=500,adjacent=172,run=72,disjoint=152),"pair counts")
    contexts = {}
    for ctx,values in edges.items():
        contexts[ctx] = dict(counts={k:len(v) for k,v in values.items()},
                             contrast_digest=digest(dump(values)),
                             positions=ceiling(first[ctx],values["swap"]),
                             histogram=ceiling(first[ctx],values["swap"],True))
    ceilings = {z:{k:[sum(c[z][k][j] for c in contexts.values()) for j in range(5)]
                      for k in ("fixed","adaptive")} for z in ("positions","histogram")}
    return dict(counts=totals,contexts=contexts,ceilings=ceilings),edges


def compare(edges,resp):
    n = len(edges)
    count = Counter()
    lo = hi = 0
    for u,v in edges:
        x,y = resp[u],resp[v]
        check(all(z is None or type(z) is bool for z in (x,y)),"invalid code")
        if x is None or y is None:
            count["incomplete"] += 1
        else:
            count[{(False,True):"gain",(True,False):"loss",
                   (True,True):"follow_twice",(False,False):"invert_twice"}[x,y]] += 1
        lo += (y is True)-(x is not False)
        hi += (y is not False)-(x is True)
    check(sum(count.values())==n,"pair denominator")
    summary = {k:count[k] for k in ("gain","loss","follow_twice","invert_twice","incomplete")}
    return dict(n=n,unique_endpoints=len(set(chain.from_iterable(edges))),**summary,
                net=count["gain"]-count["loss"],lower=lo,upper=hi)


def score(edges,observations,kind,profile):
    records = context_rows(profile,kind)
    blocks = {k:{} for k in edges}
    for r in observations:
        if r["kind"]==kind and r["arm"]=="raw":
            k,j = key(r),r["row"]
            check(j not in blocks[k] and records[k][j][-1]==r["prompt"],"prompt mismatch")
            blocks[k][j] = r["follows"]
    check(all(len(v)==60 for v in blocks.values()),"incomplete responses")
    summary = {}
    for tag in next(iter(edges.values())):
        scores = {ctx:compare(g[tag],blocks[ctx]) for ctx,g in edges.items()}
        row = dict(all=pool(scores.values()),contexts=scores)
        if tag=="swap":
            row["by_task"] = {task:pool(r for k,r in scores.items() if k.split("-")[0]==task)
                              for task in sorted({k.split("-")[0] for k in scores})}
            row["by_action"] = {act:pool(r for k,r in scores.items() if (k[-1]==k[-3])==keeps)
                                for act,keeps in (("retain",True),("edit",False))}
        summary[tag] = row
    return summary


def output(stem,data,write):
    dest = HERE/(stem+".json")
    raw = json.dumps(data,sort_keys=True,indent=2)+"\n"
    if write:
        create(dest,raw)
    check(raw.encode()==dest.read_bytes(),"transpositions "+stem)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--design",action="store_true")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    report,edges = design()
    output("design",report,args.design and args.write)
    print(report["counts"],report["ceilings"])
    if not args.design:
        check(all((RUNS/("panel_"+k)/"seal.json").is_file() for k in PROFILES),"unclosed panel")
        from ..panel_score import observations
        result = {}
        for k in PROFILES:
            rows = observations(k)
            result[k] = {kind:score(edges,rows,kind,k) for kind in ("both","map")}
            for kind,stats in result[k].items():
                print(k,kind,{z:(r["all"]["net"],r["all"]["n"]) for z,r in stats.items()})
        output("results",result,args.write)


if __name__=="__main__":
    main()
