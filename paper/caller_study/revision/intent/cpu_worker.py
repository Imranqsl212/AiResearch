"""One serial stream of public archives. No local paths, credentials or dataset inputs."""
import gc
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import time
import zipfile


def run(root,out,roster,deadline):
    if sys.version_info[:2]!=(3,11) or platform.python_implementation()!="CPython":
        raise RuntimeError("Unsupported interpreter")
    sys.path.insert(0,str(root))
    from study.revision.github_sample import acquire as acq, resume
    from study.revision.github_sample.maccontrol import utc
    if sys.platform.startswith("linux"):
        resource.setrlimit(resource.RLIMIT_AS,(1536*1024**2,1536*1024**2))
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    if len({item[1] for item in roster})!=len(roster):
        raise ValueError("Repeated project")
    state={"start":utc(),"python":sys.version.split()[0],"curl":subprocess.check_output(
        ["curl","-q","--version"],text=True).splitlines()[0],"count":0,"total":len(roster),
        "mask":"names-ids","stop":"running","records":{}}
    def save():
        state["end"]=utc()
        acq.atomic(out/"report.json",acq.ex.serialize(state)+b"\n")
    save()
    print("Verified CPU worker",state["python"],len(roster),flush=True)
    acq.get=resume.get
    last=bad=0
    try:
        with zipfile.ZipFile(out/"records.zip","x",zipfile.ZIP_STORED) as z:
            for j,(name,rid) in enumerate(roster,1):
                if time.time()>=deadline-180:
                    state["stop"]="clock"
                    break
                row=dict(repo=name,repo_id=rid)
                ent=acq.scan(root,row,wait=max(0,last+6-time.monotonic()))
                last=time.monotonic()
                bad=bad+1 if ent["status"] in ("transient","http_403") or ent["status"].startswith("curl_") else 0
                if bad>=3:
                    state["stop"]="network"
                    break
                acq.check_space(root)
                raw=gzip.compress(acq.ex.serialize(ent)+b"\n",compresslevel=5,mtime=0)
                z.writestr(rid+".json.gz",raw)
                state["records"][rid]=hashlib.sha256(raw).hexdigest()
                state["count"]=j
                save()
                if j in (1,3) or j%10==0:
                    print("Count public",j,"of",len(roster),"peak KiB",
                          resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,flush=True)
                del raw,ent
                gc.collect()
            else:
                state["stop"]="finished"
    except Exception as e:
        state["stop"]="error-"+type(e).__name__
        print("Issue in collection",state["stop"],str(e)[:100],flush=True)
    finally:
        save()
        print("Outcome",state["stop"],state["count"],flush=True)


if __name__=="__main__":
    run(Path(__file__).resolve().parent, Path(sys.argv[1]),json.load(sys.stdin),float(sys.argv[2]))
