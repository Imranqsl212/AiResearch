"""Recover the existing 960 transfer decisions/profile from original launch logs.

This optional provenance stage uses the local project and previously recorded
receipts. The offline supplement starts from the resulting decision table.
No inference, downloads or model libraries.
"""
from __future__ import annotations
import argparse
from collections import Counter
import csv
import gzip
import json
from pathlib import Path

from ... import design as d
from ...transport import encode, sha, file_hash
from ...followup.gpu import body
from ...kaggle.audit import request_hash
from .maccontrol import ready
from .select_projects import write_csv

P=Path(__file__).resolve().parents[2]
PRIOR=P/"output"/"Combined"/"Statistics"
GROUPS={"original","seven","large","small","other","cross"}


def find(root,key):
    if key=="original":
        return P/"records"/"kaggle"
    folder=root/key
    if not (folder/"outcome.json").exists():
        folder=root/"budget"/"outputs"/key
        if (folder/"choice").is_dir():
            folder=folder/"choice"
    return folder


def parse(result):
    if result is not None and result["finish"]=="stop":
        try:
            value=json.loads(result["reply"])
            if value in ("A","B"):
                return value
        except (ValueError,RecursionError):
            pass
    return "unusable"


def retrieve(root,row,items):
    group,f=row["group"],row["model"]
    folder=find(root,group)
    path=folder/(f+".jsonl.gz")
    info=json.loads((folder/"outcome.json").read_bytes())
    identity=json.loads((folder/(f+".json")).read_bytes())
    model=identity["profile"]["reported"]
    archive=file_hash(path)
    n=int(row["assigned"])
    if not (archive==info["lanes"][f]["digest"] and info["study"]==identity["study"]
            and (group=="original" or (row["archive"]==archive and info["study"]==row["study"]))
            and info["lanes"][f]["starts"]==info["lanes"][f]["ends"]==n==int(row["received"])):
        raise ValueError("Wrong ledger "+f)
    settings=d.settings("transfer1")
    if settings!=d.settings("transfer2"):
        raise ValueError("unexpected settings")
    requests={}
    for x in items:
        ch=sha(encode(body(model,[x.message,x.labels,True,*settings])))
        if request_hash(model,x.message,x.labels,settings)!=ch:
            raise ValueError("request encoding")
        requests[ch]=x
    if len(requests)!=960:
        raise ValueError("duplicate transfer request")
    matched={}
    prev=sha(encode(identity))
    with gzip.open(path,"rb") as stream:
        lines=iter(stream)
        i=0
        for i,(first,second) in enumerate(zip(lines,lines,strict=True),1):
            a,b=json.loads(first),json.loads(second)
            if not (a.get("i",a.get("local"))==i and a["previous"]==prev
                    and b["start"]==sha(first.rstrip(b"\n"))):
                raise ValueError("chain error")
            prev=sha(second.rstrip(b"\n"))
            if a["request"] not in requests:
                continue
            x=requests[a["request"]]
            if x.uid in matched or (group=="original" and not a["key"].endswith("."+x.uid)):
                raise ValueError("duplicate or inconsistent message")
            if b["result"] is None or b["result"]["model"]!=model:
                raise ValueError("response coverage")
            target=d.read_transfer(x.message)
            if target!=d.c_target(x.meta):
                raise ValueError("target changed")
            matched[x.uid]=dict(profile=f,api=x.name,arm=x.arm,shown=x.meta["shown"],
                      flip=x.meta["flip"],order=x.meta["order"],rate=x.meta["rate"],
                      uid=x.uid,target=target,choice=parse(b["result"]),receipt=i,
                      request=a["request"],terminal=prev)
    if i!=n or len(matched)!=960:
        raise ValueError(("ledger length",f,i,n,len(matched)))
    meta=dict(profile=f,group=group,assigned=n,recovered=len(matched),
              archive=archive,study=info["study"],terminal=prev)
    return [matched[k] for k in sorted(matched)],meta


def main(folder,root):
    items=list(d.transfers())
    with (PRIOR/"coverage.csv").open() as f:
        coverage=[x for x in csv.DictReader(f) if x["group"] in GROUPS]
    if len(coverage)!=15 or len({x["model"] for x in coverage})!=15:
        raise ValueError("unexpected profiles")
    folder.mkdir(exist_ok=True,parents=True)
    index=[]
    for j,row in enumerate(coverage):
        name=row["model"]
        path=folder/(name+".csv")
        receipt=folder/(name+".json")
        if not (receipt.exists() and path.exists()):
            ready(folder,"recover-"+name,6 if j else 0)
            records,meta=retrieve(root,row,items)
            write_csv(path,records)
            meta["choices"]=file_hash(path)
            receipt.write_bytes(encode(meta)+b"\n")
            print(name,len(records),meta["archive"][:12],flush=True)
        item=json.loads(receipt.read_bytes())
        if item["profile"]!=name or item["choices"]!=file_hash(path):
            raise ValueError("recovery checkpoint")
        index.append(item)
    write_csv(folder/"ledgers.csv",index)
    with (PRIOR/"transfer.csv").open() as f:
        prior=list(csv.DictReader(f))
    write_csv(folder/"transfer.csv",prior)
    from .choices import recover
    print("Validated",len(recover(folder)),"profiles",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("followup",type=Path)
    a=parser.parse_args()
    main(a.dest,a.followup)
