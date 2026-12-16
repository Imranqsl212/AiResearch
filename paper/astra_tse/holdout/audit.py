"""Validate the receipt prefix and score the prerecord of actions without importing source trees."""
from argparse import ArgumentParser
import ast
from collections import Counter
from datetime import datetime
import json
from pathlib import Path

from paper.astra_next.record import check, dump, obj_hash
from ..analysis.produce import csv_bytes,json_bytes
from ..replay.audit import load, pack, raw_pairs
from ..replay.collect import request
from ..replay.plan import CASES, SIDES
from .plan import HERE, expected
from .score import analyze

SAVED = HERE/"calls.jsonl.gz"
RESULT = HERE.parent/"results"


def validate(config,roster,pairs):
    check(len(pairs)<=len(roster),"too many calls")
    cases = {c["id"]:c for c in json.loads(CASES.read_bytes())[:60]}
    link,previous = obj_hash(config),None
    tables,rows,resources = {},[],[]
    for index,(a,b) in enumerate(pairs):
        task = roster[index]
        name = task["project"]
        case = cases[task["case"]]
        now = datetime.fromisoformat(a["utc"])
        check(a==dict(task=task,previous=link,request=obj_hash(request(case,task)),utc=a["utc"]),
              "unexpected invocation")
        check(now.utcoffset().total_seconds()==0 and (not previous or now>=previous),"time order")
        if b is None:
            check(index==len(pairs)-1,"unresolved attempt")
            break
        previous = datetime.fromisoformat(b["utc"])
        check(now<previous and previous.utcoffset().total_seconds()==0 and
              b["start"]==obj_hash(a) and set(b)=={"start","call","usage","utc"},"receipt")
        call = b["call"]
        check(set(call)=={"probe","choice","seen","observation"} and
              all(dump(call[k])==dump(task[k]) for k in ("probe","choice")), "input")
        metrics = b["usage"]
        check(set(metrics)=={"cpu","wall","peak_kib"} and 0<metrics["peak_kib"]<128*1024 and
              metrics["cpu"]>=0 and metrics["wall"]>0, "worker resources")
        side = SIDES.index(task["side"])
        installed = side^task["edit"]
        c,y = task["choice"],task["probe"]
        arg = ast.literal_eval(case[SIDES[installed if c is None else c]]["default"])
        seen,obs = call["seen"],call["observation"]
        check(isinstance(seen,list) and seen==[[type(arg).__name__,repr(arg)]]*len(seen),"typed trace")
        check(isinstance(obs,list) and ((len(obs)==2 and obs[0]=="ok" and seen) or
               (obs[0]=="error" and len(obs) in (2,3))), "observation")
        table = tables.setdefault(name,{})
        location = side,installed,y,c
        check(location not in table,"duplicate")
        if seen:
            table[location] = dump(obs)
        rows.append(dict(position=index+1,project=name,variant=task["variant"],probe=y,
                         setting="omit" if c is None else SIDES[c],entries=len(seen),
                         status=obs[0] if seen else "untraced",result=dump(obs)))
        resources.append(metrics)
        link = obj_hash(b)
    summary = dict(design=obj_hash(config),last_receipt=link,planned=len(roster),received=len(rows),
                   unresolved=len(pairs)-len(rows),unstarted=len(roster)-len(pairs),
                   events=sum(row["entries"] for row in rows),status=dict(Counter(r["status"] for r in rows)),
                   cpu_with_monitor=round(sum(x["cpu"] for x in resources),4),
                   peak_worker_kib=max((x["peak_kib"] for x in resources),default=0))
    return summary,rows,tables


def compute(pairs):
    info,calibration,tasks = expected()
    running,calls,tables = validate(info,tasks,pairs)
    results,rows,source = analyze(tables,calibration)
    results["dispatch"] = running
    results["consistency"] = dict(files=len(source),stable=sum(r["stable"] for r in source if r["edit"]),
                                  agree=sum(r["agrees"] for r in source))
    return results,calls,rows,source


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--folder",type=Path,help="inspect a fresh directory of caller receipts")
    p.add_argument("--write",action="store_true",help="store a new record or rebuild the report")
    args = p.parse_args()
    if args.folder:
        pairs = raw_pairs(args.folder,expected()[2])
    else:
        pairs = load(SAVED)
    data,calls,rows,checks = compute(pairs)
    print("Dispatch",data["dispatch"])
    print("Migration gain bounds",data["migration"]["bounds"])
    if args.folder and not args.write:
        return
    files = {SAVED:pack(pairs),RESULT/"holdout.json":json_bytes(data),
             RESULT/"holdout_calls.csv":csv_bytes(calls),RESULT/"holdout.csv":csv_bytes(rows),
             RESULT/"holdout_checks.csv":csv_bytes(checks)}
    for path,content in files.items():
        if args.write and path!=SAVED:
            path.write_bytes(content)
        elif args.write and path==SAVED and not path.exists():
            from paper.astra_next.record import create
            create(path,content)
        if path==SAVED:
            check(load(SAVED)==pairs,"packaged observations")
        else:
            check(path.read_bytes()==content,path.name)
    print(len(rows),"directed tests including same-release controls.",data["consistency"])


if __name__=="__main__":
    main()
