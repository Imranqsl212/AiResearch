"""Move only the ordered unattempted public slugs and IDs plus code, then reconcile locally."""
from argparse import ArgumentParser
from collections import Counter
import base64
from datetime import datetime,timezone
import gzip
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from zipfile import ZipFile
import zlib

from ..github_sample import acquire as acq, compatible as sp
from ..github_sample.maccontrol import utc

HERE=Path(__file__).resolve().parent
CUTOFF=datetime(2026,12,22,20,45,tzinfo=timezone.utc).timestamp()
digest=lambda b:sha256(b).hexdigest()
raw=acq.ex.serialize

def need(ok,why):
    if not ok:
        raise ValueError(why)

def check(folder):
    roster=acq.lock(folder)
    facts=folder/"facts"
    ids={x.name[:-8] for x in facts.glob("*.json.gz")}
    n=len(ids)
    need(428<=n<=700 and len(roster)==700 and ids=={r["repo_id"] for r in roster[:n]},"non-prefix")
    return roster,n

def sources():
    src={"cpu_worker.py":(HERE/"cpu_worker.py").read_text()}
    for name in ("acquire.py","resume.py","extract.py","maccontrol.py","literal_calls.py","links.py",
                 "../extension/crosscheck.py","../extension/external.py","../../operations.py"):
        fn=(acq.HERE/name).resolve()
        src["study/"+fn.relative_to(HERE.parents[1]).as_posix()]=fn.read_text()
    src["study/revision/github_sample/compatible.py"]=(
        f"import re\nNAME=re.compile({sp.NAME.pattern!r})\nSHA=re.compile({sp.SHA.pattern!r})\n")
    # external.py reads this on import, but its release roster is not part of scan().
    src["study/revision/extension/PROTOCOL.md"]=""
    for pkg in ("study","study/revision","study/revision/github_sample","study/revision/extension"):
        src[pkg+"/__init__.py"]=""
    for code in src.values():
        need(not re.search(r"/Users/|\.research-state|KAGGLE_|GITHUB_TOKEN|Authorization:|@[\w.-]+\.(com|org)",code,re.I),"unexpected source details")
    return src

def pack(folder,root,owner,cap):
    roster,n=check(folder)
    need(n<700 and re.fullmatch("c22g[0-9]{1,2}",root.name) and 500<=cap<=10000,"batch")
    if n==428:
        need(roster[427]["repo_id"]=="1195138276" and roster[428]["repo_id"]=="1243977892","boundary")
    rows=[[r["repo"],r["repo_id"]] for r in roster[n:]]
    need(all(sp.NAME.fullmatch(k) and i.isdigit() for k,i in rows),"slug")
    src=sources()
    data=raw(dict(roster=rows,source=src))
    with tempfile.TemporaryDirectory(dir=folder) as d:
        for fn,body in src.items():
            p=Path(d)/fn
            p.parent.mkdir(parents=True,exist_ok=True)
            p.write_text(body)
        test=Path(d)/"dry"
        test.mkdir()
        call=[sys.executable,"-ISB",str(Path(d)/"cpu_worker.py"),str(test),str(CUTOFF)]
        subprocess.run(call,input=b"[]",check=True,timeout=20)
        need(json.loads((test/"report.json").read_bytes())["stop"]=="finished","worker imports")
    script=(HERE/"cpu_boot.py").read_text()+"\ncollect(%r,%r,%d,%d)\n"%(
        base64.b64encode(zlib.compress(data,9)).decode(),digest(data),cap,CUTOFF)
    compile(script,"cpu","exec")
    book=raw(dict(nbformat=4,nbformat_minor=4,metadata={"kernelspec":dict(
        language="python",display_name="Python 3",name="python3")},cells=[dict(
        cell_type="code",execution_count=None,metadata={},outputs=[],source=script.splitlines(True))]))
    title="Client Defaults Collection "+root.name.upper()
    slug=title.lower().replace(" ","-")
    meta=raw(dict(code_file="run.ipynb",is_private=True,id=owner+"/"+slug,language="python",
        kernel_type="notebook",title=title,enable_gpu=False,enable_tpu=False,enable_internet=True,
        dataset_sources=[],competition_sources=[],kernel_sources=[],model_sources=[]))
    entry=dict(utc=utc(),slug=slug,notebook=digest(book),metadata=digest(meta),cap=cap,study="collection",
        start=n+1,count=len(rows),ids=digest(raw(rows)),signature=digest(data),
        scripts={k:digest(v.encode()) for k,v in src.items()},roster=acq.ex.file_hash(folder/"roster.csv"),
        cutoff=CUTOFF)
    out=root/"upload"
    out.mkdir(parents=True)
    (out/"run.ipynb").write_bytes(book)
    (out/"kernel-metadata.json").write_bytes(meta)
    (root/"local.json").write_bytes(raw(entry)+b"\n")
    (folder/("transfer-"+root.name+".json")).write_bytes(raw({k:v for k,v in entry.items() if k!="slug"})+b"\n")
    print("Only public pairs",len(rows),"ranks",n+1,700,"code files",len(src),"private CPU",len(book),digest(book))

