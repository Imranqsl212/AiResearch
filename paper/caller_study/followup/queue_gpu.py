"""One bounded batch of private GPU notebooks using the official Kaggle client.

The launch ledger is written before each push. An ambiguous write cannot
silently cause a duplicate attempt. This is a foreground client, not a service.
It uses no persistent scheduler, upload of keys or inference on the host.
"""
import argparse
from datetime import datetime,timezone
from pathlib import Path
import fcntl
import json
import os
import re
import shutil
import time

from . import batches, pack
from ..transport import encode,file_hash,sha
from ..guard import check

RESERVE=3600
SLOP=100
MINIMUM=850
POLL=180
ACTIVE={"RUNNING","QUEUED","NEW","PENDING"}
INITIAL={"small":(15600,16800,"b8ea8ae097d179fa8e8b437f65345b97ffcbfdd78942b6e2b23f8c3b50ba975c"),
         "repeat":(15600,16800,"965532ea073b63982175f4ef82aabefc5c1cdd6397c21b81c672391efd92ca6e")}


def now():
    return datetime.now(timezone.utc)


def report(*args):
    print(now().isoformat(timespec="seconds"),*args,flush=True)


def store(path,state):
    part=path.with_suffix(".tmp")
    with part.open("wb") as f:
        f.write(encode(state)+b"\n")
        f.flush()
        os.fsync(f.fileno())
    part.replace(path)


def limits(balance,reservations,maximum):
    """Subtract unbilled time at its full cap, including queued sessions."""
    if len(reservations)>=2:
        return None
    check(all(0<x<=31500 for x in reservations) and 0<maximum<=31500,"cap")
    room=int(balance)-RESERVE-SLOP-sum(x+SLOP for x in reservations)
    # Never truncate a cohort just because a second session has a large reservation.
    if room<MINIMUM or (reservations and room<maximum):
        return None
    cap=min(maximum,room)
    return cap-(300 if cap>=3600 else 160),cap


def label(user,key):
    return user+"/python-choices-"+key+"-b31d"


def quota(api,reset):
    r=api.quota_view()
    stamp=r.quota_refresh_time
    if stamp.tzinfo is None:
        stamp=stamp.replace(tzinfo=timezone.utc)
    check(stamp==reset and now()<stamp,"different quota week")
    q=r.gpu_quota
    check(q is not None and q.total_time_allowed.total_seconds()==30*3600,"GPU allocation changed")
    return int((q.total_time_allowed-q.time_used).total_seconds())


def status(api,ref):
    return str(api.kernels_status(ref).status).split(".")[-1].upper()


def retrieve(api,folder,key,job):
    out=folder/"outputs"/key
    api.kernels_output(job["ref"],str(out),file_pattern=r"^(?:choice/)?[a-z0-9]+\.json(?:l\.gz)?$",
                       force=False,quiet=True)
    data=out/"choice" if (out/"choice").is_dir() else out
    if not (data/"outcome.json").is_file():
        return "NO_OUTCOME",0,0
    x=json.loads((data/"outcome.json").read_text())
    check(x["study"]==job["digest"],"unexpected output")
    n=0
    for family,info in x["lanes"].items():
        check(re.fullmatch("[a-z0-9]+",family) and
              file_hash(data/(family+".jsonl.gz"))==info["digest"],"archive check")
        check(info["responses"]<=info["ends"]<=info["starts"],"invalid count")
        n+=info["responses"]
    elapsed=0
    if (data/"machine.json").is_file():
        m=json.loads((data/"machine.json").read_text())
        check(m["study"]==job["digest"],"machine")
        elapsed=(datetime.fromisoformat(x["finished"])-datetime.fromisoformat(m["started"])).total_seconds()
        check(elapsed>=0,"elapsed")
    return ("SAVED" if x["complete"] else "PARTIAL"),n,int(elapsed)


def initial(user,reset):
    check(re.fullmatch("[a-z0-9_-]{2,48}",user),"owner")
    return dict(user=user,reset=reset.isoformat(),initial_balance=88560,jobs={
        key:dict(ref=label(user,key),seconds=seconds,limit=limit,digest=h,status="QUEUED")
        for key,(seconds,limit,h) in INITIAL.items()})


