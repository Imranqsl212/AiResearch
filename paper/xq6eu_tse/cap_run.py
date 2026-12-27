"""Measure the previously capped arguments in a separate, optional Mac run.

Use the original bounded parser and offline isolated worker without changing
either. No test program, package installer or inference service is used.
"""
from __future__ import annotations

import argparse
from email.parser import BytesParser
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from application_replay import get, include
from design import sources
from records import (HERE, PANEL, PIDS, ROOT, SRC, Source, decode, file_hash, pin,
                     require, sha, wire)
from reexecute import utc
from upstream import PACKETS, REQUIRED_DRIVERS, launch, pins
from upstream_extract import CAP
from upstream_verify import metadata


def batches(records):
    """Build the complete queue from the prior census, before seeing any new output."""
    require([r["pid"] for r in records]==list(PIDS) and CAP==32, "source census")
    for record in records:
        pid=record["pid"]
        require(record["status"] in ("no_inputs","measured"), "prior screening incomplete")
        keys=sorted(record["screen"]["sites"])
        require(record["choices"]==keys[:CAP], "previous selection")
        for start in range(CAP,len(keys),CAP):
            yield pid,start,keys[start:start+CAP]


def verified_wheel(root, item, driver):
    url=urlsplit(item["url"])
    name=item["filename"]
    require(url.netloc=="files.pythonhosted.org" and name==Path(url.path).name
            and name.endswith("-none-any.whl") and item["size"]<2**20, "wheel pin")
    path=root/name
    get(item["url"],path,item["size"],item["sha256"])
    entry=driver.wheel(root,item)
    with ZipFile(path) as z:
        meta,=[e for e in z.infolist() if e.filename.endswith(".dist-info/METADATA")]
        require(meta.file_size<1_000_000,"metadata size")
        msg=BytesParser().parsebytes(z.read(meta))
        require((msg["Name"].lower(),msg["Version"])==(item["package"],item["version"]),
                "distribution metadata")
    return entry


def scan_queue(root, folder, prev, start, driver, resources):
    pid=prev["pid"]
    sites=prev["screen"]["sites"]
    keys=sorted(sites)
    excluded=sorted(prev["excluded"]+keys[:start])
    with resources.slot(root):
        resources.ready(root,pid+"-tail-scan",heavy=True)
        report=launch(folder,dict(op="scan",pid=pid,sdist=prev["sdist"],exclude=excluded), driver)
    given=report.pop("selected")
    expected={k:sites[k] for k in keys[start:]}
    counts=dict(prev["screen"]["counts"])
    counts["overlap"]+=sum(len(sites[k]) for k in keys[:start])
    require(report["counts"]==counts and report["sites"]==expected
            and report["files"]==prev["screen"]["files"],"static census changed")
    require([k for k,_ in given]==keys[start:start+CAP],"tail ordering")
    info=dict(excluded=sha(wire(excluded)),counts=counts,sites=sha(wire(expected)),
              files=sha(wire(report["files"])),
              **{k:report[k] for k in ("pid","python","isolation","peak_kib")})
    return info,given


def execute(root, prev, selected, client, driver, wheel, resources, receipt):
    for rev in (0,1):
        with TemporaryDirectory(dir=root) as td, resources.slot(root):
            cwd=Path(td)
            for name,code in sources(client).items():
                if name=="split.json":
                    continue
                pin(code.encode(),prev["clients"][name],name)
                (cwd/name).write_text(code,encoding="utf8")
            job=dict(op="run",pid=prev["pid"],selected=selected,reverse=rev,
                     clients=prev["clients"],wheels=[wheel],options=client["options"])
            resources.ready(root,prev["pid"]+"-tail-order-"+str(rev),heavy=True)
            result=launch(cwd,job,driver)
            receipt["runs"].append(result)
            require([row[0] for row in result["rows"]]==receipt["choices"][::1-2*rev],
                    "execution order")


def collect(data, path):
    require(sys.platform=="darwin" and sys.version_info[:2]==(3,11)
            and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "requires an isolated Mac CPython 3.11 process with -ISB")
    include(data,REQUIRED_DRIVERS)
    sys.path.insert(0,str(ROOT))
    from paper.caller_study.revision.intent import run_clients, resources
    catalog=run_clients.verify()
    panel=data.obj(PANEL)
    records=[decode(line) for line in PACKETS.read_bytes().splitlines()]
    prior={r["pid"]:r for r in records}
    roster=pins(data)
    queue=list(batches(records))
    require([(p,i,len(k)) for p,i,k in queue]==[
        ("P10",32,14),("P17",32,32),("P17",64,14),("P29",32,1)], "planned complement")
    seals=metadata(data)
    seals.update(census=file_hash(PACKETS),note=file_hash(HERE/"CAP_PLAN.md"),
                 supplement=file_hash(Path(__file__).resolve()))
    require(all(all(report[k]==seals[k] for k in metadata(data)) for report in records),
            "prior driver or census")
    with TemporaryDirectory(prefix="xq6eu-cap-") as td, path.open("xb") as stream:
        root=Path(td)
        run_clients.child(root,dict(pid="preflight",wheels=[]))
        for pid,start,keys in queue:
            before=utc()
            prev=prior[pid]
            client=panel[pid]
            item=catalog[client["package"]]
            release=roster[pid]
            require(prev["wheels"]=={item["package"]:item["sha256"]}
                    and prev["sdist"]==release["sha256"] and not run_clients.DEPS.get(pid),
                    "single-wheel frame")
            record=dict(pid=pid,start_index=start,started=before,seals=seals,
                        choices=keys,sdist=prev["sdist"],wheels=prev["wheels"],
                        clients=prev["clients"],runs=[],status="pending")
            try:
                resources.ready(root,pid+"-tail-inputs",pause=1)
                folder=root/pid
                if not folder.exists():
                    folder.mkdir()
                    target=folder/"source.tar.gz"
                    get(release["source"],target,release["size"],prev["sdist"])
                    require(target.stat().st_size==release["size"],"sdist size")
                    wheel=verified_wheel(folder,item,run_clients)
                else:
                    wheel=run_clients.wheel(folder,item)
                record["scan"],selected=scan_queue(root,folder,prev,start,seals["driver"],resources)
                execute(root,prev,selected,client,seals["driver"],wheel,resources,record)
                record["status"]="measured"
            except Exception as e:
                record.update(status="failed",exception=type(e).__name__)
                raise
            finally:
                health=root/"health.jsonl"
                readings=[decode(l) for l in health.read_bytes().splitlines()] if health.exists() else []
                record.update(finished=utc(),holds=sum(not r["ok"] for r in readings),
                              gates=[{k:v[k] for k in ("label","pressure","cpu","mem_pct","free_mib",
                                     "reclaimable_kib","swap_delta","peak_kib")}
                                     for v in readings if v["ok"]])
                stream.write(wire(record)+b"\n")
                stream.flush()
                health.unlink(missing_ok=True)
                print(pid,start,len(keys),record["status"],len(record["runs"]),flush=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--measure",type=Path,required=True,help="new receipt path outside the original data")
    with Source() as src:
        collect(src,ap.parse_args().measure)
