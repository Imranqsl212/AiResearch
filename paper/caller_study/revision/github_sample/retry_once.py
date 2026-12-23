"""One documented retry after a completed sequence of service limits.

Use only for an unfinished selected record following a service-limit stop.
Uses the same public address, cutoff and parser. Record the final HTTP code
and the Retry-After value if supplied. No further request is made here.
"""
import argparse
from datetime import datetime,timezone
import gzip
from pathlib import Path
import subprocess
from . import acquire, compatible, resume
from .maccontrol import check_space,utc


def final_attempt(repo,ref,path):
    if not compatible.NAME.fullmatch(repo) or repo.split("/")[1] in (".","..") or ref!="HEAD":
        raise ValueError("unexpected public URL")
    args=["curl","-q","--fail","--silent","--show-error","--proto","=https",
          "--connect-timeout","15","--max-time","100","--max-filesize",str(acquire.LIMIT),
          "--write-out","%{http_code}|%header{retry-after}","--output",str(path),
          "https://codeload.github.com/"+repo+"/tar.gz/HEAD"]
    start=utc()
    run=subprocess.run(args,capture_output=True,timeout=110)
    status,_,delay=run.stdout.decode("ascii",errors="replace").partition("|")
    code=int(status) if status.isdigit() else 0
    size=path.stat().st_size if path.exists() else 0
    event=dict(utc=start,code=run.returncode,http=code,bytes=size,retry_after=delay[:60],
               recovery="single attempt following service-limit stop")
    if run.returncode==23:
        raise RuntimeError("file write error")
    if run.returncode==63 or size>acquire.LIMIT or (
            run.returncode==56 and code==200 and size==acquire.LIMIT):
        return "compressed_limit",event
    if run.returncode==0 and code==200:
        return "downloaded",event
    if code in (403,429):
        return "service_limit",event
    return ("http_"+status if code and code!=200 else "curl_"+str(run.returncode)),event


def recover(folder,repo_id):
    roster=acquire.lock(folder)
    unfinished=[r for r in roster if not (folder/"facts"/(r["repo_id"]+".json.gz")).exists()]
    row=unfinished[0]
    if row["repo_id"]!=repo_id:
        raise ValueError("the next unfinished record must match")
    last=(folder/"acquire.log").read_text().strip().splitlines()[-1]
    if "temporarily restricted" not in last:
        raise ValueError("expected a service-limit stop")
    log=(folder/"acquire.log").stat().st_mtime
    if datetime.now(timezone.utc).timestamp()-log<600:
        raise ValueError("wait at least 10 minutes after the last response")
    check_space(folder)
    old=acquire.get
    calls=[]
    def single(*args):
        if calls:
            raise RuntimeError("one recovery request only")
        calls.append(1)
        return final_attempt(*args)
    try:
        acquire.get=single
        result=acquire.scan(folder,row)
    finally:
        acquire.get=old
    if result["status"]=="ok":
        for r in roster[:roster.index(row)]:
            earlier=acquire.read_record(folder/"facts"/(r["repo_id"]+".json.gz"))
            if earlier["status"]=="ok" and earlier["commit"]==result["commit"]:
                result.update(status="duplicate_commit",duplicate_of=r["repo_id"])
                del result["facts"]
                break
    check_space(folder)
    result.update(previous_uncommitted_attempts=3,adapter_sha256=acquire.ex.file_hash(Path(__file__)))
    target=folder/"facts"/(repo_id+".json.gz")
    if target.exists():
        raise ValueError("refusing to replace")
    acquire.atomic(target,gzip.compress(acquire.ex.serialize(result)+b"\n",compresslevel=5,mtime=0))
    print(utc(),repo_id,result["status"],result["attempts"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("repo_id")
    a=p.parse_args()
    recover(a.folder,a.repo_id)
