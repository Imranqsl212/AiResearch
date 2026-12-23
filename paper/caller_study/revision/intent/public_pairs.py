"""Explore the role of empty inputs and test files shared across repositories."""
from __future__ import annotations
from collections import defaultdict
from hashlib import file_digest
import argparse
import json
from pathlib import Path

from .public_httpx import check_pair, gathered
from .public_inputs import compact,digest,lines
from .stats import check, save

EMPTY = {digest(b"[]"),digest(b"{}")}


def extract(s9,archive):
    # Store only a digest of the path. Match back to the four original S9 indexes.
    previous=json.loads((archive/"sources.json").read_bytes())["s9"]
    for name in ("inventory.csv","sites.csv"):
        with (s9/name).open("rb") as f:
            check(file_digest(f,"sha256").hexdigest()==previous[name],"source "+name)
    ranks={x["repo"]:i for i,x in enumerate(lines(s9/"inventory.csv"),1)}
    ids={x["uid"]:x for x in lines(archive/"expected.csv") if x["panel"]=="A"}
    positions=set()
    found=defaultdict(set)
    for x in lines(s9/"sites.csv"):
        if x["panel"]!="A":
            continue
        uid = f"A{ranks[x['repo']]:03d}-"+x["key"]
        if uid in ids:
            h=x["file_sha256"]
            positions.add((uid,digest(x["path"].encode()),h))
            found[uid].add(h)
    check(set(ids)==set(found) and len(ids)==504,"expectation list")
    check(all(len(h)==int(ids[u]["file_count"]) for u,h in found.items()),"file coverage")
    check(len({(u[:4],p) for u,p,h in positions})==325 and len({h for _,_,h in positions})==249,
          "paths and copies")
    out=archive/"locations.csv"
    check(not out.exists(),"preserve original file index")
    save(out,[dict(uid=u,path_sha256=p,file_sha256=h) for u,p,h in sorted(positions)])


def sensitivity(records,locations):
    owners=defaultdict(set)
    paths=defaultdict(set)
    for row in locations:
        uid=row["uid"]
        owners[row["file_sha256"]].add(records[uid]["rank"])
        paths[uid].add((row["path_sha256"],row["file_sha256"]))
    check(set(paths)==set(records),"location coverage")
    result=[]
    for unshared,nonempty in ((False,False),(True,False),(False,True),(True,True)):
        retained=defaultdict(list)
        by_path=defaultdict(lambda:defaultdict(list))
        for uid,row in records.items():
            if nonempty and row["payload"] in EMPTY:
                continue
            chosen=[p for p,h in paths[uid] if not unshared or len(owners[h])==1]
            if chosen:
                rank=row["rank"]
                retained[rank].append(row)
                for p in chosen:
                    by_path[rank][p].append(row)
        groups={k:v for k,v in retained.items() if len({r["payload"] for r in v})>=2}
        count=paired=within=both=empty=0
        for rank,items in groups.items():
            count+=len(items)
            paired+=check_pair(items)
            within+=any(check_pair(c) for c in by_path[rank].values())
            both+=sum(r["match"]=="both" for r in items)
            empty+=sum(r["match"]=="both" and r["payload"] in EMPTY for r in items)
        check(0<=within<=paired<=len(groups) and empty<=both<=count,"nested totals")
        result.append(dict(unshared=int(unshared),nonempty=int(nonempty),projects=len(groups),
                           expectations=count,both=both,empty_both=empty,paired=paired,same_path=within))
    return result


def shapes(archive,work):
    """Keep no values or keys, only the top-level container type and size."""
    _,data,_=gathered(work)
    summarized=[]
    for x in lines(archive/"expected.csv"):
        uid=x["uid"]
        value=data.pop(uid)
        check(digest(compact(value))==x["input_sha256"],"input mismatch")
        summarized.append(dict(uid=uid,container="list" if isinstance(value,list) else "object",
                               size=len(value)))
    check(not data and not (archive/"shapes.csv").exists(),"shape coverage or duplicate")
    save(archive/"shapes.csv",summarized)


def branches(records,info):
    counts=defaultdict(lambda:defaultdict(int))
    check(len(info)==len(records) and {x["uid"] for x in info}==records.keys(),"shape linkage")
    for r in info:
        x=records[r["uid"]]
        size=int(r["size"])
        check(size>=0 and r["container"] in ("list","object"),"container")
        check((size==0)==(x["payload"] in EMPTY),"empty value cross-check")
        label="empty" if size==0 else "single_list" if size==1 and r["container"]=="list" else "other"
        z=counts[x["panel"],label]
        z["inputs"]+=1
        z["same_bytes"]+=int(x["byte_change"]=="0")
        z["same_value"]+=int(x["read_change"]=="0")
        z["both_match"]+=int(x["match"]=="both")
    return [dict(panel=p,shape=s,**z) for (p,s),z in sorted(counts.items())]


def calculate(archive,diagnostics):
    all_rows={r["uid"]:r for r in lines(diagnostics/"httpx_public.csv")}
    by_shape=branches(all_rows,list(lines(archive/"shapes.csv")))
    save(diagnostics/"httpx_public_shapes.csv",by_shape)
    records={u:r for u,r in all_rows.items() if r["panel"]=="A"}
    locs=list(lines(archive/"locations.csv"))
    check(len(records)==504 and all(r["measured"]=="1" for r in records.values()),"complete coverage")
    results=sensitivity(records,locs)
    all_projects,=[r for r in lines(diagnostics/"httpx_public_summary.csv")
                   if r["panel"]=="A" and r["scope"]=="all"]
    check(results[0]["paired"]==int(all_projects["masked_projects"]) and
          results[0]["both"]==int(all_projects["both"]) and
          results[0]["projects"]==int(all_projects["projects"]), "full set reconciliation")
    save(diagnostics/"httpx_public_pairs.csv",results)
    print("Rechecked pairs in",len(locs),"distinct expectation locations")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("diagnostics",type=Path)
    parser.add_argument("--s9",type=Path)
    parser.add_argument("--inputs",type=Path)
    args=parser.parse_args()
    if args.inputs:
        shapes(args.archive,args.inputs)
    if args.s9:
        extract(args.s9,args.archive)
    calculate(args.archive,args.diagnostics)
