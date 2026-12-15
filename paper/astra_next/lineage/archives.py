"""Recheck optional local release archives in memory. No code loading or downloads."""
import argparse
import base64
from collections import Counter, defaultdict
from hashlib import sha512
import json
from pathlib import Path
import re
import tarfile
from zipfile import ZipFile

from .verify import ROOT, PREVIOUS, read, require, sha, tasks


def python_sources(upstream, migrations):
    trees = {**read("trees/tree_index.json"), **read("migrations/snapshots.json")}
    notices = (ROOT / "distribution/NOTICES.md").read_bytes()
    hits, totals, hashes = defaultdict(set), Counter(), {}
    for uid, task, path, repo, entry, calls, notice, sources in tasks(read("lineage/history.json", PREVIOUS)):
        if not sources:
            continue
        for j, pin in enumerate(sources):
            revision, key = pin["revision"], f"{uid}-{j}"
            archive = (upstream if uid.startswith("U") else migrations) / (revision + ".tar.gz")
            prefix = repo.split("/")[-1] + "-" + revision + "/"
            files, content = {}, {}
            with tarfile.open(archive, "r:gz") as stream:
                for member in stream:
                    if not member.isfile():
                        continue
                    relative = member.name.removeprefix(prefix)
                    require(relative != member.name and relative not in files, "unexpected archive member")
                    data = stream.extractfile(member).read()
                    files[relative] = sha(data)
                    if relative in (pin["path"], pin["license_path"], "LICENSE"):
                        content[relative] = data
                    if relative.endswith(".py"):
                        totals["visits"] += 1
                        if data.strip():
                            hits[files[relative]].add(uid)
                        else:
                            totals["blank"] += 1
            aggregate = sha("".join(f"{value}  {name}\n" for name, value in sorted(files.items())))
            require(trees[key]["all_files"] == len(files) and trees[key]["tree_sha256"] == aggregate,
                    "whole archive mismatch " + key)
            require(files[pin["path"]] == pin["module_sha256"] and
                    files[pin["license_path"]] == pin["license_sha256"], "source mismatch " + key)
            lines = content[pin["path"]].splitlines(True)
            first, last = pin["lines"]
            require(sha(b"".join(lines[first-1:last])) == pin["function_sha256"], "body location " + key)
            local = (ROOT / notice).read_bytes()
            require(content[pin["license_path"]] == local + (b"\n" if uid == "M03" else b""),
                    "retained notice mismatch " + key)
            if uid == "U05":
                credit = b"".join(line.removeprefix(b"# ") for line in lines[13:16])
                require(credit in notices, "U05 supplemental notice")
            if uid == "M02":
                require(b"LICENSE.APACHE or LICENSE.BSD" in content["LICENSE"], "packaging license option")
            hashes[key] = dict(revision=revision, tree=aggregate, python=sum(n.endswith(".py") for n in files),
                               license=files[pin["license_path"]], module=files[pin["path"]])
    cross = {h: sorted(projects) for h, projects in hits.items() if len(projects) > 1}
    return dict(releases=hashes, **totals, unique_nonblank=len(hits), across_roots=cross)


def selected(name):
    return bool(re.search(r"(license|copying|notice)", name, re.I))


def javascript(cache):
    packages = read("cases/js/package-lock.json")["packages"]
    report = {}
    for package, version in packages[""]["dependencies"].items():
        meta = packages["node_modules/" + package]
        kind, encoded = meta["integrity"].split("-", 1)
        require(kind == "sha512", "npm integrity type")
        pin = base64.b64decode(encoded).hex()
        path = cache / "_cacache/content-v2/sha512" / pin[:2] / pin[2:4] / pin[4:]
        require(sha512(path.read_bytes()).hexdigest() == pin, "npm archive " + package)
        with tarfile.open(path, "r:gz") as stream:
            manifest = json.load(stream.extractfile("package/package.json"))
            require(manifest["name"] == package and manifest["version"] == version == meta["version"]
                    and manifest["license"] == meta["license"], "npm identity " + package)
            items = {m.name: sha(stream.extractfile(m).read()) for m in stream if m.isfile() and selected(m.name)}
            require(items, "no notice found in " + package)
            if package == "qs":
                code = stream.extractfile("package/lib/stringify.js").read()
                for option in (b"skipNulls", b"strictNullHandling"):
                    require(option + b": false" in code and (b"defaults." + option) in code,
                            "qs option defaults")
        report[package] = dict(version=version, license=meta["license"], notices=items, url=meta["resolved"])
    return report


def java(folder):
    releases = {}
    for url, pin in read("cases/go_java/jars.lock.json").items():
        jar = folder / url.split("/")[-1]
        require(sha(jar.read_bytes()) == pin, "JAR digest " + jar.name)
        with ZipFile(jar) as archive:
            names = [n for n in archive.namelist() if selected(n) and not n.endswith("/")]
            require(names and len(names) == len(set(names)), "JAR notices " + jar.name)
            releases[url] = {n: sha(archive.read(n)) for n in names}
    return releases


def go(path):
    pin = "fc3e42ad253316ca380b8c79650e5949a2070035240bcba14020400eef19d2b0"
    require(sha(path.read_bytes()) == pin, "Go toolchain archive")
    with tarfile.open(path, "r:gz") as stream:
        version = stream.extractfile("go/VERSION").read().splitlines()[0].decode()
        require(version == "go1.27.5", "Go release")
        return dict(archive=pin, release=version, license=sha(stream.extractfile("go/LICENSE").read()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python", type=Path, nargs=2, metavar=("U_DIR", "M_DIR"))
    parser.add_argument("--npm-cache", type=Path)
    parser.add_argument("--jars", type=Path)
    parser.add_argument("--go-archive", type=Path)
    parser.add_argument("--report", action="store_true")
    options = parser.parse_args()
    found = {}
    if options.python:
        found["python"] = python_sources(*options.python)
    if options.npm_cache:
        found["javascript"] = javascript(options.npm_cache)
    if options.jars:
        found["java"] = java(options.jars)
    if options.go_archive:
        found["go"] = go(options.go_archive)
    require(found, "provide at least one archive group")
    if options.report:
        print(json.dumps(found, sort_keys=True, indent=2))
    else:
        frozen = read("lineage/archives.json")
        for group, data in found.items():
            require(data == frozen[group], group + " receipts changed")
            print(group, "archives match")
