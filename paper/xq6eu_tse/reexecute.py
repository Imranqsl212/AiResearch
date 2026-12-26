"""Optional, post-window technical reproduction of the locked Python calls.

Run only from an author checkout on macOS, with CPython 3.11. No model requests.
The only downloads are 36 hash-pinned wheels from files.pythonhosted.org.
Every package import is in the original read-only sandbox. No pip installation.
"""
import argparse
from datetime import datetime, timezone
from email.parser import BytesParser
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import PIDS, ROOT, SRC, Source, pin, pretty, require, sha


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def wheels(src, folder, cached):
    specs = src.obj(SRC + "packages.json")
    require(len(specs) == 36 and sum(p["size"] for p in specs) < 4_000_000, "wheel panel")
    folder.mkdir()
    for spec in specs:
        name = spec["filename"]
        url = urlsplit(spec["url"])
        require(url.scheme == "https" and url.netloc == "files.pythonhosted.org" and
                name == Path(url.path).name and name.endswith(".whl"), "unrecognized source")
        path = folder / name
        if cached:
            raw = (cached / name).read_bytes()
        else:
            raw = subprocess.check_output(["/usr/bin/curl", "-q", "--fail", "--silent",
                                           "--show-error", "--proto", "=https", "--max-time", "40",
                                           "--max-filesize", str(spec["size"]), "--retry", "2",
                                           spec["url"]])
        require(len(raw) == spec["size"], name + " size")
        pin(raw, spec["sha256"], name)
        path.write_bytes(raw)
        with ZipFile(path) as archive:
            metas = [p for p in archive.namelist() if p.endswith(".dist-info/METADATA")]
            require(len(metas) == 1, "wheel metadata")
            message = BytesParser().parsebytes(archive.read(metas[0]))
            norm = lambda s: re.sub("[-_.]+", "-", s.lower())
            require(norm(message["Name"]) == norm(spec["package"]) and
                    message["Version"] == spec["version"], "wheel version " + name)
    return {p["package"]: p for p in specs}


def run(archive, cached):
    require(sys.platform == "darwin" and sys.version_info[:2] == (3, 11) and
            sys.flags.isolated and sys.flags.no_site, "requires macOS and python3.11 -ISB")
    for k in ["resources.py", "run_clients.py", "panel.py", "isolated.py", "compat.py",
              "../github_sample/maccontrol.py"]:
        p = (ROOT / SRC / k).resolve()
        require(archive.raw(str(p.relative_to(ROOT))) == p.read_bytes(), "driver drift " + k)
    sys.path.insert(0, str(ROOT))
    from paper.caller_study.revision.intent import run_clients as driver
    from paper.caller_study.revision.intent import resources
    from paper.caller_study.revision.intent.panel import files, cases, canonical
    driver.verify()
    records = []
    start = utc()
    with tempfile.TemporaryDirectory(prefix="xq6eu-calls-") as w:
        work = Path(w)
        pre = driver.child(work, dict(pid="preflight", wheels=[]))
        require(pre["isolation"] == "read-only-v1", "no sandbox")
        resources.ready(work, "before-fetch")
        catalog = wheels(archive, work / "wheels", cached)
        for item in catalog.values():
            driver.wheel(work / "wheels", item)
        print("Verified", len(catalog), "wheel digests, sizes, names and versions.", flush=True)
        files(work / "clients")
        for pid, client in cases().items():
            directory = work / "clients" / pid
            expected = archive.obj(f"Statistics/Receipts/{pid}.json")
            for filename, digest in expected["client_files"].items():
                pin((directory / filename).read_bytes(), digest, pid + filename)
            names = [client.package, *driver.DEPS.get(pid, [])]
            packages = [driver.wheel(work / "wheels", catalog[k]) for k in names]
            for order, permutation in enumerate(([0, 1], [1, 0])):
                with resources.slot(work):
                    resources.ready(work, pid + "-" + str(order))
                    before = utc()
                    result = driver.child(directory, dict(pid=pid, wheels=packages, options=client.options,
                                                          exceptions=client.exceptions, order=permutation))
                    after = utc()
                require(result["peak_kib"] < 120 * 1024 and result["pid"] == pid, "resource or identity")
                original = archive.obj(f"Inputs/Executions/{pid}-{order}.json")
                require(canonical(original["calls"]) == canonical(result["calls"]), "changed calls " + pid)
                trace = sha(canonical(result["calls"]).encode())
                require(trace == expected["trace"], "trace mismatch " + pid)
                records.append(dict(pid=pid, order=permutation, started=before, ended=after,
                                    trace=trace, driver=original["driver"], peak_kib=result["peak_kib"],
                                    packages=names, interpreter=result["interpreter"],
                                    isolation=result["isolation"], calls=4*len(result["calls"])))
            print(pid, client.package, catalog[client.package]["version"], trace[:16], "both orders match",
                  flush=True)
        require(len(records) == 2 * len(PIDS), "panel size")
        status = [json.loads(x) for x in (work / "health.jsonl").read_bytes().splitlines()]
    return dict(started=start, ended=utc(), purpose="post-window execution check only",
                minimum_free_mib=min(x["free_mib"] for x in status), waits=sum(not x["ok"] for x in status),
                wheels=len(catalog), results=records)


def verify(src, data):
    from records import instant, DEADLINE
    by_id = {x["project"]: x for x in src.csv("Statistics/Panel/reuse.csv")}
    require(data["wheels"] == len(src.obj(SRC+"packages.json")) and
            instant(data["started"]) > instant(DEADLINE), "non-original run")
    prev = instant(data["started"])
    for i, record in enumerate(data["results"]):
        pid = PIDS[i // 2]
        orig = src.obj("Statistics/Receipts/" + pid + ".json")
        deps = by_id[pid]
        require(prev <= instant(record["started"]) <= instant(record["ended"]) <= instant(data["ended"]),
                "replication time")
        prev = instant(record["ended"])
        require(record["pid"] == pid and record["order"] == [i % 2, 1-i % 2]
                and record["calls"] == 40 and record["isolation"] == orig["isolation"]
                and record["trace"] == orig["trace"] and record["driver"] == orig["driver"]
                and record["packages"][0] == deps["target"] and
                sorted(record["packages"][1:]) == sorted(deps["support"].split()), "replay " + pid)
    require(len(data["results"]) == 60, "number of processes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheel-dir", type=Path, help="use local pinned wheels without network")
    parser.add_argument("--out", type=Path, required=True, help="new JSON only, outside original evidence")
    args = parser.parse_args()
    require(not args.out.exists(), "will not overwrite existing records")
    with Source() as src:
        evidence = run(src, args.wheel_dir)
        verify(src, evidence)
        with args.out.open("xb") as f:
            f.write(pretty(evidence))
        print("2,400 matches. Temporary packages, clients and scratch data removed.")
