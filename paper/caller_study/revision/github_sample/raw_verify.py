"""Optional, local verification of extracted choices inside the earlier S1 and S2 ZIPs.

Reconstruct all 960 transfer messages independently of the original scheduler.
Read compressed ledgers without extracting the archives or running any model.
"""
import argparse
from collections import Counter
from pathlib import Path
from itertools import product
import gzip
import hashlib
import json
from zipfile import ZipFile

from ...operations import OPS
from .choices import rows
from .maccontrol import ready


def digest(x):
    if not isinstance(x,bytes):
        x=json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
    return hashlib.sha256(x).hexdigest()


def messages():
    for op in OPS:
        for shown,flip,first in product((0,1),repeat=3):
            for arm,rate in (("order",0),("raw",1),("raw",9),("provided",1),("provided",9)):
                codes="BA" if flip else "AB"
                label=codes[shown if rate!=1 else 1-shown]
                out=op.result(op.sample,shown)
                lines=[f"Choose a Python setting for {op.api}.",f"Calibration input: {op.sample!r}."]
                for option in ("BA" if first else "AB"):
                    index=codes.index(option)
                    result=op.result(op.sample,index)
                    lines.append(f"Mode {option} uses {op.option}={op.values[index]!r}. Output: {result}")
                if arm=="order":
                    lines.append("Use the mode producing this exact output: "+out)
                else:
                    lines.extend(["A client requests one mode, with equal prior chances.",
                         f"An example runs the requested mode {rate} times in 10 and the other {10-rate} times in 10.",
                         "Observed output: "+out])
                    if arm=="raw":
                        lines.append("Request probabilities before observation: A 50%, B 50%.")
                    else:
                        probs="A 90%, B 10%." if label=="A" else "A 10%, B 90%."
                        lines.append("Request probabilities after observation: "+probs)
                    lines.append("Choose the more likely requested mode given the observation.")
                lines.append('Reply with one JSON string, "A" or "B".')
                text="\n".join(lines)
                yield text,dict(uid="C-"+digest(text.encode())[:24],api=op.api,arm=arm,
                        shown=str(shown),flip=str(flip),order=str(first),rate=str(rate),target=label)


def request(model,text):
    return digest(dict(model=model,stream=False,keep_alive="8s",messages=[dict(role="user",content=text)],
                       format=dict(type="string",enum=["A","B"]),
                       options=dict(seed=20261220,temperature=0,num_ctx=2048,num_predict=16,
                                    num_gpu=99,num_thread=1,num_batch=128)))


def check_lane(archive,folder,metadata,texts):
    name,group=metadata["profile"],metadata["group"]
    data="paper/caller_study/records/kaggle" if group=="original" else "followup-data/"+group
    path=data+"/"+name
    outcome=json.loads(archive.read(data+"/outcome.json"))
    profile=json.loads(archive.read(path+".json"))
    model=profile["profile"]["reported"]
    expected={request(model,text):fields for text,fields in texts}
    choices={r["request"]:r for r in rows(folder/(name+".csv"))}
    if (len(expected)!=960 or set(choices)!=set(expected) or
        outcome["study"]!=metadata["study"] or profile["study"]!=metadata["study"]):
        raise ValueError("assignment list or study")
    with archive.open(path+".jsonl.gz") as stream:
        checksum=hashlib.file_digest(stream,"sha256").hexdigest()
    if checksum!=metadata["archive"] or checksum!=outcome["lanes"][name]["digest"]:
        raise ValueError("wrong archive")
    previous=digest(profile)
    i=0
    with archive.open(path+".jsonl.gz") as packed,gzip.open(packed,"rb") as raw:
        pairs=iter(raw)
        for i,(launch,terminal) in enumerate(zip(pairs,pairs,strict=True),1):
            start,end=json.loads(launch),json.loads(terminal)
            if (start["previous"]!=previous or end["start"]!=digest(start)
                    or start.get("i",start.get("local"))!=i):
                raise ValueError("launch chain")
            previous=digest(end)
            key=start["request"]
            if key not in expected:
                continue
            actual=choices.pop(key)
            result=end["result"]
            if result["model"]!=model:
                raise ValueError("model mismatch")
            value="unusable"
            if result["finish"]=="stop":
                try:
                    decoded=json.loads(result["reply"])
                    if decoded in ("A","B"):
                        value=decoded
                except (ValueError,RecursionError):
                    pass
            target=dict(expected[key],profile=name,request=key,choice=value,receipt=str(i),terminal=previous)
            if target!=actual:
                raise ValueError("choice or prompt mismatch "+name+" "+str(i))
    if i!=int(metadata["assigned"]) or previous!=metadata["terminal"] or choices:
        raise ValueError("incomplete ledger")


def verify(folder,initial,extended,live=None):
    if live:
        live.mkdir(exist_ok=True,parents=True)
        ready(live,"zip-messages")
    messages_list=list(messages())
    n=0
    with ZipFile(initial) as s1,ZipFile(extended) as s2:
        for record in rows(folder/"ledgers.csv"):
            if live:
                ready(live,"zip-"+record["profile"],6 if n else 0)
            check_lane(s1 if record["group"]=="original" else s2,folder,record,messages_list)
            n+=1
            print(record["profile"],"verified 960 messages and responses",flush=True)
    if n!=15:
        raise ValueError("expected fifteen profiles")
    print("Verified",n*960,"transfer responses from S1 and S2",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("choices",type=Path)
    p.add_argument("S1",type=Path)
    p.add_argument("S2",type=Path)
    p.add_argument("--live",type=Path,help="use macOS safety checks with this new working directory")
    a=p.parse_args()
    verify(a.choices,a.S1,a.S2,a.live)
