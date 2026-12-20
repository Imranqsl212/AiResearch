"""Separately sealed source-argument sensitivity. Does not run third-party tests."""
from __future__ import annotations
from argparse import ArgumentParser
from collections import defaultdict,Counter
from fractions import Fraction as F
from pathlib import Path
from statistics import mean
import platform
import time

from paper.astra_tse.holdout import audit
from paper.astra_tse.replay import worker
from paper.astra_tse.replay.audit import load,pack,raw_pairs
from ..design import cases
from ..execute import config,collect,exclusive,CACHE,write_new,RECORD
from ..guard import stamp,check
from ..impact import errors,worlds
from ..transport import PRIVATE,Guarded,encode,file_hash,sha
from .select import HERE,stored,extract

RAW = PRIVATE/"source-arguments"
SAVED = RECORD/"source_calls.jsonl.gz"
LOCK = HERE/"plan.json"


def design():
    info,main = config()
    files = {name:file_hash(HERE/name) for name in ("PROTOCOL.md","arguments.json","driver.py","select.py","run.py")}
    rows = []
    for arg in stored():
        source = [r for r in main if r["project"]==arg["project"] and r["probe"]==0]
        check(len(source)==12,"matched input frame")
        for r in source:
            rows.append(dict(r,probe=arg["probe"],position=len(rows)+1))
    check(len(rows)==300,"exploratory panel size")
    return dict(base=info,additional=files,assignment=sha(encode(rows))),rows


def verify():
    info,rows = design()
    check(encode(info)+b"\n"==LOCK.read_bytes(),"addendum drift")
    return info,rows


def execute(caches,limit):
    info,rows = verify()
    check(platform.python_version()==info["base"]["python"] and 1<=limit<=len(rows),"environment")
    check(extract(caches)==stored(),"source argument census")
    label = "source-"+stamp().replace(":","-")
    with exclusive(), Guarded(PRIVATE/"checks",label,time.time()+3600) as guard:
        guard.wait_green()
        original = worker.DRIVER
        try:
            worker.DRIVER = HERE/"driver.py"
            worker.preflight()
            guard.rest(3)
            collect(guard,info,rows,caches,limit,RAW,SAVED)
        finally:
            worker.DRIVER = original


def summarize(values):
    def combine(rows,by_occurrence):
        if not rows:
            return None
        w = [r["occurrences"] if by_occurrence else 1 for r in rows]
        return {policy:sum(r[policy]*n for r,n in zip(rows,w,strict=True))/sum(w)
                for policy in ("fixed","informed","reversed","gain")}
    return dict(input_directions=len(values),differ=sum(r["sensitive"] for r in values),
                error=sum(r["error"] for r in values),unique=combine(values,False),
                frequency=combine(values,True),successful=combine([r for r in values if not r["error"]],False))


def analyze(table):
    src = {(r["project"],r["variant"],r["probe"],r["setting"]):r["result"]
           for r in table if r["entries"]>0}
    check(len(src)==300,"missing or untraced")
    units,groups,results = [],defaultdict(list),{}
    checked = Counter()
    for arg in stored():
        p,i = arg["project"],arg["probe"]
        for d in ("old","new"):
            s = "old" if d=="new" else "new"
            key = arg["case"]+"-"+d
            c = cases()[key]
            available = [src[p,v,i,"omit"] for v in (d,d+"_patch")]
            desired = [src[p,s,i,k] for k in (d,s)]
            checked["agree"]+=sum(available[a]==src[p,v,i,k] for a,(v,k) in enumerate(((d,d),(d+"_patch",s))))
            checked["stable"]+=sum(src[p,d,i,k]==src[p,d+"_patch",i,k] for k in (d,s))
            checked["per_condition"]+=2
            j = next((j for j,pair in enumerate(c["results"]) if pair[0]!=pair[1]),0)
            counts = Counter()
            for z,actions in worlds(c,j):
                for rule,a in actions.items():
                    counts[rule]+= int(available[a]!=desired[z])
            values = {rule:F(n,40) for rule,n in counts.items()}
            unit = dict(package=p,destination=d,probe=i,occurrences=len(arg["sources"]),
                        error=errors(dict(expected=desired,available=available)),
                        sensitive=available[0]!=available[1],gain=values["fixed"]-values["informed"],**values)
            units.append(unit)
            groups[p].append(unit)
    for p,vals in groups.items():
        results[p] = summarize(vals)
        results[p]["by_destination"] = {d:summarize([r for r in vals if r["destination"]==d])
                                        for d in ("old","new")}
    overall = {name:{policy:mean(r[name][policy] for r in results.values())
                for policy in ("fixed","informed","reversed","gain")} for name in ("unique","frequency")}
    return dict(packages=results,equal_packages=overall,checks=dict(checked)),units


def read():
    info,rows = verify()
    stats,table,_ = audit.validate(info,rows,load(SAVED))
    check(stats["received"]==len(rows),"unavailable completed panel")
    result,units = analyze(table)
    return dict(result,dispatch=stats),units,table


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("freeze","execute","seal","verify"))
    p.add_argument("--cache",type=Path,nargs="+",default=CACHE)
    p.add_argument("--limit",type=int,default=300)
    args = p.parse_args()
    if args.action=="freeze":
        check(not LOCK.exists(),"already frozen")
        check(extract(args.cache)==stored(),"input provenance")
        write_new(LOCK,encode(design()[0])+b"\n")
        print(file_hash(LOCK))
        return
    if args.action=="execute":
        return execute(args.cache,args.limit)
    if args.action=="seal":
        info,rows = verify()
        pairs = raw_pairs(RAW,rows)
        status,_,_ = audit.validate(info,rows,pairs)
        check(status["received"]==len(rows),"incomplete source panel")
        write_new(SAVED,pack(pairs))
    s,_,_ = read()
    print(s["dispatch"],s["equal_packages"],s["checks"])


if __name__=="__main__":
    main()
