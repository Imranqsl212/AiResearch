"""Verify the deterministic commit sample in EXTRA.md, without touching source facts."""
import argparse
from pathlib import Path
import json
import time
from . import acquire, choices, select_projects as sp
from .maccontrol import utc


def selected(folder,out):
    roster=sp.load_roster(folder/"roster.csv")
    ok={r["repo"] for r in choices.rows(out/"inventory.csv") if r["status"]=="ok"}
    eligible={r["repo"] for r in choices.rows(out/"A_projects.csv")
              if r["split"]=="payload" and r["eligible"]=="True"}
    profiles=[]
    for frame in "RET":
        frame_rows=sorted([r for r in roster if r["frame"]==frame and r["repo"] in ok],
                          key=lambda r:r["tie_sha256"])
        all2=[r["repo"] for r in frame_rows[:2]]
        a2=[r["repo"] for r in frame_rows if r["repo"] in eligible][:2]
        for r in frame_rows:
            name=r["repo"]
            if name in all2 or name in a2:
                profiles.append((r,int(name in all2),int(name in a2)))
    return profiles


def check(folder,out,work,plan_only=False):
    work.mkdir(parents=True,exist_ok=True)
    rows=[]
    last_end=0
    for r,any_project,primary in selected(folder,out):
        rid=r["repo_id"]
        record=acquire.read_record(folder/"facts"/(rid+".json.gz"))
        previous=work/(rid+".json")
        if previous.exists():
            result=json.loads(previous.read_bytes())
            if (result["commit"]!=record["commit"] or result["expected"]!=record["facts_sha256"]
                    or result["repo"]!=r["repo"]):
                raise ValueError("different audit inputs")
        elif plan_only:
            result=dict(frame=r["frame"],repo=r["repo"],repo_id=rid,any_project=any_project,
                  eligible=primary,commit=record["commit"],finished="",status="not_attempted",
                  expected=record["facts_sha256"],actual="",identical="",attempts=0)
        else:
            replay=acquire.scan(work,r,record["commit"],wait=max(0,last_end+6-time.monotonic()))
            last_end=time.monotonic()
            result=dict(frame=r["frame"],repo=r["repo"],repo_id=rid,any_project=any_project,
                  eligible=primary,commit=record["commit"],finished=utc(),status=replay["status"],
                  expected=record["facts_sha256"],actual=replay.get("facts_sha256",""),
                  identical=int(replay.get("facts")==record["facts"]),attempts=len(replay["attempts"]))
            acquire.atomic(previous,json.dumps(result,indent=2).encode()+b"\n")
            print(rid,result["status"],result["identical"],flush=True)
        rows.append(result)
    if not rows:
        raise ValueError("no replayable snapshots")
    if plan_only:
        sp.write_csv(out/"audit_targets.csv",rows)
        print("Targets for optional re-download",len(rows),"no network requests")
        return
    sp.write_csv(out/"audit_commits.csv",rows)
    print("Replay results",sum(r["identical"] for r in rows),"of",len(rows))
    if any(not r["identical"] and r["status"]=="ok" for r in rows):
        raise ValueError("successful retrieval with different facts")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("scratch",type=Path)
    p.add_argument("--plan-only",action="store_true",help="list selected projects without fetching")
    a=p.parse_args()
    check(a.folder,a.out,a.scratch,a.plan_only)
