"""Verify independent repeat receipts for readers and downstream clients.

Default operation is entirely offline. --measure is an optional network replay
from the full author checkout. Only signed-off-by-hash inputs go to the fixed
drivers. No inferred program or GitHub project code is imported. All external
library imports use the original macOS child sandbox. No weights or inference.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from history import checked_archive
from records import DEADLINE, HERE, PIDS, ROOT, SRC, Source, decode, instant, pin, pretty, require, sha
from reexecute import utc

READ = ("P03", "P04", "P05", "P07", "P20")
RELEASES = ("0.27.2", "0.28.0")
FIXTURE = "https://raw.githubusercontent.com/celery/kombu/{}/t/unit/test_serialization.py"
CODEC = ("https://files.pythonhosted.org/packages/4d/f2/bfb55a6236ed8725a96b0aa3acbd0ec1"
         "7588e6a2c3b62a93eb513ed8783f/msgpack-1.1.2.tar.gz")
PUB = "PublicBodies"
TOML = "https://codeload.github.com/toml-lang/toml-test/zip/{}"


def include(data, files):
    for f in files:
        path = (ROOT / SRC / f).resolve()
        require(path.read_bytes() == data.raw(str(path.relative_to(ROOT))), "driver drift " + f)


def get(url, path, limit, expected=None):
    host = urlsplit(url)
    require(host.scheme == "https" and host.netloc in (
        "files.pythonhosted.org", "raw.githubusercontent.com", "codeload.github.com"), "unapproved host")
    b = subprocess.check_output(["/usr/bin/curl", "-q", "--proto", "=https", "--fail",
                                "--silent", "--show-error", "--max-filesize", str(limit),
                                "--max-time", "50", "--connect-timeout", "12", url],
                               timeout=60, env={"PATH":"/usr/bin:/bin"}, stdin=subprocess.DEVNULL)
    require(0 < len(b) <= limit, "download size")
    if expected:
        pin(b, expected, path.name)
    with path.open("xb") as f:
        f.write(b)


def catalog(data, public):
    files = ["httpx_wheels.json"] + ([] if public else ["kombu_wheels.json", "packages.json"])
    needs = {"tomli-w", "tomlkit", "json5", "html5lib", "hjson", "six", "webencodings"}
    items = {}
    for name in files:
        for v in data.obj(SRC + name):
            if name == "packages.json" and v["package"] not in needs:
                continue
            key = v["filename"]
            require(key not in items and key == Path(urlsplit(v["url"]).path).name
                    and key.endswith(".whl") and 0 < v["size"] < 2**21, "artifact roster")
            items[key] = v
    require(len(items) == (9 if public else 21), "package count")
    return items


def paths(public):
    if not public:
        for p in READ:
            yield "Readback/" + p + ".json"
        yield "Readback/readback.csv"
        yield "TOML/index.json"
        for name in ("run0", "run1"):
            yield "TOML/" + name + ".json"
        for name in ("forward", "reverse"):
            yield "Kombu/" + name + ".json"
    else:
        yield PUB + "/expected.csv"
    for release in RELEASES:
        for i in (0, 1):
            yield f"{PUB if public else 'HTTPX'}/{release}-{i}.json"


def projected(name, raw):
    # Keep mapping insertion order, types, versions, modes, row order and values.
    # Only the two wall clocks and the regenerable zip packaging are separate.
    if name.endswith(".csv") or name.endswith("index.json") or name.startswith("Readback/"):
        return sha(raw)
    obj = decode(raw)
    require(instant(obj.pop("start")) <= instant(obj.pop("end")), "receipt order")
    if name.startswith("TOML/"):
        obj.pop("source_zip")
    return sha(json.dumps(obj, ensure_ascii=True, separators=(",", ":"), allow_nan=False).encode())


def applications(data, root):
    from paper.caller_study.revision.intent import (
        httpx_demo, kombu_replay, panel, parse_again, resources, toml_fixtures)
    original = root/"original"
    original.mkdir()
    for pid in PIDS:
        (original/(pid+".json")).write_bytes(data.raw("Statistics/Receipts/"+pid+".json"))
    panel.files(root/"clients")
    parse_again.analyze(root, original, root/"Readback")
    get(TOML.format(toml_fixtures.PIN), root/"source.zip", 6*1024**2)
    # Pin all 262 JSON entries and their value indices before running the writers.
    index, _ = toml_fixtures.gather(root/"source.zip")
    require(toml_fixtures.encoded(index) == data.raw("Statistics/TOML/index.json"), "changed fixture")
    with resources.slot(root):
        resources.ready(root, "p03-fixtures")
        toml_fixtures.collect(root/"source.zip", root/"wheels", root/"TOML")
    get(FIXTURE.format(kombu_replay.REVISION), root/"upstream.txt", 524288, kombu_replay.TEST_HASH)
    get(CODEC, root/"msgpack-1.1.2.tar.gz", 173581, kombu_replay.MSGPACK_HASH)
    for reverse in (False, True):
        with resources.slot(root):
            resources.ready(root, "kombu")
            kombu_replay.run(root, root/"Kombu", reverse)
        for version in RELEASES:
            with resources.slot(root):
                resources.ready(root, version)
                httpx_demo.run(root/"wheels", root/"HTTPX", version, reverse)
    return dict(source_zip=sha((root/"source.zip").read_bytes()))


def public_inputs(data, root):
    from paper.caller_study.revision.intent import public_inputs as inputs, public_httpx, resources
    fixed = data.obj("Statistics/PublicBodies/sources.json")
    folder, work, output = root/"s9", root/"literals", root/PUB
    folder.mkdir()
    with checked_archive(9) as s9:
        for name in ("inventory.csv", "A_fixtures.csv", "B_fixtures.csv", "sites.csv"):
            body = s9.read("results/" + name)
            pin(body, fixed["s9"][name], name)
            (folder/name).write_bytes(body)
    # Standard 6 s guard between the fixed public source checks. All literals
    # stay in the temporary directory and are never treated as Python code.
    inputs.collect(folder, work, guard=root)
    public_httpx.fingerprint(folder, work, output)
    recovered = decode((output/"sources.json").read_bytes())
    require((output/"expected.csv").read_bytes() == data.raw("Statistics/PublicBodies/expected.csv"),
            "incomplete or different public inputs")
    for version in RELEASES:
        for reverse in (False, True):
            with resources.slot(root):
                resources.ready(root, "wsgi-public")
                public_httpx.run(root/"wheels", work, output, version, reverse)
    return dict(sources=recovered)


def measure(data, public):
    require(sys.version_info[:2] == (3, 11) and sys.platform == "darwin"
            and sys.flags.isolated and sys.flags.no_site, "use macOS CPython 3.11 -ISB")
    os.environ["PATH"] = "/usr/bin:/bin"
    include(data, ("isolated.py", "run_clients.py", "compat.py", "resources.py",
                   "../github_sample/maccontrol.py", "panel.py", "stats.py", "httpx_demo.py",
                   "public_httpx.py", "public_inputs.py", "kombu_replay.py", "parse_again.py",
                   "toml_fixtures.py", "packages.json", "httpx_wheels.json", "kombu_wheels.json"))
    sys.path.insert(0, str(ROOT))
    from paper.caller_study.revision.intent import resources, run_clients
    run_clients.verify()
    start = utc()
    with tempfile.TemporaryDirectory(prefix="xq6eu-consumer-") as w:
        root = Path(w)
        run_clients.child(root, dict(pid="preflight", wheels=[]))
        items = catalog(data, public)
        (root/"wheels").mkdir()
        resources.ready(root, "artifacts")
        for name, v in items.items():
            get(v["url"], root/"wheels"/name, v["size"], v["sha256"])
            run_clients.wheel(root/"wheels", v)
        fields = (public_inputs if public else applications)(data, root)
        got = {p: projected(p, (root/p).read_bytes()) for p in paths(public)}
        health = list(map(decode, (root/"health.jsonl").read_bytes().splitlines()))
        return dict(start=start, end=utc(), python=sys.version.split()[0], evidence=got,
                    waits=sum(1 for e in health if not e["ok"]), free_mib=min(e["free_mib"] for e in health),
                    peak_child_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss//1024,
                    wheels={k: v["sha256"] for k, v in items.items()}, **fields)


def verify(data, record, public):
    require(instant(DEADLINE) < instant(record["start"]) <= instant(record["end"])
            and record["python"].startswith("3.11.") and record["free_mib"] >= 6144, "audit session")
    require(record["wheels"] == {k: v["sha256"] for k,v in catalog(data,public).items()}, "wheels")
    hashes = {k:projected(k, data.raw("Statistics/"+k)) for k in paths(public)}
    require(record["evidence"] == hashes, "receipt mismatch " + str(
        [k for k in hashes if hashes[k] != record["evidence"].get(k)]))
    if public:
        baseline = data.obj("Statistics/PublicBodies/sources.json")
        current = record["sources"]
        require(baseline["s9"] == current["s9"] and baseline["receipts"].keys() ==
                current["receipts"].keys() and len(current["receipts"]) == 249, "source coverage")
        for h, attempts in current["receipts"].items():
            require(all(instant(record["start"]).replace(microsecond=0) <= instant(row[0])
                        <= instant(record["end"]) for row in attempts)
                    and sum(t[-1] for t in attempts) == 1 and attempts[-1][-1] is True
                    and attempts[-1][2:] == baseline["receipts"][h][-1][2:], "source mismatch " + h)
        print("Matched 249 source hashes and public WSGI checks")
    else:
        require(record["source_zip"] == data.obj("Statistics/TOML/run0.json")["source_zip"],
                "TOML transfer changed. Compare index separately.")
        print("Matched five readers, TOML corpus, Kombu and HTTPX checks")
    print("Verified", len(hashes), "projections and", len(record["wheels"]), "wheel digests")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--measure", action="store_true", help="repeat the optional retrieval and execution")
    p.add_argument("--public", action="store_true", help="separate 249 source checks and WSGI replay")
    p.add_argument("--evidence", type=Path)
    args = p.parse_args()
    path = args.evidence or HERE/"evidence"/("public_replay.json" if args.public else "application_replay.json")
    with Source() as data:
        if args.measure:
            require(args.evidence is not None and not path.exists(), "use a new --evidence path")
            record = measure(data, args.public)
            with path.open("xb") as out:
                out.write(pretty(record))
        verify(data, decode(path.read_bytes()), args.public)


if __name__ == "__main__":
    main()
