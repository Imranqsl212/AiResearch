"""Reconstruct Linux model calls and verify transport, pairing, preflights and order."""
from collections import defaultdict
from datetime import datetime
import json
from pathlib import Path
from statistics import median

from .. import design as D
from ..guard import check
from ..ledger import read_lines, valid_sha
from ..transport import encode, file_hash, payload, sha
from .pack import roster

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent/"records/kaggle"
ENGINE = "0b0650a962dda61ec0598141ea11e3b688d225e926c9c00bc2c299d0ed34c4f8"
MANIFEST = "1ddadf3fb7dfdad15ccd39e3ec8122641ed6d87863c75ee1e4b9506138406f4e"


def read(path):
    obj = json.loads(path.read_bytes())
    check(encode(obj)+b"\n"==path.read_bytes(),"noncanonical JSON "+path.name)
    return obj


def date(s):
    dt = datetime.fromisoformat(s)
    check(dt.utcoffset().total_seconds()==0,"timestamp without UTC offset")
    return dt


def request_hash(name,msg,labels,settings):
    req = payload(name,msg,labels,*settings)
    req["options"]["num_gpu"]=99
    return sha(encode(req))


def check_result(raw,profile,budget):
    check(set(raw)=={"model","reply","finish","prompt_n","generated_n","prompt_ns","total_ns","ms","vram_mib"},
          "response fields")
    check(raw["model"]==profile["reported"] and isinstance(raw["reply"],str) and
          isinstance(raw["finish"],str),"response or identity")
    check(0<raw["prompt_n"]<2048-budget and 0<=raw["generated_n"]<=budget and raw["ms"]>=0
          and raw["total_ns"]>0 and raw["prompt_ns"]>=0 and raw["vram_mib"]>0,"context or GPU")


def check_profile(entry,p):
    check(set(p)=={"model","manifest","layers","reported","tokenizer","template",
                   "engine","version","quant","device"},"profile fields")
    check(p["model"]==entry["tag"] and p["reported"].lower()==p["model"].lower()
          and p["manifest"]==entry["manifest"] and p["version"]=="0.35.0" and p["engine"]==ENGINE
          and p["layers"]=={k:v["digest"][7:] for k,v in entry["layers"].items()}
          and valid_sha(p["tokenizer"]) and valid_sha(p["template"])
          and p["quant"],"runtime drift")


def lane(root,f,spec,device,first,last):
    data = read(root/(f+".json"))
    check(set(data)=={"study","profile","preflight"} and data["study"]==MANIFEST,"lane metadata")
    profile = data["profile"]
    artifact, = [x for x in spec["assets"] if x["family"]==f]
    check_profile(artifact,profile)
    check(profile["device"]==device,"device mapping")
    for i,(msg,r) in enumerate(zip(spec["preflight"],data["preflight"],strict=True)):
        options = (1043+i,0 if i%2==0 else .6,16)
        check(r["request"]==request_hash(profile["reported"],msg,"AB",options),"equipment job")
        check_result(r["result"],profile,16)
        check(r["result"]["finish"]=="stop" and json.loads(r["result"]["reply"]) in ("A","B"),
              "equipment check")
    prev = sha(encode(data))
    seq = ((i,s,part,uid) for i,(s,part,g,uid) in enumerate(spec["jobs"],1) if g==f)
    stream = iter(read_lines(root/(f+".jsonl.gz")))
    t = first
    for number,a in enumerate(stream,1):
        job = next(seq,None)
        check(job is not None,"too many assignments")
        i,s,part,uid = job
        msg,labels = spec["messages"][uid]
        key = ".".join([s,f,uid])
        options = spec["settings"][s]
        check(a==dict(event="start",key=key,sequence=i,local=number,part=part,
                      utc=a["utc"],previous=prev,request=request_hash(profile["reported"],msg,labels,options)),
              "job index or checksum")
        b = next(stream,None)
        check(b and b==dict(event="end",utc=b["utc"],start=sha(encode(a)),
                        result=b["result"],reason=b["reason"]),"interrupted receipt")
        check(t<=date(a["utc"])<=date(b["utc"])<=last,"out-of-order receipt")
        t = date(b["utc"])
        if b["result"] is None:
            check(b["reason"]=="transport","failure code")
        else:
            check(b["reason"] is None,"conflicting outcomes")
            check_result(b["result"],profile,options[2])
        prev = sha(encode(b))
        yield a,b


def receipts(root=ARCHIVE):
    spec = roster()
    check(sha(encode(spec))==MANIFEST,"uncertified design")
    machine,status = read(root/"machine.json"),read(root/"outcome.json")
    check(machine["study"]==status["study"]==MANIFEST and machine["system"]=="Linux" and
          machine["architecture"]=="x86_64","unexpected deployment")
    first,last = date(machine["started"]),date(status["finished"])
    check(first<=last,"execution clock")
    outcomes,failed,clocks,profiles = {},{},{},{}
    device = machine["devices"]
    check(len(device) in (1,2) and all(k in device for k in map(str,range(len(device)))),"GPU count")
    spans = {}
    seen = set()
    for f in D.ABC:
        details = status["lanes"][f]
        check(details["digest"]==file_hash(root/(f+".jsonl.gz")),"changed compressed ledger")
        timing = defaultdict(list)
        count = valid = 0
        begin = end = None
        for a,b in lane(root,f,spec,int(len(device)==2 and f!="q"),first,last):
            key = a["key"]
            check(key not in seen,"duplicate ID")
            seen.add(key)
            count+=1
            begin = begin or a["utc"]
            end = b["utc"]
            if b["result"] is None:
                failed[key] = b["reason"]
            else:
                valid+=1
                outcomes[key] = b["result"]
                for metric in ("ms","prompt_n","generated_n","vram_mib"):
                    timing[metric].append(b["result"][metric])
        check(details["starts"]==details["ends"]==count and details["replies"]==valid,"coverage")
        spans[f] = dict(first=begin,last=end)
        profiles[f] = read(root/(f+".json"))["profile"]
        clocks[f] = {k:dict(n=len(v),min=min(v),median=median(v),max=max(v),total=sum(v))
                     for k,v in timing.items()}
    check(status["complete"]==(len(outcomes)==15384),"run classification")
    check(spans["s"]["last"]<=spans["g"]["first"],"overlap on a single worker")
    meta = dict(first=min(s["first"] for s in spans.values()),last=max(s["last"] for s in spans.values()),
                launched=len(seen),received=len(outcomes),profiles=profiles,errors=failed,statistics=clocks,
                machine=machine,intervals=spans,sha256=file_hash(root/"outcome.json"),status=status)
    return outcomes,failed,meta


def release_events(root=ARCHIVE):
    """Recover the task/readout pairs needed by the inspector and independent packet."""
    outcomes,failed,_ = receipts(root)
    for job in D.schedule():
        if job.stage=="release" and (job.key in outcomes or job.key in failed):
            yield job,dict(result=outcomes.get(job.key),reason=failed.get(job.key))


if __name__=="__main__":
    import sys
    result = receipts(Path(sys.argv[1]) if len(sys.argv)>1 else ARCHIVE)[2]
    print(result["launched"],"attempted",result["received"],"replies",result["sha256"])
