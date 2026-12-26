"""Separate post-window audit on literal arguments from the same PyPI releases.

Default is offline verification of the saved, content-free receipts. The optional
--measure fetches only public, hash-pinned PyPI files from the author checkout.
No installation, model call, GitHub search or execution of test modules occurs.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
from pathlib import Path
import platform
import resource
import runpy
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import sources
from records import HERE, PANEL, PIDS, ROOT, SRC, Source, decode, file_hash, pin, require, sha, wire
from reexecute import utc
import upstream_extract as scan


INVENTORY = HERE/"evidence/sdist.json"
PACKETS = HERE/"evidence/upstream.jsonl"
PLAN = HERE/"UPSTREAM_PLAN.md"
REQUIRED_DRIVERS = ("panel.py","run_clients.py","isolated.py","compat.py","resources.py","packages.json",
                    "../github_sample/maccontrol.py")


def pins(data, metadata=None):
    roster = decode(INVENTORY.read_bytes())
    require(tuple(roster)==PIDS and set(scan.TARGETS)==set(PIDS), "project frame")
    for pid, wheel in zip(PIDS, data.obj(SRC+"packages.json")[:30], strict=True):
        entry = roster[pid]
        url = urlsplit(entry["source"])
        require(all(entry[k]==wheel[k] for k in ("version","package","metadata"))
                and url.scheme=="https" and url.netloc=="files.pythonhosted.org"
                and url.path.endswith(".tar.gz") and 0 < entry["size"] <= 8*1024**2
                and len(bytes.fromhex(entry["sha256"]))==32, "source pin " + pid)
        if metadata:
            obj = decode((metadata / f"{entry['package']}-{entry['version']}.json").read_bytes())
            dist, = [x for x in obj["urls"] if x["packagetype"]=="sdist" and not x["yanked"]]
            whl, = [x for x in obj["urls"] if x["filename"]==wheel["filename"]]
            require(dist["size"]==entry["size"] and dist["url"]==entry["source"]
                    and dist["digests"]["sha256"]==entry["sha256"] and not whl["yanked"]
                    and whl["digests"]["sha256"]==wheel["sha256"] and whl["size"]==wheel["size"]
                    and obj["info"]["version"]==entry["version"]
                    and entry["upload"]==dist["upload_time_iso_8601"], "metadata " + pid)
    return roster


def observed(f, args, stable, pid):
    try:
        value = f(*copy.deepcopy(args))
    except Exception as exc:
        return ["raises",type(exc).__name__]
    if pid=="P15" and isinstance(value,str) and type(value).__name__=="FigletString":
        tag = ["FigletString", str(value)]
    else:
        tag = stable(value)
    return ["value",tag[0],sha(scan.encode(tag))]


def child(job):
    """Private entry point. Run in a sterile directory with vetted Python paths only."""
    require(sys.platform=="darwin" and sys.flags.isolated and sys.flags.no_site, "isolated interpreter")
    pid = job["pid"]
    driver = ROOT / SRC / "isolated.py"
    require(pid in PIDS and file_hash(driver)==job["driver"], "driver mismatch")
    core = runpy.run_path(str(driver))
    if job["op"]=="scan":
        flag = core["isolate"]([])
        require(file_hash(Path("source.tar.gz"))==job["sdist"], "source digest")
        report = scan.parse("source.tar.gz",pid,set(job["exclude"]))
    else:
        require(job["op"]=="run" and job["reverse"] in (0,1), "child operation")
        if pid=="P01":
            platform.system = lambda: "Darwin"
        paths = [Path(p).resolve(strict=True) for p in job["wheels"]]
        flag = core["isolate"](paths)
        for file,h in job["clients"].items():
            require(file_hash(Path(file))==h, "client pin")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            files = [runpy.run_path(f)["run"] for f in ("client0.py","client1.py","explicit.py")]
            rows = []
            order = [1,0] if job["reverse"] else [0,1]
            inputs = reversed(job["selected"]) if job["reverse"] else job["selected"]
            for h,x in inputs:
                require(h==sha(scan.encode(x)), "input hash")
                pair = [None,None]
                for option in order:
                    reference = observed(files[2], [x,job["options"][option]], core["stable"], pid)
                    candidate = observed(files[option], [x], core["stable"], pid)
                    pair[option] = [candidate,reference]
                rows.append([h,*pair])
        report = dict(order=order, rows=rows)
    report.update(isolation=flag, python=sys.version.split()[0], pid=pid,
                  peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
    sys.stdout.buffer.write(scan.encode(report))


def launch(cwd, job, driver):
    proc = subprocess.run([sys.executable, "-ISB", str(HERE/"upstream.py"), "--child"],
                          input=scan.encode(dict(job,driver=driver)), cwd=cwd,
                          capture_output=True, timeout=20,
                          env={"LANG":"C","LC_ALL":"C","TZ":"UTC","PATH":"/usr/bin:/bin"})
    if proc.returncode:
        # Never reproduce third-party text in the public audit files.
        err = proc.stderr.decode("utf8","replace").splitlines()
        name = err[-1].split(":",1)[0] if err else ""
        print("Child failed", job["pid"], job["op"], proc.returncode,
              name if name.isidentifier() else "unclassified", flush=True)
        raise RuntimeError("isolated process failed")
    require(len(proc.stdout)<=8*1024**2, "child report bound")
    result = decode(proc.stdout)
    require(result["pid"]==job["pid"] and result["isolation"]=="read-only-v1"
            and result["peak_kib"]<120*1024, "resource or isolation")
    return result


def package_directory(folder, wheel):
    # Match the pre-existing P23 adapter for package data looked up by path.
    destination = folder/"data"
    destination.mkdir()
    with ZipFile(wheel) as z:
        require(sum(x.file_size for x in z.infolist())<5_000_000, "P23 data size")
        for member in z.infolist():
            if not member.filename.startswith("pypinyin/") or member.is_dir():
                continue
            dest = destination/member.filename
            require(dest.resolve().is_relative_to(destination.resolve()), "P23 data path")
            dest.parent.mkdir(exist_ok=True,parents=True)
            with dest.open("xb") as f:
                f.write(z.read(member))
    return [str(destination.resolve())]


def one(pid, spec, pinrow, original, catalog, root, base, permitted):
    from application_replay import get
    from paper.caller_study.revision.intent import resources, run_clients
    record = dict(pid=pid, started=utc(), sdist=pinrow["sha256"], status="pending",
                  excluded=sorted(sha(scan.encode(x)) for x in spec["inputs"]), **base)
    target = root/"source.tar.gz"
    resources.ready(root,"source-"+pid,pause=1)
    try:
        get(pinrow["source"],target,pinrow["size"],record["sdist"])
        require(target.stat().st_size==pinrow["size"], "size")
    except (subprocess.SubprocessError, ValueError) as e:
        return dict(record, status="download_failure", failure=type(e).__name__)
    with resources.slot(root):
        resources.ready(root,"literal-scan-"+pid,heavy=True)
        try:
            screen = launch(root, dict(op="scan",pid=pid,sdist=record["sdist"],exclude=record["excluded"]),
                            record["driver"])
        except (subprocess.SubprocessError, ValueError, RuntimeError) as e:
            return dict(record, status="scan_failure", failure=type(e).__name__)
    target.unlink()
    selected = screen.pop("selected")
    record.update(screen=screen, choices=[k for k,x in selected], runs=[])
    require(record["choices"]==sorted(screen["sites"])[:scan.CAP], "deterministic order")
    if not selected:
        return dict(record, status="no_inputs")
    names = [spec["package"],*run_clients.DEPS.get(pid,[])]
    paths = [run_clients.wheel(catalog,permitted[k]) for k in names]
    record.update(wheels={k:permitted[k]["sha256"] for k in names})
    for rev in (0,1):
        with tempfile.TemporaryDirectory(prefix="case-",dir=root) as td, resources.slot(root):
            resources.ready(root,"release-execution-"+pid, heavy=True)
            work = Path(td)
            client_hashes = {}
            for file,code in sources(spec).items():
                if file=="split.json":
                    continue
                pin(code.encode(),original["client_files"][file],file)
                (work/file).write_text(code,encoding="utf8")
                client_hashes[file] = sha(code.encode())
            guarded = package_directory(work,paths[0]) if pid=="P23" else paths
            task = dict(pid=pid, op="run", selected=selected, reverse=rev, clients=client_hashes,
                        wheels=guarded, options=spec["options"])
            try:
                result = launch(work, task, record["driver"])
            except (subprocess.SubprocessError, ValueError, RuntimeError) as e:
                return dict(record, status="run_failure", failure=type(e).__name__)
            require([r[0] for r in result["rows"]]==record["choices"][::1-2*rev], "order")
            record["runs"].append(result)
            record["clients"] = client_hashes
    return dict(record, status="measured")


def collect(data, release, path):
    from application_replay import include
    from reexecute import wheels
    require(sys.platform=="darwin" and sys.version_info[:2]==(3,11)
            and sys.flags.isolated and sys.flags.no_site, "use macOS and python3.11 -ISB")
    include(data,REQUIRED_DRIVERS)
    sys.path.insert(0,str(ROOT))
    from paper.caller_study.revision.intent import resources, run_clients
    run_clients.verify()
    panel = data.obj(PANEL)
    base = dict(driver=data.digests[SRC+"isolated.py"], panel=data.digests[PANEL], plan=file_hash(PLAN),
                extractor=file_hash(HERE/"upstream_extract.py"), collector=file_hash(HERE/"upstream.py"))
    with tempfile.TemporaryDirectory(prefix="upstream-tse-") as td:
        root = Path(td)
        run_clients.child(root, dict(pid="preflight",wheels=[]))
        resources.ready(root,"upstream-wheels")
        catalog = wheels(data,root/"wheels",None)
        with path.open("xb") as stream:
            for pid in PIDS:
                original = data.obj("Statistics/Receipts/"+pid+".json")
                with tempfile.TemporaryDirectory(prefix=pid+"-",dir=root) as w:
                    result = one(pid,panel[pid],release[pid],original,root/"wheels",Path(w),base,catalog)
                    health = [decode(x) for x in (Path(w)/"health.jsonl").read_bytes().splitlines()]
                    result.update(finished=utc(), holds=sum(not v["ok"] for v in health),
                                  min_mib=min(v["free_mib"] for v in health))
                stream.write(wire(result)+b"\n")
                stream.flush()
                print(pid,release[pid]["package"],result["status"],len(result.get("choices",[])),flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--child",action="store_true",help=argparse.SUPPRESS)
    parser.add_argument("--measure",action="store_true",help="macOS technical reproduction only")
    parser.add_argument("--metadata",type=Path, help="optional original PyPI response directory")
    parser.add_argument("--evidence",type=Path)
    parser.add_argument("--write",action="store_true",help="regenerate derived summary tables")
    args = parser.parse_args()
    if args.child:
        child(decode(sys.stdin.buffer.read()))
        return
    with Source() as data:
        roster = pins(data,args.metadata)
        print("Matched 30 source archives to exact target releases",flush=True)
        if args.measure:
            require(args.evidence is not None and not args.evidence.exists(), "use a new --evidence path")
            collect(data,roster,args.evidence)
            return
        from upstream_verify import run
        run(data,roster,args.evidence or PACKETS,args.write)


if __name__=="__main__":
    main()
