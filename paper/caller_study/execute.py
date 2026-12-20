"""Serial local measurement of complete finite action spaces, never generated code."""
from __future__ import annotations
import argparse
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import platform
import time

from paper.astra_next.record import create, dump, obj_hash, utc
from paper.astra_tse.holdout import audit
from paper.astra_tse.holdout.plan import expected
from paper.astra_tse.replay import worker
from paper.astra_tse.replay.audit import load, pack, raw_pairs
from paper.astra_tse.replay.collect import entries, materials, request, resume
from paper.astra_tse.replay.plan import CASES
from .design import HERE, ROOT, cases
from .guard import check, stamp
from .lock import verify
from .operations import OPS
from .transport import Guarded, PRIVATE, encode, sha

CACHE = [ROOT/"paper/astra_next/release_expansion/.cache",ROOT/".research-state/followup/defsrc"]
RECORD = HERE/"records"
CALLS = RECORD/"new_calls.jsonl.gz"
STD = RECORD/"stdlib.json"
RAW = PRIVATE/"isolated"
SENTINEL = "4879a38307a3e468b687d77c5a6a9fc992960298"


@contextmanager
def exclusive():
    PRIVATE.mkdir(exist_ok=True,parents=True)
    with (PRIVATE/"execution.lock").open("a") as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        os.nice(16)
        yield


def config():
    earlier,_,rows = expected()
    return dict(protocol=verify(),commit=SENTINEL,addresses=earlier["schedule_sha256"],
                python=earlier["python"]),rows


def build_cases():
    return {c["id"]:c for c in json.loads(CASES.read_bytes())[:60]}


def inventory(caches):
    _,rows = config()
    registry = build_cases()
    used = set()
    for row in rows:
        if row["tree"] in used:
            continue
        materials(caches,registry[row["case"]],row)
        used.add(row["tree"])
    check(len(used)==28,"not all source trees available")
    print("Verified 28 source trees and target files without imports.")


def run_std(guard,info):
    check(not STD.exists(),"the standard panel is already sealed")
    start = PRIVATE/"stdlib-start.json"
    end = PRIVATE/"stdlib-end.json"
    check(not end.exists(),"prior completed standard panel")
    guard.wait_green()
    record = dict(utc=stamp(),config=info,operations=24,attempts=192)
    if not start.exists():
        create(start,dump(record)+"\n")
    saved = json.loads(start.read_bytes())
    check(saved==dict(record,utc=saved["utc"]),"standard start changed")
    record = saved
    results = []
    pieces = PRIVATE/"standard-receipts"
    pieces.mkdir(exist_ok=True)
    for k,op in enumerate(OPS):
        a,b = entries(pieces,k+1)
        item = dict(panel=obj_hash(record),api=op.api,index=k)
        if a.exists():
            check(json.loads(a.read_bytes())==item and b.exists(),"unresolved operation, no retry")
            results.extend(json.loads(b.read_bytes()))
            continue
        check(not b.exists(),"standard result without a start")
        if k and k%8==0:
            guard.series_break()
        guard.wait_green()
        create(a,dump(item)+"\n")
        batch = []
        for i,x in enumerate(op.tests):
            batch.append(dict(api=op.api,test=i,input=repr(x),
                              outputs=[op.result(x,j) for j in (0,1)]))
        create(b,dump(batch)+"\n")
        results.extend(batch)
        if (k+1)%8==0:
            print(stamp(),len(results)*2,"of 192 setting-input observations",flush=True)
    create(end,dump(dict(start=obj_hash(record),utc=stamp(),results=results))+"\n")
    return record,json.loads(end.read_bytes())


