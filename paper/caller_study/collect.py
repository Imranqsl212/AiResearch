"""Explicitly opt in to a bounded, local, low-duty-cycle measurement prefix on this Mac."""
from __future__ import annotations

import argparse
from collections import defaultdict
import gzip
from itertools import groupby,islice
import json
import time

from .design import PER_PROFILE, ABC, schedule
from .execute import exclusive, write_new
from .guard import check, stamp
from .ledger import (ARCHIVE, LIVE, DEADLINE, audit, body, check_profile, digest, prefix,
                     read_lines, start_event, terminal, validate_outcome)
from .lock import verify
from .preflight import texts
from .transport import Guarded, Local, PRIVATE, append, payload

TOTAL = sum(PER_PROFILE)*len(ABC)


def benches():
    """Require an earlier, complete, unrelated four-request preflight per used family."""
    profiles = {}
    for source in sorted((PRIVATE/"preflight").glob("*.jsonl")):
        if source.name.endswith("-health.jsonl"):
            continue
        samples = defaultdict(list)
        for row in read_lines(source):
            samples[row["profile"]["model"]].append(row)
        for rows in samples.values():
            if len(rows)!=4:
                continue
            from .transport import FAMILIES
            p = rows[0]["profile"]
            family, = (f for f,name in FAMILIES.items() if name==p["model"])
            check_profile(family,p)
            for i,(row,msg) in enumerate(zip(rows,texts(),strict=True)):
                check(row["profile"]==p and row["body"]==payload(p["reported"],msg,"AB",
                      1043+i,0 if i%2==0 else 0.6,16),"preflight drift")
                res = row["result"]
                check(res["finish"]=="stop" and res["model"]==p["reported"] and
                      res["vram_mib"]==0 and 0<res["prompt_n"]<2032 and
                      json.loads(res["reply"]) in ("A","B"),"preflight failure")
            check(profiles.setdefault(family,p)==p,"different preflight profiles")
    return profiles


def dispatch(runtime,guard,jobs,profile,count,link):
    batch_start = time.monotonic()
    series = 0
    for job in jobs:
        if series>=12 or time.monotonic()-batch_start>=60:
            guard.series_break()
            series = 0
            batch_start = time.monotonic()
        guard.wait_green()
        runtime.ready(profile)
        check(time.time()<DEADLINE,"deadline")
        request = body(job,profile)
        a = start_event(link,job,profile,stamp(),count+1)
        append(LIVE,a,True)
        try:
            result = runtime.observe(request,profile)
        except BaseException:
            reason = "resource" if guard.halt.is_set() else "transport"
            append(LIVE,terminal(a,stamp(),reason=reason),True)
            raise
        end = terminal(a,stamp(),result=result)
        append(LIVE,end,True)
        validate_outcome(job,profile,result)
        link = digest(end)
        count+=1
        series+=1
        if count%60==0 or count==1:
            print(stamp(),"receipt",count,job.stage,job.family,link[:12],flush=True)
        guard.rest(max(3,result["ms"]*.0015))
    return count,link


def measure(limit):
    check(1<=limit<=TOTAL and not ARCHIVE.exists(),"size or sealed record")
    with exclusive():
        count,link,previous = prefix(LIVE)
        check(count<TOTAL,"already complete")
        verify(complete=True)
        prepared = benches()
        plan = islice(schedule(),count,min(TOTAL,count+limit))
        label = "response-"+stamp().replace(":","-")
        print("Completed prefix",count,"remaining requested",min(limit,TOTAL-count),flush=True)
        with Guarded(PRIVATE/"checks",label,DEADLINE) as guard, Local(guard) as runtime:
            for (stage,part,f),jobs in groupby(plan,key=lambda j:(j.stage,j.part,j.family)):
                check(f in prepared,"missing preflight")
                guard.wait_green()
                p = runtime.fingerprint(f)
                check(p==prepared[f] and previous.setdefault(f,p)==p,"profile changed")
                guard.rest(3)
                print(stamp(),stage,part,f,"start",count+1,flush=True)
                count,link = dispatch(runtime,guard,jobs,p,count,link)
                runtime.evict(p)
                guard.rest(5)
        print("Recorded prefix",count,link,flush=True)


def mark_incomplete():
    """After a verified process exit, retain a dangling launch as a failed attempt."""
    with exclusive():
        check(not ARCHIVE.exists() and LIVE.exists(),"no active ledger")
        last = None
        for _,a,b in audit(LIVE,allow_dangling=True):
            last = (a,b)
        check(last and last[1] is None,"no dangling start")
        append(LIVE,terminal(last[0],stamp(),reason="interrupted"),True)
        print("Retained lost attempt",last[0]["sequence"])


def seal():
    with exclusive():
        count,link,profiles = prefix(LIVE)
        check(count==TOTAL or time.time()>=DEADLINE,"premature sealing")
        check(count>0,"no launches")
        write_new(ARCHIVE,gzip.compress(LIVE.read_bytes(),compresslevel=6,mtime=0))
        check(prefix(ARCHIVE)==(count,link,profiles),"compressed ledger mismatch")
        print("Sealed",count,link)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("run","seal","interrupted","check","preflight"))
    cli.add_argument("--limit",type=int,default=TOTAL,help="maximum new dispatches")
    args = cli.parse_args()
    if args.action=="run":
        measure(args.limit)
    elif args.action=="interrupted":
        mark_incomplete()
    elif args.action=="seal":
        seal()
    elif args.action=="preflight":
        print("verified families",sorted(benches()))
    else:
        print("verified prefix",prefix(ARCHIVE if ARCHIVE.exists() else LIVE)[:2])