def verify_combined(facts):
    """Verify the two section counters and their sum against the merged site list.

    The worker verifies each section separately before combining them. A stored
    project's coverage is then nested under tests and other. verify_facts
    expects flat counters and must never be passed the nested object directly.
    """
    sections=facts["coverage"]
    need(set(sections)=={"tests","other"},"coverage sections")
    need(all(f["subset"] in sections for f in facts["files"]),"file section")
    total=Counter()
    for key,part in sections.items():
        files=[f for f in facts["files"] if f["subset"]==key]
        if part["omitted"]:
            need(key=="other" and not files,"omitted section")
            continue
        count={k:v for k,v in part.items() if k not in ("omitted","sha256")}
        need(all(type(n) is int and n>=0 for n in count.values()),"section counts")
        total.update(count)
        sites=Counter(hit[0] for f in files for hit in f["sites"])
        need(all(sites[k]==count.get(k+"_occurrences",0) for k in "ABCD"),"section site totals")
    acq.ex.verify_facts(dict(facts,coverage=total))
    need(total["parse_failures"]==len(facts["issues"]),"parse accounting")


def receive(folder,root):
    roster,n=check(folder)
    batch=json.loads((root/"local.json").read_bytes())
    out=root/"result/collection"
    info=json.loads((out/"report.json").read_bytes())
    start=batch["start"]-1
    rows=roster[start:]
    need(start<=n<=start+info["count"] and info["total"]==len(rows) and
        digest(raw([[r["repo"],r["repo_id"]] for r in rows]))==batch["ids"] and
        batch["roster"]==acq.ex.file_hash(folder/"roster.csv"),"coverage")
    need(info["python"]=="3.11.18" and batch["signature"] in (root/"kaggle.log").read_text(),"implementation")
    def ts(t):
        return datetime.fromisoformat(t).timestamp()
    need(ts(batch["utc"])<=ts(info["start"])<=ts(info["end"])<=CUTOFF,"time window")
    existing=folder/"facts"
    first={}
    for row in roster[:start]:
        e=acq.read_record(existing/(row["repo_id"]+".json.gz"))
        need(e["row"]==row,"local identity")
        if e["status"]=="ok":
            first[e["commit"]]=row["repo_id"]
    files=[r["repo_id"]+".json.gz" for r in rows[:info["count"]]]
    prev=ts(info["start"])
    need(len(info["records"])==len(files)==info["count"],"manifest length")
    with ZipFile(out/"records.zip") as z:
        need(z.namelist()==files and all(f.file_size<=32*1024**2 for f in z.infolist()),"order")
        with tempfile.TemporaryDirectory(dir=folder) as d:
            for row,fn in zip(rows,files):
                rid=row["repo_id"]
                b=z.read(fn)
                need(digest(b)==info["records"][rid],"hash")
                p=Path(d)/fn
                p.write_bytes(b)
                e=acq.read_record(p)
                need(e["row"]==dict(repo=row["repo"],repo_id=rid) and e["ref"]=="HEAD","project")
                need(1<=len(e["attempts"])<=3 and prev<=ts(e["started"])<=ts(e["finished"])<=ts(info["end"]),"attempts")
                prev=ts(e["finished"])+6
                need(all(ts(e["started"])<=ts(a["utc"])<=ts(e["finished"]) for a in e["attempts"]),"event clock")
                need(bool(re.fullmatch(r"ok|compressed_limit|archive_safety_limit|tests_limit|other_limit|transient|http_\d+|curl_\d+",e["status"])),"status")
                e["row"]=row
                if e["status"]=="ok":
                    verify_combined(e["facts"])
                    need(e["commit"]==e["facts"]["commit"] and sp.SHA.fullmatch(e["commit"])
                         and re.fullmatch("[a-f0-9]{64}",e["archive_sha256"]) and
                         e["attempts"][-1]["bytes"]<=acq.LIMIT and e["attempts"][-1]["http"]==200,"facts")
                    if e["commit"] in first:
                        e.update(status="duplicate_commit",duplicate_of=first[e["commit"]])
                        del e["facts"]
                    else:
                        first[e["commit"]]=rid
                else:
                    need("facts" not in e,"partial facts")
                p.write_bytes(gzip.compress(raw(e)+b"\n",compresslevel=5,mtime=0))
                if (existing/fn).exists():
                    need(acq.read_record(existing/fn)==e,"immutable record")
            for fn in files:
                if not (existing/fn).exists():
                    (Path(d)/fn).replace(existing/fn)
    acq.atomic(folder/("receipt-"+root.name+".json"),raw(info)+b"\n")
    print("Verified ranks",start+1,start+len(files),info["stop"],"total",len(list(existing.glob("*.json.gz"))))

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["pack","receive"])
    p.add_argument("folder",type=Path)
    p.add_argument("root",type=Path)
    p.add_argument("--owner")
    p.add_argument("--cap",type=int,default=8800)
    a=p.parse_args()
    if a.action=="pack":
        pack(a.folder,a.root,a.owner,a.cap)
    else:
        receive(a.folder,a.root)
