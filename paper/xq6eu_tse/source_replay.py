"""Optional new check of 14 S5 releases, six reference blobs and the fixed 12 S9 audit targets.

Network is opt-in. Requests are serial, public, size-bounded HTTPS GETs. No
repository files are installed, unpacked on disk, executed or retained.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import resource
import subprocess
import sys
import tempfile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from history import checked_archive, rows
from records import HERE, ROOT, decode, file_hash, instant, pin, render, require, sha, tabulate, wire

REV = "paper/caller_study/revision/"


def inventory(*, drivers=False):
    targets = []
    with checked_archive(5) as a, checked_archive(9) as b:
        for name in ("external", "crosscheck", "fetch_sources", "case") if drivers else ():
            src = "extension/" + name + ".py"
            require(a.read("S5/"+src) == (ROOT / REV / src).read_bytes(), "S5 extractor")
        for name in ("extract", "literal_calls", "links") if drivers else ():
            src = REV + "github_sample/" + name + ".py"
            require(b.read(src) == (ROOT / src).read_bytes(), "S9 extractor")
        for row in rows(a, "S5/Statistics/external/inventory.csv"):
            targets.append(dict(panel="S5", **row))
        for row in rows(a, "S5/Statistics/case/sources.csv"):
            targets.append(dict(panel="blob", **row))
        data = {r["repo_id"]: r for r in rows(b, "results/inventory.csv")}
        for row in rows(b, "results/audit_targets.csv"):
            orig = data[row["repo_id"]]
            require(orig["repo"] == row["repo"] and orig["commit"] == row["commit"]
                    and orig["facts_sha256"] == row["expected"], "S9 target")
            targets.append(dict(panel="S9", archive_sha256=orig["archive_sha256"], **row))
    require(len(targets) == 32, "unexpected number of targets")
    return targets


def url(item, tag=False):
    repo = item["repo"]
    require(re.fullmatch(r"[\w.-]+/[\w.-]+", repo), "project")
    if tag:
        require(item["panel"] == "S5" and re.fullmatch(r"v?[0-9.]+", item["tag"]), "release")
        return "https://codeload.github.com/{repo}/tar.gz/refs/tags/{tag}".format(**item)
    if item["panel"] == "blob":
        return "https://raw.githubusercontent.com/{repo}/{ref}/{path}".format(**item)
    require(re.fullmatch("[a-f0-9]{40}", item["commit"]), "commit")
    return "https://codeload.github.com/{repo}/tar.gz/{commit}".format(**item)


def identity(item):
    return {k: item[k] for k in ("panel", "repo", "commit", "name", "blob") if k in item}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def check(raw, item):
    """Worker for static extraction only. The parent controls the input path."""
    sys.path.insert(0, str(ROOT))
    from paper.caller_study.revision.extension import crosscheck, external
    from paper.caller_study.revision.github_sample import extract
    resource.setrlimit(resource.RLIMIT_CPU, (240, 240))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    import ctypes
    # Analysis reads the temporary input and Python standard library. No network or writes.
    roots = {Path.cwd().resolve(), Path(sys.base_prefix).resolve(), Path(sys.prefix).resolve(),
             Path("/System/Library"), Path("/usr/lib"), Path("/usr/share/zoneinfo")}
    require(Path("/") not in roots and raw.resolve().parent == Path.cwd().resolve(), "working root")
    sandbox = "(version 1)(deny default)(allow file-read-metadata)(allow file-read* "
    sandbox += "".join("(subpath "+json.dumps(str(p))+")" for p in roots)
    sandbox += '(literal "/dev/null")(literal "/dev/random")(literal "/dev/urandom"))'
    msg = ctypes.c_char_p()
    require(ctypes.CDLL("/usr/lib/libsandbox.dylib").sandbox_init(sandbox.encode(), 0,
            ctypes.byref(msg)) == 0, "no read-only sandbox")
    if item["panel"] == "S5":
        record, data, _ = external.extract(raw, item["repo"], item["tag"])
        for k, v in record.items():
            if k != "archive_sha256":
                require(item[k] == str(v), "S5 source changed " + k)
        first = {k: sorted(map(sha, group)) for k, group in data.items()}
        second = crosscheck.scan(raw, item["repo"])
        require(first == second, "independent S5 fixture enumeration")
        result = dict(source=record["sources_sha256"], fixtures=first)
    else:
        data = extract.extract(raw)
        require(item["commit"] == data["commit"], "S9 commit mismatch")
        pin(extract.serialize(data), item["expected"], "S9 facts")
        result = dict(facts=item["expected"])
    result["peak_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024
    print(wire(result).decode())


def fetch(item, file, tag=False):
    limit = 512*1024 if item["panel"] == "blob" else 32*1024**2
    command = ["/usr/bin/curl", "-q", "--fail", "--silent", "--show-error", "--proto", "=https",
               "--connect-timeout", "15", "--max-time", "150", "--max-filesize", str(limit),
               "--output", str(file), "--write-out", "%{http_code}", url(item, tag)]
    res = subprocess.run(command, stdout=subprocess.PIPE, check=False, timeout=170,
                         stdin=subprocess.DEVNULL, env={"PATH": "/usr/bin:/bin"})
    if res.returncode or res.stdout != b"200":
        raise RuntimeError("transport failure for "+item["repo"]+" code="+str(res.returncode)+
                           " HTTP="+res.stdout.decode())
    require(0 < file.stat().st_size <= limit, "download size")
    return file_hash(file)


def measure(output, targets, tag=False):
    sys.path.insert(0, str(ROOT))
    from paper.caller_study.revision.intent import resources
    from paper.caller_study.revision.extension import case
    with tempfile.TemporaryDirectory(prefix="tse-source-") as temp:
        root = Path(temp)
        ctx = root / "blobs"
        ctx.mkdir()
        for i, t in enumerate(targets):
            dst = (ctx/(t["name"]+".txt")) if t["panel"] == "blob" else root/"source.tar.gz"
            resources.ready(root, "before-download", pause=2 if i else 0)
            record = dict(**identity(t), started=now())
            if tag:
                record["release_ref"] = t["tag"]
            record["transfer"] = fetch(t, dst, tag)
            record["bytes"] = dst.stat().st_size
            if t["panel"] == "blob":
                data = dst.read_bytes()
                actual = hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data, usedforsecurity=False).hexdigest()
                require(actual == t["blob"], "changed public blob")
            else:
                with resources.slot(root):
                    resources.ready(root, "source-parse", heavy=True)
                    cmd = [sys.executable, "-ISB", str(HERE/"source_replay.py"), "--scan", str(dst)]
                    fields = decode(subprocess.check_output(cmd, input=wire(t), cwd=root, timeout=480,
                                                            env={"PATH": "/usr/bin:/bin"}))
                    record.update(fields)
                dst.unlink()
                record["same_compression"] = record["transfer"] == t["archive_sha256"]
            record["finished"] = now()
            with output.open("ab") as out:
                out.write(wire(record)+b"\n")
            print(i+1, t["panel"], t["repo"], t.get("name", ""), "verified", flush=True)
        if tag:
            return
        case.analyze(ctx, root/"case")
        with checked_archive(5) as arc:
            for key in ("sources", "patch"):
                require(arc.read("S5/Statistics/case/"+key+".csv") == (root/"case"/(key+".csv")).read_bytes(),
                        "reference patches " + key)


def verify(path, targets, tag=False):
    data = list(map(decode, path.read_bytes().splitlines()))
    require(len(data) == len(targets), "incomplete source replay")
    with checked_archive(5) as arc:
        fixture = decode(arc.read("S5/Statistics/external/index.json"))
    for row, t in zip(data, targets, strict=True):
        require(all(row[k] == v for k, v in identity(t).items()) and
                (row.get("release_ref") == (t["tag"] if tag else None)) and
                0 < row["bytes"] <= (512*1024 if t["panel"] == "blob" else 32*1024**2) and
                instant(row["started"]) <= instant(row["finished"]) and
                re.fullmatch("[a-f0-9]{64}", row["transfer"]), "replay identity")
        if t["panel"] == "S5":
            require(row["source"] == t["sources_sha256"] and row["fixtures"] == fixture[t["repo"]], "S5 hashes")
        if t["panel"] == "S9":
            require(row["facts"] == t["expected"], "S9 facts")
        if t["panel"] != "blob":
            require(row["same_compression"] == (row["transfer"] == t["archive_sha256"]), "transport hash")
    changed = sum(not r.get("same_compression", True) for r in data)
    print("Source checks agree. Different archive SHA-256 values at transport level:", changed)
    return data


def comparison(targets, data, tagged):
    refs = {r["repo"]: r for r in tagged}
    require(len(refs) == 14, "unique release targets")
    for t, fresh in zip(targets, data, strict=True):
        other = refs.get(t["repo"]) if t["panel"] == "S5" else None
        if other:
            require(fresh["commit"] == other["commit"] and fresh["source"] == other["source"]
                    and fresh["fixtures"] == other["fixtures"], "release and commit content")
        kind = {"blob":"Git blob (SHA-1)", "S5":"included test sources (SHA-256)",
                "S9":"extraction facts (SHA-256)"}[t["panel"]]
        yield dict(panel=t["panel"], repository=t["repo"], fixed_revision=t.get("commit", t.get("ref")),
                   path=t.get("path", ""), original_archive_sha256=t.get("archive_sha256", ""),
                   fixed_download_sha256=fresh["transfer"], tag=t.get("tag", ""),
                   tag_download_sha256=other["transfer"] if other else "",
                   checked_identity=kind, matched=fresh.get("source", fresh.get("facts", fresh.get("blob"))))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="fresh network check, macOS only")
    parser.add_argument("--tags", action="store_true", help="check the S5 release tags separately")
    parser.add_argument("--evidence", type=Path, help="use a different evidence file")
    parser.add_argument("--write", action="store_true", help="refresh the offline comparison table")
    parser.add_argument("--scan", type=Path, help=argparse.SUPPRESS)
    a = parser.parse_args()
    if a.scan:
        check(a.scan, decode(sys.stdin.buffer.read()))
        return
    targets = inventory(drivers=a.fetch)
    releases = [t for t in targets if t["panel"] == "S5"]
    if a.tags:
        targets = releases
    primary = HERE/"evidence/source_replay.jsonl"
    secondary = HERE/"evidence/tag_replay.jsonl"
    path = a.evidence or (secondary if a.tags else primary)
    if a.fetch:
        require(sys.platform == "darwin" and sys.version_info[:2] == (3, 11) and sys.flags.isolated
                and sys.flags.no_site and a.evidence and not path.exists(), "use macOS, CPython 3.11 -ISB and a fresh path")
        measure(path, targets, a.tags)
    data = verify(path, targets, a.tags)
    if not a.tags and not a.evidence:
        tagged = verify(secondary, releases, tag=True)
        render(HERE/"results/transport.csv", tabulate(comparison(targets, data, tagged)), a.write)


if __name__ == "__main__":
    main()