def process(api,folder,user,reset):
    path=folder/"queue.json"
    if not path.exists():
        store(path,initial(user,reset))
    state=json.loads(path.read_text())
    check(state["user"]==user and state["reset"]==reset.isoformat(),"existing queue")
    jobs=state["jobs"]
    check(all(k in INITIAL or k in batches.JOBS for k in jobs),"unexpected jobs")
    failures=0
    previous=None
    while now()<reset and not (folder/"STOP").exists():
        check(shutil.disk_usage(folder).free>7*2**30,"low disk")
        try:
            for key,job in jobs.items():
                check(job["ref"]==label(user,key),"changed owner")
                if job["status"] not in ACTIVE|{"SUBMITTING"}:
                    continue
                s=status(api,job["ref"])
                if s=="COMPLETE":
                    s,job["received"],job["elapsed"]=retrieve(api,folder,key,job)
                    report(key,s,job["received"],"replies",job["elapsed"],"seconds")
                check(s in ACTIVE|{"SAVED","PARTIAL","ERROR","CANCELLED","NO_OUTCOME","FAILED"},"unknown status")
                if job["status"]!=s:
                    report(key,s)
                    job["status"]=s
                    store(path,state)
            active=[j["limit"] for j in jobs.values() if j["status"] in ACTIVE]
            if len(active)>=2:
                failures=0
                time.sleep(POLL)
                continue
            balance=quota(api,reset)
            failures=0
        except (ValueError,AssertionError,KeyError) as exc:
            report("Check required",type(exc).__name__,str(exc)[:100])
            raise
        except Exception as exc:
            failures+=1
            report("Read error",type(exc).__name__,failures)
            if failures>=20:
                raise
            time.sleep(POLL)
            continue
        key=next((key for key in batches.JOBS if key not in jobs),None)
        values=(tuple(active),key)
        if previous!=values:
            report("GPU balance",balance,"s, active reservations",active,"next",key)
            previous=values
        if key is None and not active:
            break
        # Wait for delayed metering if observed billable executions exceed the meter.
        billed_min=sum(j.get("elapsed",0) for j in jobs.values())
        if balance>state["initial_balance"]-billed_min+30:
            report("Waiting for usage meter")
            time.sleep(POLL)
            continue
        plan=limits(balance,active,batches.JOBS[key][-1]) if key else None
        if not plan:
            if active:
                time.sleep(POLL)
                continue
            report("Reached one-hour reserve including time to provision and save")
            break
        internal,cap=plan
        if (reset-now()).total_seconds()<=cap+1800:
            report("Near the end of this quota period")
            break
        # A run directory is single-use. An existing directory requires reconciliation.
        root=folder/"submissions"/key
        token=batches.prepare(key,internal,user,root)
        meta=json.loads((root/"kernel-metadata.json").read_text())
        check(meta["id"]==label(user,key) and meta["is_private"] is True and
              meta["machine_shape"]=="NvidiaTeslaT4" and meta["enable_gpu"] and
              not meta["enable_tpu"] and not any(meta[x+"_sources"] for x in
              ("dataset","competition","model","kernel")),"authorization boundary")
        if (folder/"STOP").exists():
            return
        jobs[key]=dict(ref=meta["id"],limit=cap,seconds=internal,digest=token,status="SUBMITTING",
                       notebook=file_hash(root/"run.ipynb"),requested=now().isoformat())
        store(path,state)
        # Never retry an ambiguous network write or overwrite a job.
        response=api.kernels_push(str(root),timeout=str(cap),acc="NvidiaTeslaT4")
        check(response is not None and not response.error,"submission rejected")
        jobs[key]["status"]="QUEUED"
        store(path,state)
        report(key,"submitted",cap,"s external limit, study",token)
        time.sleep(25)
    report("Finished queue")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--folder",required=True,type=Path)
    parser.add_argument("--user",required=True)
    parser.add_argument("--reset",required=True,type=datetime.fromisoformat)
    a=parser.parse_args()
    a.folder.mkdir(exist_ok=True,parents=True)
    with (a.folder/"queue.lock").open("a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        from kaggle import api
        os.umask(0o077)
        report("GPU queue, PID",os.getpid(),"reserve",RESERVE,"s, quota week ends",a.reset)
        process(api,a.folder,a.user,a.reset)


if __name__=="__main__":
    main()
