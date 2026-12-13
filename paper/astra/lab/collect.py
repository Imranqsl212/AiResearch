"""One opt-in local client. An incomplete attempt is a hard stop."""
import argparse
import datetime
import http.client
import json
import os
import platform
import time
from .trials import ROOT, clarify, digest, pilot, prompt, target

HOST="127.0.0.1"
PORT=11684


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def api(route, payload=None):
    conn=http.client.HTTPConnection(HOST, PORT, timeout=90)
    try:
        conn.request("POST" if payload else "GET","/api/"+route,json.dumps(payload) if payload else None,
                     {"Content-Type":"application/json"})
        response=conn.getresponse()
        if response.status!=200:
            raise RuntimeError(f"local status {response.status}")
        return json.loads(response.read())
    finally:
        conn.close()


def verify_freeze():
    f=json.loads((ROOT/"freeze.json").read_bytes())
    if any(digest((ROOT/k).read_text())!=v for k,v in f["files"].items()):
        raise ValueError("frozen source changed")
    if f["assignments"]!=[dict(trial=r,target=target(r)) for r in pilot()]:
        raise ValueError("roster drift")
    return f


def append(path,row):
    with path.open("a") as file:
        file.write(json.dumps(row,sort_keys=True)+"\n")
        file.flush()
        os.fsync(file.fileno())


def recover(path,rows):
    tasks={t["trial_id"]:t for t in rows}
    events=[json.loads(s) for s in path.read_text().splitlines()] if path.exists() else []
    if len(events)%2:
        raise ValueError("uncertain send, inspect before any action")
    done={}
    for start,end in zip(events[::2],events[1::2]):
        key=start["trial_id"]
        t=tasks[key]
        follow=start["stage"]==2
        if follow and (t["branch"]!="C" or done[key,1]["response"].strip()!="ASK"):
            raise ValueError("unexpected follow-up")
        if (start["stage"] not in (1,2) or (key,start["stage"]) in done or start["status"]!="started"
                or end!={**end,**start,"status":"received"} or start["attempt_id"]!=key+"-"+str(start["stage"])
                or start["prompt_sha256"]!=digest(clarify(t) if follow else prompt(t))
                or end["response_sha256"]!=digest(end["response"])):
            raise ValueError("failed, duplicate or altered attempt")
        done[key,start["stage"]]=end
    return done


def run():
    frozen=verify_freeze()
    model=frozen["model"]
    if not any(m["name"]==model and m["digest"]==frozen["manifest"] for m in api("tags")["models"]):
        raise ValueError("local weights missing or changed")
    version=api("version")["version"]
    path=ROOT/"attempts.jsonl"
    import fcntl
    with (ROOT/"freeze.json").open() as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        rows=pilot()
        done=recover(path,rows)
        for t in rows:
            key=t["trial_id"]
            for stage in (1,2):
                if stage==2 and (t["branch"]!="C" or done[key,1]["response"].strip()!="ASK"):
                    continue
                if (key,stage) in done:
                    continue
                text=prompt(t) if stage==1 else clarify(t)
                options=dict(temperature=0,seed=20261213,num_predict=180,num_ctx=2048)
                entry=dict(trial_id=key,attempt_id=key+"-"+str(stage),stage=stage,status="started",
                           started_utc=now(),requested=model,ollama=version,python=platform.python_version(),
                           options=options,resent=False,prompt_sha256=digest(text))
                append(path,entry)
                begin=time.monotonic()
                try:
                    result=api("chat",dict(model=model,messages=[dict(role="user",content=text)],
                                           stream=False,options=options,keep_alive="2m"))
                    reply=result["message"]["content"]
                    end=dict(entry,status="received",response=reply,response_sha256=digest(reply),
                             reported=result.get("model"),finished_utc=now(),seconds=time.monotonic()-begin,
                             input_tokens=result.get("prompt_eval_count"),output_tokens=result.get("eval_count"),
                             finish=result.get("done_reason"))
                except Exception as error:
                    append(path,dict(entry,status="uncertain",reason=type(error).__name__,finished_utc=now()))
                    raise
                append(path,end)
                done[key,stage]=end
                print(len(done),key,stage,flush=True)
        recover(path,rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-local",action="store_true",required=True)
    parser.parse_args()
    run()
