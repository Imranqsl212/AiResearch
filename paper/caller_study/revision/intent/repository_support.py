"""Assemble S9 with only derived archive facts and the evidence for the CPU handoff."""
from __future__ import annotations
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile
from ..github_sample import supplement,analyze,choices,acquire,audit_snapshots
from . import continuation
from .support import WORK,ROOT,OUT,D,inspect_bytes,item

HERE=Path(__file__).resolve().parent
FOLDER=WORK/"continuation"
STATS=D/"Repositories"

def sources(folder,out):
    old=supplement.STATE,supplement.STATS
    supplement.STATE,supplement.STATS=folder,out
    try:
        for key,path in supplement.paths():
            if key=="inputs/cutoff.json" and not path.exists():
                continue
            if key=="README.md":
                continue
            yield key,path
    finally:
        supplement.STATE,supplement.STATS=old
    for name in ("interim-373.json","continuation.md","continuation.utc"):
        yield "inputs/"+name,folder/name
    for path in sorted(folder.glob("receipt-c22g*.json")):
        need=re.fullmatch("receipt-(c22g[0-9]+).json",path.name)
        if not need:
            raise ValueError("worker label")
        tag=need[1]
        yield "inputs/"+path.name,path
        other=folder/f"transfer-{tag}.json"
        yield "inputs/"+other.name,other
        privacy=WORK/"cloud"/tag/"privacy.json"
        info=json.loads(privacy.read_bytes())
        if (str(info["is_private"]).lower()!="true" or
                any(str(info[k]).lower()!="false" for k in ("enable_gpu","enable_tpu"))):
            raise ValueError("worker privacy")
        yield f"inputs/provenance/{tag}.json",privacy
    yield "results/timeline.json",out/"timeline.json"
    yield "README.md",HERE/"REPOSITORIES.md"
    for name in ("__init__.py","continuation.py","cpu_stage.py","cpu_boot.py","cpu_worker.py","resources.py","replay_commits.py","test_cpu_stage.py","related.py"):
        file=HERE/name
        yield str(file.relative_to(ROOT)),file

def build(folder=FOLDER,out=STATS,preview=False):
    roster=analyze.verify_source(folder)
    timeline=continuation.verify_timeline(folder,roster)
    if not preview:
        planned=audit_snapshots.selected(folder,out)
        completed=list(choices.rows(out/"audit_commits.csv"))
        if [r["repo_id"] for r,_,_ in planned]!=[r["repo_id"] for r in completed]:
            raise ValueError("commit replay targets")
        for r in completed:
            record=acquire.read_record(folder/"facts"/(r["repo_id"]+".json.gz"))
            if r["commit"]!=record["commit"] or r["expected"]!=record["facts_sha256"]:
                raise ValueError("different target")
            if r["status"]=="ok" and not (r["identical"]=="1" and r["actual"]==r["expected"]):
                raise ValueError("source difference")
    dest=WORK/"S9-preview.zip" if preview else OUT/"S9_File.zip"
    temp=dest.with_suffix(".stage")
    manifest={}
    with ZipFile(temp,"w") as z:
        z.writestr(item("paper/__init__.py"),b"")
        manifest["paper/__init__.py"]=sha256(b"").hexdigest()
        for name,path in sorted(sources(folder,out)):
            if path.is_symlink() or name in manifest:
                raise ValueError("invalid source "+name)
            b=path.read_bytes()
            if name.endswith("/cpu_stage.py"):
                # The allowlist checker itself contains path fragments to reject.
                inspect_bytes(name,b.replace(b"/Users/|",b""))
            else:
                inspect_bytes(name,b)
            manifest[name]=sha256(b).hexdigest()
            z.writestr(item(name),b)
        z.writestr(item("SHA256SUMS"),supplement.hashlist(manifest))
    with ZipFile(temp) as z:
        if z.testzip() is not None:
            raise ValueError("invalid archive")
    temp.replace(dest)
    print(dest.name,len(manifest),"members plus manifest",timeline["attempted"],"recorded",
          dest.stat().st_size,"bytes",acquire.ex.file_hash(dest))

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--preview",type=Path)
    a=p.parse_args()
    if a.preview:
        build(a.preview/"inputs",a.preview/"ref",True)
    else:
        build()
