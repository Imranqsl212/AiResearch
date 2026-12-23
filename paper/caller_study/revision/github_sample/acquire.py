"""Acquire public snapshots one at a time, or replay a frozen snapshot by commit.

No extraction to disk, subprocess execution of source, token forwarding or checkout.
The only network action in this module is a bounded unauthenticated codeload GET.
"""
from __future__ import annotations
import argparse
import gc
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tarfile
import tempfile
import time
import zlib

from . import extract as ex, compatible as sp
from .maccontrol import utc, ready, snapshot, check_space

LIMIT=32*ex.MIB
HERE=Path(__file__).resolve().parent
LOCKED=("PROTOCOL.md","select_projects.py","discover.py","literal_calls.py","extract.py",
        "acquire.py","maccontrol.py","../extension/external.py","../extension/crosscheck.py",
        "../../operations.py","EXTRA.md","links.py","compatible.py")
RETRY_HTTP=(408,425,429,500,502,503,504)
RETRY_CURL=(5,6,7,16,18,28,35,52,55,56,92,95)


def atomic(path, raw):
    temp=path.with_name(path.name+".tmp")
    temp.write_bytes(raw)
    os.replace(temp,path)


def lock(folder):
    roster=folder/"roster.csv"
    actual=sp.load_roster(roster)
    rows,_=sp.roster(folder/"pages")
    if actual!=[{k:str(v) for k,v in row.items()} for row in rows]:
        raise ValueError("Roster does not reproduce from saved search metadata")
    signature={p:ex.file_hash(HERE/p) for p in LOCKED}
    signature["roster.csv"]=ex.file_hash(roster)
    if json.loads((folder/"screen.json").read_bytes())["sha256"]!={k:signature[k]
            for k in ("PROTOCOL.md","select_projects.py","discover.py")}:
        raise ValueError("Screening lock differs")
    ledger=folder/"extraction.json"
    if not ledger.exists():
        atomic(ledger,ex.serialize(dict(utc=utc(),sha256=signature,
                     python=platform.python_version(),projects=len(actual)))+b"\n")
    elif json.loads(ledger.read_bytes())["sha256"]!=signature:
        raise ValueError("Frozen inputs changed")
    return actual


def get(repo, ref, path):
    if not sp.NAME.fullmatch(repo) or repo.split("/")[1] in (".","..") or not (
            ref=="HEAD" or sp.SHA.fullmatch(ref)):
        raise ValueError("invalid public source")
    url=f"https://codeload.github.com/{repo}/tar.gz/{ref}"
    params=["curl","-q","--fail","--silent","--show-error","--proto","=https",
            "--connect-timeout","15","--max-time","100","--max-filesize",str(LIMIT),
            "--write-out","%{http_code}","--output",str(path),url]
    start=utc()
    run=subprocess.run(params,capture_output=True,timeout=110)
    status=int(run.stdout) if run.stdout.strip().isdigit() else 0
    size=path.stat().st_size if path.exists() else 0
    event=dict(utc=start,code=run.returncode,http=status,bytes=size)
    if run.returncode==63 or size>LIMIT:
        return "compressed_limit",event
    if run.returncode==23:
        raise RuntimeError("Local file write failed")
    if status in (403,429):
        return "limit",event
    if status in RETRY_HTTP or run.returncode in RETRY_CURL:
        return "transient",event
    if run.returncode or status!=200:
        return "http_"+str(status) if status else "curl_"+str(run.returncode),event
    return "downloaded",event


class Guard:
    def __init__(self,folder,name):
        self.folder,self.name,self.last=folder,name,time.monotonic()
        self.burst=time.process_time()
    def __call__(self,force=False):
        if not force and time.monotonic()-self.last<1.5:
            return
        check_space(self.folder)
        d=snapshot(self.folder,False)
        long=time.process_time()-self.burst>=1.45
        if force or long or d.get("pressure",1)!=1 or d.get("mem_pct",100)<28:
            ready(self.folder,self.name,6 if long else 0)
            self.burst=time.process_time()
        self.last=time.monotonic()


def read_record(path):
    with gzip.open(path,"rb") as stream:
        entry=json.load(stream)
    if "facts" in entry and sha256(ex.serialize(entry["facts"])).hexdigest()!=entry["facts_sha256"]:
        raise ValueError("Fact digest mismatch")
    return entry


