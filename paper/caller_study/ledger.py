"""Append-only (launch, terminal event) records verified against a fixed job prefix."""
from __future__ import annotations
from datetime import datetime
import gzip
import json
from .design import ABC, CUTOFF, HERE, schedule, settings
from .guard import check
from .lock import verify
from .transport import (FAMILIES, ENGINE_SHA, WEIGHTS, MANIFESTS, PRIVATE, encode, payload, sha)

LIVE = PRIVATE/"responses.jsonl"
ARCHIVE = HERE/"records/responses.jsonl.gz"
ORIGIN = "4879a38307a3e468b687d77c5a6a9fc992960298"
DEADLINE = datetime.fromisoformat(CUTOFF).timestamp()


def digest(obj):
    return sha(encode(obj))


def initial():
    return digest(dict(freeze=ORIGIN,lock=verify()))


def body(job,profile):
    return payload(profile["reported"],job.item.message,job.item.labels,*settings(job.stage))


def valid_sha(hexstring):
    return type(hexstring) is str and len(hexstring)==64 and all(c in "0123456789abcdef" for c in hexstring)


def check_profile(f,profile):
    check(set(profile)=={"model","manifest","layers","reported","tokenizer","template",
                         "engine","version","quant"},"profile fields")
    check(f in ABC and profile["model"]==FAMILIES[f] and profile["manifest"]==MANIFESTS[f]
          and profile["layers"]["model"]==WEIGHTS[f] and profile["engine"]==ENGINE_SHA
          and profile["version"]=="0.35.0" and profile["reported"].lower()==FAMILIES[f].lower(),"identity")
    check(all(valid_sha(d) for d in (*profile["layers"].values(),profile["tokenizer"],profile["template"])),
          "profile fingerprints")


def validate_outcome(job,profile,res):
    check(set(res)=={"model","reply","finish","prompt_n","generated_n","prompt_ns","total_ns","ms","vram_mib"},
          "result fields")
    budget = settings(job.stage)[2]
    check(res["model"]==profile["reported"] and res["vram_mib"]==0,"unexpected engine placement")
    check(isinstance(res["reply"],str) and isinstance(res["finish"],str),"raw reply")
    check(0<res["prompt_n"]<2048-budget and 0<=res["generated_n"]<=budget and res["ms"]>=0
          and res["total_ns"]>0 and res["prompt_ns"]>=0,"generation budget")


def start_event(previous,job,profile,utc,sequence):
    return dict(event="start",sequence=sequence,utc=utc,key=job.key,previous=previous,
                profile=profile,request=digest(body(job,profile)))


def terminal(start,utc,result=None,reason=None):
    check((result is None)!=(reason is None),"expected a result or a reason")
    return dict(event="end",utc=utc,start=digest(start),result=result,reason=reason)


def read_lines(source):
    op = gzip.open if source.suffix==".gz" else open
    with op(source,"rb") as handle:
        for raw in handle:
            event = json.loads(raw)
            check(encode(event)+b"\n"==raw,"noncanonical or truncated ledger")
            yield event


def audit(source, jobs=None, allow_dangling=False):
    """Stream in lockstep with the input roster, retaining only one receipt at a time."""
    stream = iter(read_lines(source))
    jobs = iter(schedule() if jobs is None else jobs)
    prev = initial()
    last = None
    profiles = {}
    i = 0
    for a in stream:
        job = next(jobs,None)
        i+=1
        check(job is not None and a.get("key")==job.key,"assignment prefix")
        begin = datetime.fromisoformat(a["utc"])
        check(begin.utcoffset().total_seconds()==0 and begin.timestamp()<DEADLINE and
              (last is None or last<=begin),"dispatch clock")
        p = a["profile"]
        check_profile(job.family,p)
        check(profiles.setdefault(job.family,p)==p,"profile drift")
        check(a==start_event(prev,job,p,a["utc"],i),"start record")
        b = next(stream,None)
        if b is None:
            check(allow_dangling,"unresolved launch")
            yield job,a,None
            return
        last = datetime.fromisoformat(b["utc"])
        check(last.utcoffset().total_seconds()==0 and last>=begin,"receipt clock")
        check(b==terminal(a,b["utc"],b["result"],b["reason"]),"end record")
        if b["result"] is not None:
            validate_outcome(job,p,b["result"])
        else:
            check(b["reason"] in ("interrupted","transport","resource"),"failure reason")
        prev = digest(b)
        yield job,a,b


def prefix(source):
    i,prev = 0,initial()
    profiles = {}
    if source.exists():
        for job,a,b in audit(source):
            i,prev = a["sequence"],digest(b)
            profiles[job.family] = a["profile"]
    return i,prev,profiles