def read_std(path=STD):
    record = json.loads(path.read_bytes())
    start,end = record
    check(start["config"]==config()[0] and start["operations"]==24 and start["attempts"]==192 and
          end["start"]==obj_hash(start) and start["utc"]<=end["utc"],"standard panel identity")
    ans = {op.api:[] for op in OPS}
    check(len(end["results"])==96,"standard test rows")
    for i,r in enumerate(end["results"]):
        op = OPS[i//4]
        check(r["api"]==op.api and r["test"]==i%4 and r["input"]==repr(op.tests[i%4])
              and len(r["outputs"])==2 and all(type(v) is str for v in r["outputs"]),"standard input identity")
        ans[op.api].append(r["outputs"])
    return ans


def collect(guard, info, rows, caches, count, folder=RAW, sealed=CALLS):
    check(not sealed.exists(),"new calls already sealed")
    folder.mkdir(exist_ok=True)
    registry = build_cases()
    start,link = resume(folder,info,rows)
    audit.validate(info,rows,raw_pairs(folder,rows))
    check(start<len(rows),"all caller records complete")
    prev = source = None
    previous_end = time.monotonic()
    for row in rows[start:start+count]:
        if row["position"]!=start+1 and (row["position"]-1)%12==0:
            guard.series_break()
        guard.wait_green()
        case = registry[row["case"]]
        if row["tree"]!=prev:
            source = materials(caches,case,row)
            prev = row["tree"]
        pos = row["position"]
        task = request(case,row)
        a,b = entries(folder,pos)
        single = guard.before_worker(previous_end)
        if single:
            print(stamp(),"one isolated call",pos,flush=True)
        launched = dict(task=row,previous=link,request=obj_hash(task),utc=utc())
        create(a,dump(launched)+"\n")
        results,usage = worker.execute_once(source,task)
        call, = results
        check(all(dump(call[k])==dump(row[k]) for k in ("probe","choice")),"input identity")
        received = dict(start=obj_hash(launched),call=call,usage=usage,utc=utc())
        create(b,dump(received)+"\n")
        previous_end = time.monotonic()
        link = obj_hash(received)
        if not pos%24 or pos==start+count:
            print(stamp(),pos,"of",len(rows),link[:12],flush=True)
        guard.rest(6 if single else 0.35)


def write_new(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        with path.open("xb") as f:
            f.write(raw)
    check(path.read_bytes()==raw,"record changed "+path.name)


def seal():
    info,rows = config()
    if (PRIVATE/"stdlib-end.json").exists():
        std = [json.loads((PRIVATE/("stdlib-"+tag+".json")).read_bytes()) for tag in ("start","end")]
        write_new(STD,encode(std)+b"\n")
        print("standard panel",len(read_std()),sha(STD.read_bytes()))
    if RAW.exists():
        pairs = raw_pairs(RAW,rows)
        status,_,_ = audit.validate(info,rows,pairs)
        check(status["received"]==336,"caller panel incomplete")
        write_new(CALLS,pack(pairs))
        check(load(CALLS)==pairs,"saved caller records")
        print("caller panel",status,sha(CALLS.read_bytes()))


def validated_calls():
    info,rows = config()
    stats,table,_ = audit.validate(info,rows,load(CALLS))
    check(stats["received"]==336,"caller coverage")
    return stats,table


def panels(table):
    src = {(r["project"],r["variant"],int(r["probe"]),r["setting"]):r["result"]
           for r in table if int(r["entries"])>0}
    check(len(src)==336,"untraced or repeated call, full panel unavailable")
    result = {}
    for key,c in cases().items():
        p,dst = c["package"],key.split("-")[-1]
        ref = {"old":"new","new":"old"}[dst]
        result[key] = [dict(expected=[src[p,ref,i,k] for k in (dst,ref)],
                            available=[src[p,k,i,"omit"] for k in (dst,dst+"_patch")])
                       for i in range(4)]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("inventory","standard","isolated","seal","verify"))
    parser.add_argument("--cache",type=Path,nargs="+",default=CACHE)
    parser.add_argument("--count",type=int,default=336)
    args = parser.parse_args()
    if args.action=="inventory":
        return inventory(args.cache)
    if args.action=="seal":
        return seal()
    if args.action=="verify":
        status,table = validated_calls()
        print(status,len(panels(table)),"directions,",len(read_std()),"operations")
        return
    info,rows = config()
    check(platform.python_version()==info["python"] and 0<args.count<=len(rows),"interpreter or size")
    label = args.action+"-"+stamp().replace(":","-")
    with exclusive(),Guarded(PRIVATE/"checks",label,time.time()+3600) as guard:
        guard.wait_green()
        if args.action=="standard":
            run_std(guard,info)
            print("Recorded 192 Python evaluations",stamp())
        else:
            original = worker.DRIVER
            try:
                worker.DRIVER = HERE/"one_call.py"
                worker.preflight()
                guard.rest(3)
                collect(guard,info,rows,args.cache,args.count)
            finally:
                worker.DRIVER = original


if __name__=="__main__":
    main()