def scan(folder, row, ref="HEAD", wait=0):
    label=row["repo_id"]
    ready(folder,"get-"+label,wait)
    record=dict(row=row,ref=ref,started=utc(),attempts=[])
    guard=Guard(folder,"parse-"+label)
    for i in range(3):
        if i:
            ready(folder,"retry-"+label,90 if state=="limit" else 6*2**i)
        with tempfile.TemporaryDirectory(dir=folder,prefix="stream-") as temp:
            path=Path(temp)/"download.tar.gz"
            try:
                state,event=get(row["repo"],ref,path)
            except subprocess.TimeoutExpired:
                state,event="transient",dict(utc=utc(),code=-1,http=0,bytes=0)
            record["attempts"].append(event)
            if state=="compressed_limit" and path.exists() and path.stat().st_size>=2048:
                # Preserve identity even if the rest of the archive was not obtained.
                try:
                    with gzip.open(path,"rb") as part:
                        import re
                        match=re.search(rb" comment=([0-9a-f]{40}|[0-9a-f]{64})\n",part.read(2048))
                        if match:
                            record["commit"]=match[1].decode("ascii")
                except (OSError,EOFError,zlib.error):
                    pass
            if state=="downloaded":
                guard(True)
                record["archive_sha256"]=ex.file_hash(path)
                try:
                    with tarfile.open(path,"r|gz") as t:
                        commit=t.pax_headers.get("comment","")
                        if not sp.SHA.fullmatch(commit) or (ref!="HEAD" and ref!=commit):
                            raise ValueError("Missing or changed commit")
                        record["commit"]=commit
                    facts=ex.extract(path,guard)
                    if facts["commit"]!=record["commit"]:
                        raise ValueError("Archive identity changed")
                    record.update(facts=facts,facts_sha256=sha256(ex.serialize(facts)).hexdigest())
                    state="ok"
                except ex.Oversize as e:
                    state=str(e)
                except (EOFError,tarfile.TarError,gzip.BadGzipFile,zlib.error):
                    state="transient"
                    event["archive_error"]=True
            if state not in ("transient","limit"):
                break
    if state=="limit" and all(x["http"]==403 for x in record["attempts"]):
        state="http_403"
    if state=="limit":
        raise RuntimeError("GitHub temporarily restricted downloads. Resume later.")
    record.update(status=state,finished=utc())
    return record


def collect(folder,maximum=None):
    ready(folder,"source-lock")
    roster=lock(folder)
    print("ROSTER LOCKED",len(roster),ex.file_hash(folder/"roster.csv"),flush=True)
    output=folder/"facts"
    output.mkdir(exist_ok=True)
    commits={}
    last_end=0
    count=bad=0
    for j,row in enumerate(roster,1):
        path=output/(row["repo_id"]+".json.gz")
        if path.exists():
            ent=read_record(path)
            if row!=ent["row"]:
                raise ValueError("Unexpected discovery record")
            if ent["status"]=="ok":
                commits[ent["commit"]]=row["repo_id"]
            del ent
            continue
        ent=scan(folder,row,wait=max(0,last_end+6-time.monotonic()))
        last_end=time.monotonic()
        if ent["status"]=="ok":
            if ent["commit"] in commits:
                ent.update(status="duplicate_commit",duplicate_of=commits[ent["commit"]])
                del ent["facts"]
            else:
                commits[ent["commit"]]=row["repo_id"]
        bad=(bad+1 if ent["status"] in ("transient","http_403") or ent["status"].startswith("curl_") else 0)
        if bad>=3:
            raise RuntimeError("Repeated network errors. Resume after connectivity returns.")
        check_space(folder)
        atomic(path,gzip.compress(ex.serialize(ent)+b"\n",compresslevel=5,mtime=0))
        peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(utc(),j,len(roster),row["frame"],row["repo_id"],ent["status"],
              len(ent["attempts"]),ent["attempts"][-1]["bytes"],
              "peak_KiB",peak//1024 if sys.platform=="darwin" else peak,flush=True)
        del ent
        gc.collect()
        count+=1
        if maximum and count>=maximum:
            return
    print(utc(),"COMPLETED",len(roster),flush=True)


def replay(folder,work,ids):
    """Re-fetch selected commits. Compare file digests and every derived fact."""
    work.mkdir(exist_ok=True,parents=True)
    roster=sp.load_roster(folder/"roster.csv")
    selected=set(ids)
    if selected - {r["repo_id"] for r in roster}:
        raise ValueError("Unknown ID")
    n=0
    for row in roster:
        if selected and row["repo_id"] not in selected:
            continue
        saved=read_record(folder/"facts"/(row["repo_id"]+".json.gz"))
        if row!=saved["row"]:
            raise ValueError("Roster mismatch")
        if saved["status"]!="ok":
            continue
        observed=scan(work,row,saved["commit"],6 if n else 0)
        if observed["status"]!="ok" or observed["facts"]!=saved["facts"]:
            raise ValueError("Replay mismatch or source unavailable for "+row["repo"])
        print("REPLAY",row["repo_id"],saved["commit"],saved["facts_sha256"],flush=True)
        n+=1
        del saved,observed
    if not n:
        raise ValueError("No available records")
    print("Verified",n)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--replay",type=Path,metavar="NEW_SCRATCH")
    p.add_argument("--ids",nargs="+",default=[])
    p.add_argument("--maximum",type=int)
    a=p.parse_args()
    if sys.version_info[:2]!=(3,11):
        p.error("Use CPython 3.11")
    if a.replay:
        replay(a.folder,a.replay,a.ids)
    elif a.ids:
        p.error("--ids is for replay only")
    else:
        collect(a.folder,a.maximum)
