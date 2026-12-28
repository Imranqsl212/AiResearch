"""Optional receiver study in macOS read-only, offline children. No model calls.

Use --measure with a new path from a full author checkout. No downloaded module
is imported by the parent process. Static release argument extraction reuses
the pinned screen. Public receipts contain digests instead of third-party data.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
from email.parser import BytesParser
import io
import os
from pathlib import Path
import resource
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import clients, sources
from records import HERE, PANEL, ROOT, SRC, Source, decode, file_hash, pin, require, sha, wire
from reexecute import utc
from upstream_extract import encode

FRAMES = {"P11":("polyline",),"P19":("dictdiffer",),"P21":("flatten-dict","six")}
PLAN = HERE/"CONSUMER_PLAN.md"
UPSTREAM = HERE/"evidence/upstream.jsonl"
EVIDENCE = HERE/"evidence/consumers.jsonl"
DRIVER = ROOT/SRC/"isolated.py"


def canonical(value):
    """Order-insensitive dictionaries. Preserve other types, including bool."""
    if type(value) is dict:
        pairs = [[canonical(k),canonical(v)] for k,v in value.items()]
        return ["mapping",sorted(pairs,key=lambda x:encode(x[0]))]
    if type(value) in (list,tuple):
        return [type(value).__name__,list(map(canonical,value))]
    require(type(value) in (int,float,bool,str,type(None)),"unexpected consumer value")
    return [type(value).__name__,value]


def normalized(pid,value):
    if pid=="P11":
        require(type(value) in (list,tuple),"sequence expected")
        pairs = []
        for row in value:
            require(type(row) in (list,tuple) and len(row)==2 and
                    all(type(v) in (int,float) for v in row),"coordinate pair")
            pairs.append([v.as_integer_ratio() for v in row])
        return ["coordinates",pairs]
    require(pid in ("P19","P21") and type(value) is dict,"mapping expected")
    return canonical(value)


def tag(pid,value,stable):
    return dict(status="value",typed=sha(encode(stable(value))),normalized=sha(encode(normalized(pid,value))))


def read_value(pid,value,setting):
    if pid=="P11":
        import polyline
        return polyline.decode(value,precision=5,geojson=setting)
    if pid=="P19":
        import dictdiffer
        return dictdiffer.patch(value,{})
    require(pid=="P21","unspecified consumer")
    from flatten_dict import unflatten
    return unflatten(value,splitter=setting)


def producer(fn,args,pid,options,order,stable):
    try:
        value = fn(*copy.deepcopy(args))
    except Exception as exc:
        return dict(status="raises",name=type(exc).__name__,read=[])
    result = dict(status="value",typed=sha(encode(stable(value))),read=[None,None])
    for t in order:
        try:
            obj = read_value(pid,copy.deepcopy(value),options[t])
        except Exception as exc:
            result["read"][t] = dict(status="raises",name=type(exc).__name__)
        else:
            result["read"][t] = tag(pid,obj,stable)
    return result


def child(job):
    pid = job["pid"]
    require(sys.platform=="darwin" and sys.version_info[:2]==(3,11) and sys.flags.isolated
            and sys.flags.no_site and pid in FRAMES and file_hash(DRIVER)==job["driver"],"driver or runtime")
    paths = [Path(p).resolve(strict=True) for p in job["wheels"]]
    require(len(paths)==len(FRAMES[pid]) and all(file_hash(p)==h for p,h in
            zip(paths,job["pins"],strict=True)),"wheel pins")
    core = runpy.run_path(str(DRIVER))
    flag = core["isolate"](paths)
    stable = core["stable"]
    order = job["order"]
    require(order in ([0,1],[1,0]),"order")
    output = []
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        files = []
        for f in ("client0.py","client1.py","explicit.py"):
            require(file_hash(Path(f))==job["clients"][f],"client file")
            files.append(runpy.run_path(f)["run"])
        for source,h,x in job["items"][::1-2*order[0]]:
            require(h==sha(encode(x)),"input hash")
            options = job["options"]
            pairs = [None,None]
            for i in order:
                # Each producer is called once. Each output goes independently
                # to both consumers on fresh copies. No predicted program runs.
                reference = producer(files[2],[x,options[i]],pid,options,order,stable)
                candidate = producer(files[i],[x],pid,options,order,stable)
                pairs[i] = [candidate,reference]
            output.append(dict(source=source,digest=h,original=tag(pid,x,stable),pairs=pairs))
    report = dict(pid=pid,order=order,isolation=flag,python=sys.version.split()[0],rows=output,
                  peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
    sys.stdout.buffer.write(encode(report))


def launch(work,task):
    proc = subprocess.run([sys.executable,"-ISB",str(HERE/"consumer_run.py"),"--child"],
                  input=encode(task),cwd=work,capture_output=True,timeout=20,
                  env={"LANG":"C","LC_ALL":"C","TZ":"UTC","PATH":"/usr/bin:/bin"})
    if proc.returncode:
        name = proc.stderr.decode("utf8","replace").splitlines()
        tag_ = name[-1].split(":",1)[0] if name else "none"
        raise RuntimeError("child "+str(proc.returncode)+" "+(tag_ if tag_.isidentifier() else "unknown"))
    require(len(proc.stdout)<=2**20,"result too large")
    result = decode(proc.stdout)
    require(result["isolation"]=="read-only-v1" and result["pid"]==task["pid"] and
            result["order"]==task["order"] and result["peak_kib"]<120*1024,"child identity or resources")
    return result


def dependencies(data):
    roster = {x["package"]:x for x in data.obj(SRC+"packages.json")}
    return {k:roster[k] for names in FRAMES.values() for k in names}


def artifacts(data,root,cache):
    from application_replay import get
    from paper.caller_study.revision.intent import run_clients
    import upstream

    def copy_or_fetch(url,name,p):
        require(urlsplit(url).netloc=="files.pythonhosted.org" and
                urlsplit(url).path.endswith("/"+name) and Path(name).name==name,"package URL")
        path = root/name
        if cache:
            with (cache/name).open("rb") as f:
                value = f.read(p["size"]+1)
            pin(value,p["sha256"],name)
            path.write_bytes(value)
        else:
            get(url,path,p["size"],p["sha256"])
        require(path.stat().st_size==p["size"],"unexpected artifact size")
        return path

    paths = {}
    for name,p in dependencies(data).items():
        path = copy_or_fetch(p["url"],p["filename"],p)
        paths[name] = run_clients.wheel(root,p)
        with ZipFile(path) as z:
            entry, = [k for k in z.namelist() if k.endswith(".dist-info/METADATA")]
            obj = BytesParser().parsebytes(z.read(entry))
            require(obj["Name"].lower().replace("_","-")==name and obj["Version"]==p["version"],"wheel identity")
    archives = {}
    for pid,row in upstream.pins(data).items():
        if pid in ("P11","P19"):
            archives[pid] = copy_or_fetch(row["source"],Path(urlsplit(row["source"]).path).name,row)
    return paths,archives


def identity(data,client,original):
    pid = client.pid
    deps = dependencies(data)
    return dict(pid=pid,collector=file_hash(HERE/"consumer_run.py"),driver=data.digests[SRC+"isolated.py"],
                clients={k:v for k,v in client.source_hashes.items() if k.endswith(".py")},
                versions={k:deps[k]["version"] for k in FRAMES[pid]},
                wheels={k:deps[k]["sha256"] for k in FRAMES[pid]},upstream=file_hash(UPSTREAM),
                sdist=original["sdist"] if original["choices"] else None,
                panel=data.digests[PANEL],plan=file_hash(PLAN))


def project(data,client,old,paths,archives,folder,root,record):
    from paper.caller_study.revision.intent import resources
    import upstream
    pid = client.pid
    inputs = [["withheld",sha(encode(x)),x] for x in client.spec["inputs"][2:]]
    if old["choices"]:
        require(old["status"]=="measured" and file_hash(archives[pid])==old["sdist"],"release pin")
        with TemporaryDirectory(dir=folder) as scan, resources.slot(root):
            resources.ready(root,pid+"-inputs",heavy=True)
            (Path(scan)/"source.tar.gz").write_bytes(archives[pid].read_bytes())
            extract = upstream.launch(Path(scan),dict(op="scan",pid=pid,sdist=old["sdist"],
                                          exclude=old["excluded"]),record["driver"])
            require(all(extract[k]==old["screen"][k] for k in ("counts","files","sites")) and
                    [h for h,x in extract["selected"]]==old["choices"],"changed selection")
            inputs.extend(["release",h,x] for h,x in extract["selected"])
            record["rescan"] = {k:extract[k] for k in ("peak_kib","python","isolation")}
    else:
        require(pid=="P21" and old["status"]=="no_inputs","release support")
    for order in ([0,1],[1,0]):
        with TemporaryDirectory(dir=folder) as dst, resources.slot(root):
            resources.ready(root,pid+"-receiver",heavy=True)
            work = Path(dst)
            code = sources(client.spec)
            for name,digest in record["clients"].items():
                pin(code[name].encode(),digest,name)
                (work/name).write_bytes(code[name].encode())
            task = dict(pid=pid,driver=record["driver"],clients=record["clients"],items=inputs,
                        options=client.spec["options"],order=order,wheels=[paths[k] for k in FRAMES[pid]],
                        pins=[record["wheels"][k] for k in FRAMES[pid]])
            start = utc()
            result = launch(work,task)
            result.update(started=start,ended=utc())
            record["runs"].append(result)


def collect(path,cache):
    from application_replay import include
    require(sys.version_info[:2]==(3,11) and sys.platform=="darwin" and sys.flags.isolated and
            sys.flags.no_site and not path.exists(),"need macOS, CPython 3.11 -ISB, new receipt")
    os.environ["PATH"] = "/usr/bin:/bin"
    with Source() as data, TemporaryDirectory(prefix="xq6eu-consumers-") as w:
        include(data,("run_clients.py","panel.py","compat.py","isolated.py","resources.py",
                      "packages.json","../github_sample/maccontrol.py"))
        panel = clients(data)
        previous = {r["pid"]:r for r in map(decode,UPSTREAM.read_bytes().splitlines())}
        sys.path.insert(0,str(ROOT))
        from paper.caller_study.revision.intent import resources, run_clients
        run_clients.verify()
        root = Path(w)
        run_clients.child(root,dict(pid="preflight",wheels=[]))
        resources.ready(root,"consumer-artifacts",heavy=True)
        paths,archives = artifacts(data,root,cache)
        print("Verified four wheel identities and two pinned source archives",flush=True)
        with path.open("xb") as out:
            for pid in FRAMES:
                old = previous[pid]
                r = dict(identity(data,panel[pid],old),started=utc(),runs=[],status="incomplete")
                try:
                    with TemporaryDirectory(dir=root) as folder:
                        project(data,panel[pid],old,paths,archives,folder,root,r)
                    r["status"] = "complete"
                except (ValueError,RuntimeError,OSError,subprocess.SubprocessError) as exc:
                    r["issue"] = type(exc).__name__
                    print(pid,"issue",type(exc).__name__,str(exc)[:100],flush=True)
                finally:
                    r["ended"] = utc()
                    measures = list(map(decode,(root/"health.jsonl").read_bytes().splitlines()))
                    r["minimum_free_mib_so_far"] = min(x["free_mib"] for x in measures)
                    r["waits_so_far"] = sum(not x["ok"] for x in measures)
                    out.write(wire(r)+b"\n")
                    out.flush()
                    os.fsync(out.fileno())
                    print(pid,r["status"],[len(x["rows"]) for x in r["runs"]],flush=True)
    require(all(decode(x)["status"]=="complete" for x in path.read_bytes().splitlines()),"incomplete receipts")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--measure",type=Path,help="new unoccupied output path")
    group.add_argument("--child",action="store_true",help=argparse.SUPPRESS)
    parser.add_argument("--package-dir",type=Path,help="local pinned wheels and source archives")
    a = parser.parse_args()
    if a.child:
        child(decode(sys.stdin.buffer.read()))
    else:
        collect(a.measure,a.package_dir)
