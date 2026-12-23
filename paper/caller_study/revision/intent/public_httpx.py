"""Compare pinned HTTPX clients on the S9 test inputs. See HTTPX_PUBLIC.md.

All original source files stay outside the evidence package. The optional child
runs an HTTP client on inert JSON data and returns only lengths and digests.
The compare subcommand is an independent offline step on recorded measurements.
"""
from __future__ import annotations
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
VERSIONS = ("0.27.2","0.28.0")


def child():
    import ssl  # Needed by the library before the isolation boundary is set.
    import hashlib
    job = json.load(sys.stdin)
    wheels = list(map(Path, job["wheels"]))
    isolate = runpy.run_path(str(HERE/"isolated.py"))["isolate"]
    mode = isolate(wheels)
    import httpx
    if httpx.__version__ != job["version"] or not str(httpx.__file__).startswith(str(wheels[0])+"/"):
        raise RuntimeError("HTTPX build")
    bodies = []

    def app(env, start):
        if env["REQUEST_METHOD"] != "POST" or env["CONTENT_TYPE"] != "application/json":
            raise ValueError("WSGI fields")
        b = env["wsgi.input"].read()
        if int(env["CONTENT_LENGTH"]) != len(b):
            raise ValueError("WSGI length")
        bodies.append(b)
        start("200 OK",[("Content-Type","application/json"),("Content-Length",str(len(b)))])
        return [b]

    url = "http://testserver"
    receipts = []
    with httpx.Client(transport=httpx.WSGITransport(app=app),base_url=url,trust_env=False) as client:
        for uid, value in job["items"]:
            if type(value) not in (list,dict):
                raise ValueError("input container")
            res = client.post("/echo",json=value)
            if res.status_code != 200 or res.content != bodies[-1] or len(receipts)+1 != len(bodies):
                raise ValueError("echo")
            # Serialize to retain key order and distinguish JSON true, 1 and 1.0.
            decoded = json.dumps(res.json(),ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()
            receipts.append([uid,len(bodies[-1]),hashlib.sha256(bodies[-1]).hexdigest(),
                             hashlib.sha256(decoded).hexdigest()])
    print(json.dumps(dict(version=httpx.__version__,mode=mode,python=sys.version.split()[0],
                          reverse=job["reverse"],rows=receipts),separators=(",",":")))


if __name__ == "__main__" and sys.argv[1:] == ["child"]:
    child()
    raise SystemExit

from .public_inputs import compact,digest,identify,lines,raw,stamp
from .stats import check,save


def write(target, data):
    with target.open("xb") as stream:
        stream.write(raw(data)+b"\n")


def sha_record(s):
    return bool(re.fullmatch("[a-f0-9]{64}",s))


def gathered(work):
    docs, values, origin = {}, {}, {}
    for src in sorted(work.glob("*.json")):
        doc = json.loads(src.read_bytes())
        h = doc["sha256"]
        check(sha_record(h) and src.stem == h and h not in docs, "source identity")
        attempts = doc["attempts"]
        check(attempts and sum(int(r[-1]) for r in attempts)==int(bool(doc["values"]))
              and bool(doc["values"]) == attempts[-1][-1], "transfer history")
        docs[h] = attempts
        for key,v in doc["values"].items():
            check(type(v) in (list,dict) and compact(values.setdefault(key,v)) == compact(v),
                  "different payloads")
            origin.setdefault(key,h)
    return docs, values, origin


def fingerprint(root, work, out):
    cases, sources, targets = identify(root)
    docs, values, origin = gathered(work)
    check(set(docs)==set(sources) and values.keys()<=cases.keys(), "pending or unexpected sources")
    mappings = defaultdict(set)
    for h in docs:
        for uid, _, _ in targets[h]:
            mappings[uid].add(h)
    check(set(mappings)==set(cases),"locations")
    a = {(r["repo"],r["fixture"]):r for r in lines(root/"A_fixtures.csv")
         if r["split"]=="payload" and r["eligible"]=="True"}
    b = {(r["repo"],r["fixture"]):r for r in lines(root/"B_fixtures.csv")}
    inputs = []
    for uid,(panel,rank,frame,repo,key) in sorted(cases.items()):
        ref = (a if panel=="A" else b)[repo,key]
        files = sorted(h for h in mappings[uid] if docs[h][-1][-1])
        check((uid in values) == bool(files) and (not files or files[0]==origin[uid]),"missing alternative")
        entry = dict(uid=uid,frame=frame,rank=rank,panel=panel,
                     payload=ref["payload"],source=origin.get(uid,""),
                     file_count=len(mappings[uid]),input_sha256="",legacy_sha256="",
                     compact_bytes="",legacy_bytes="",earlier_L=ref.get("L",""),
                     earlier_C=ref.get("C",""),earlier_byte_diff=ref.get("byte_diff",""))
        if files:
            value = values[uid]
            canon = json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
            check(digest(canon)==ref["payload"],"different payload")
            c, l = compact(value),json.dumps(value,allow_nan=False).encode()
            if panel=="B":
                check(digest(c)==key,"different request literal")
            entry.update(input_sha256=digest(c),legacy_sha256=digest(l),
                         compact_bytes=len(c),legacy_bytes=len(l))
        inputs.append(entry)
    out.mkdir(exist_ok=True,parents=True)
    check(not (out/"sources.json").exists() and not (out/"expected.csv").exists(),"preserve originals")
    hashes = {}
    for n in ("inventory.csv","A_fixtures.csv","B_fixtures.csv","sites.csv"):
        with (root/n).open("rb") as stream:
            hashes[n]=file_digest(stream,"sha256").hexdigest()
    write(out/"sources.json",dict(s9=hashes,receipts=docs))
    save(out/"expected.csv",inputs)
    print(len(docs),"source digests")
    print("Available",Counter(k[0] for k in values),"Expected",Counter(k[0] for k in cases))


def run(folder,work,output,version,reverse):
    from .run_clients import driver,wheel
    driver("preflight")
    lock=(HERE/"httpx_wheels.json").read_bytes()
    specs=[x for x in json.loads(lock) if x["package"]!="httpx" or x["version"]==version]
    check(len(specs)==8 and specs[0]["package"]=="httpx","wheel roster")
    paths=[wheel(folder,x) for x in specs]
    dst=output/(version+"-"+str(int(reverse))+".json")
    check(not dst.exists(),"preserve receipt")
    spec=(output/"expected.csv").read_bytes()
    _,values,_=gathered(work)
    data={r["uid"]:r for r in lines(output/"expected.csv") if r["source"]}
    check(set(values)==set(data) and all(digest(compact(v))==data[k]["input_sha256"]
                                          for k,v in values.items()),"frozen inputs")
    items=[(k,values[k]) for k in sorted(values,reverse=reverse)]
    start=stamp()
    with tempfile.TemporaryDirectory() as cwd:
        # The older version reads the certificate bundle at import time.
        idx=next(i for i,r in enumerate(specs) if r["package"]=="certifi")
        with ZipFile(paths[idx]) as z:
            destination=Path(cwd).resolve()/"certifi"
            destination.mkdir()
            for name in ("__init__.py","core.py","cacert.pem"):
                (destination/name).write_bytes(z.read("certifi/"+name))
        paths[idx]=str(destination.parent)
        job=dict(wheels=paths,version=version,reverse=reverse,items=items)
        proc=subprocess.run([sys.executable,"-ISB",str(HERE/"public_httpx.py"),"child"],
                            cwd=cwd,input=raw(job),capture_output=True,timeout=15,
                            env={"LANG":"C","LC_ALL":"C","TZ":"UTC","PATH":"/usr/bin:/bin"})
    if proc.returncode:
        raise RuntimeError("isolated HTTPX client failed "+str(proc.returncode))
    reply=json.loads(proc.stdout)
    reply.update(start=start,end=stamp(),lock=digest(lock),index=digest(spec))
    check(reply["mode"]=="read-only-v1" and len(reply["rows"])==len(items),"receipts")
    write(dst,reply)
    print(version,"reverse",reverse,len(items),"WSGI calls",start,reply["end"])


def kind(target,x,y):
    if x == target:
        return "both" if y == target else "older_only"
    return "newer_only" if y == target else "neither"


def check_pair(items):
    # Requiring a different normalized payload excludes reformatting the same value.
    hits = {x["payload"] for x in items if x["match"]=="both"}
    splits = {x["payload"] for x in items if x["match"] in ("older_only","newer_only")}
    return bool(hits and splits and len(hits|splits)>1)


def receipts(folder,expected):
    lock=digest((HERE/"httpx_wheels.json").read_bytes())
    index=digest((folder/"expected.csv").read_bytes())
    out={}
    for version in VERSIONS:
        for reverse in (False,True):
            doc=json.loads((folder/(version+"-"+str(int(reverse))+".json")).read_bytes())
            check(doc["lock"]==lock and doc["index"]==index and doc["version"]==version
                  and doc["mode"]=="read-only-v1" and doc["reverse"] is reverse
                  and doc["python"].startswith("3.11.") and doc["end"]>=doc["start"],"execution")
            rows=doc["rows"]
            check([r[0] for r in rows]==sorted(expected,reverse=reverse),"incomplete body ledger")
            check(all(0<r[1]<200000 and sha_record(r[2]) and sha_record(r[3]) for r in rows),
                  "body measurement")
            out[version, reverse]={k:(size,h,t) for k,size,h,t in rows}
    return out


def summarize(data):
    summary=[]
    for frame in ("all","R","E","later_E","T"):
        for panel in ("A","B"):
            subset = [x for x in data if x["panel"]==panel and
                      (frame=="all" or x["frame"]==frame or
                       (frame=="later_E" and x["frame"]=="E" and x["rank"]>373))]
            by_project=defaultdict(list)
            for x in subset:
                by_project[x["rank"]].append(x)
            complete=[g for g in by_project.values() if all(x["measured"] for x in g)]
            measured=[x for x in subset if x["measured"]]
            counts=Counter(r["match"] for r in measured)
            z=dict(scope=frame,panel=panel,projects=len(by_project),complete=len(complete),
                   planned=len(subset),measured=len(measured))
            for k in ("byte_change","read_change","repeat_change","forecast_error","s9_error"):
                z[k]=sum(x[k] for x in measured)
            if panel=="A":
                for key in ("both","older_only","newer_only","neither"):
                    z[key]=counts[key]
                check(sum(z[k] for k in ("both","older_only","newer_only","neither"))==len(measured),
                      "outcome partition")
                z["masked_projects"]=sum(check_pair(g) for g in complete)
                z["distinguished_projects"]=sum(any(x["match"] in ("older_only","newer_only") for x in g)
                                                   for g in complete)
            summary.append(z)
    return summary


def compare(folder,out):
    docs=json.loads((folder/"sources.json").read_bytes())
    sources=docs["receipts"]
    check(len(sources)==249 and all(sha_record(h) and q for h,q in sources.items()),"source ledger")
    rows=list(lines(folder/"expected.csv"))
    check(len({x["uid"] for x in rows})==len(rows)==583 and
          Counter(x["panel"] for x in rows)=={"A":504,"B":79},"case count")
    keys={x["uid"] for x in rows if x["source"]}
    runs=receipts(folder,keys)
    detail=[]
    for x in rows:
        uid=x["uid"]
        k=int(x["rank"])
        check(uid[:5]==x["panel"]+f"{k:03d}-" and sha_record(uid[5:])
              and sha_record(x["payload"]) and 1<=k<=700,"case identifier")
        check(x["frame"]==("R" if k<=120 else "E" if k<=540 else "T"),"rank")
        z=dict(uid=uid,panel=x["panel"],rank=k,frame=x["frame"],payload=x["payload"],measured=int(uid in keys))
        if z["measured"]:
            check(sources[x["source"]][-1][-1] and sha_record(x["input_sha256"])
                  and sha_record(x["legacy_sha256"]),"earlier file unavailable")
            a,b=(runs[v,False][uid] for v in VERSIONS)
            legacy=(int(x["legacy_bytes"]),x["legacy_sha256"])
            compact_body=(int(x["compact_bytes"]),x["input_sha256"])
            z.update(older_bytes=a[0],newer_bytes=b[0],byte_change=int(a[:2]!=b[:2]),
                     read_change=int(any(d[uid][2]!=x["input_sha256"] for d in runs.values())),
                     repeat_change=int(any(runs[v,False][uid]!=runs[v,True][uid] for v in VERSIONS)),
                     forecast_error=int(a[:2]!=legacy or b[:2]!=compact_body))
            if x["panel"]=="A":
                z["match"]=kind(uid[5:],a[1],b[1])
                z["s9_error"]=int((int(a[1]!=uid[5:]),int(b[1]!=uid[5:])) !=
                                  (int(x["earlier_L"]),int(x["earlier_C"])))
            else:
                z["match"]=""
                z["s9_error"]=int(z["byte_change"]!=int(x["earlier_byte_diff"]))
        detail.append(z)
    summary=summarize(detail)
    save(out/"httpx_public.csv",detail)
    save(out/"httpx_public_summary.csv",summary)
    for r in summary[:2]:
        print(r)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    cmd=sub.add_parser("inputs")
    cmd.add_argument("s9",type=Path)
    cmd.add_argument("work",type=Path)
    cmd.add_argument("folder",type=Path)
    cmd=sub.add_parser("run")
    cmd.add_argument("wheels",type=Path)
    cmd.add_argument("work",type=Path)
    cmd.add_argument("folder",type=Path)
    cmd.add_argument("version",choices=VERSIONS)
    cmd.add_argument("--reverse",action="store_true")
    cmd=sub.add_parser("compare")
    cmd.add_argument("folder",type=Path)
    cmd.add_argument("out",type=Path)
    a=p.parse_args()
    if a.action=="inputs":
        fingerprint(a.s9,a.work,a.folder)
    elif a.action=="run":
        run(a.wheels,a.work,a.folder,a.version,a.reverse)
    else:
        compare(a.folder,a.out)
