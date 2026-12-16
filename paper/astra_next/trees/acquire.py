"""Fetch exact upstream source revisions into an external cache only when requested."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import urllib.request
import shutil

HERE = Path(__file__).resolve().parent
INDEX = HERE/"tree_index.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(cache, repo, info, download=False):
    rev = info["revision"]
    if not re.fullmatch(r"[A-Za-z0-9._-]+/[A-Za-z0-9._-]+", repo) or not re.fullmatch("[a-f0-9]{40}", rev):
        raise ValueError("unrecognized revision")
    url = f"https://codeload.github.com/{repo}/tar.gz/{rev}"
    tar = cache/(rev+".tar.gz")
    if not tar.exists() and download:
        with urllib.request.urlopen(url,timeout=90) as r:
            data = r.read(64*1024**2)
        if len(data) == 64*1024**2:
            raise ValueError("unexpected archive size")
        with tar.open("xb") as out:
            out.write(data)
    paths = {}
    content = {}
    total = 0
    with tarfile.open(tar,mode="r:gz") as archive:
        for m in archive:
            if not m.isfile():
                continue
            path = PurePosixPath(m.name)
            if path.is_absolute() or ".." in path.parts or not path.parts[0].endswith("-"+rev):
                raise ValueError("unexpected archive prefix")
            total += m.size
            if len(path.parts)<2 or m.size > 32*1024**2 or total > 256*1024**2:
                raise ValueError("unexpected source size")
            name = "/".join(path.parts[1:])
            if name in paths:
                raise ValueError("duplicate archive member")
            body = archive.extractfile(m).read()
            paths[name] = sha(body)
            if name.endswith(".py") or name==info["license_path"]:
                content[name] = body
    if paths[info["path"]] != info["module_sha256"] or paths[info["license_path"]] != info["license_sha256"]:
        raise ValueError("wrong revision or license")
    return paths, content


def audit(cache, download=False):
    sources = json.loads((HERE.parent/"upstream/provenance.json").read_bytes())
    result = {}
    for uid, task in sources.items():
        for i, info in enumerate(task["sources"]):
            paths, code = read(cache, task["repository"], info, download)
            folder = PurePosixPath(info["path"]).parent
            siblings = [f for f in sorted(paths) if PurePosixPath(f).parent == folder and f.endswith(".py")]
            files = [f for f in paths if f.endswith(".py")]
            tests = [f for f in files if any(t.startswith("test") for t in f.split("/"))]
            print(uid, i, len(paths), len(files), len(tests), flush=True)
            result[f"{uid}-{i}"] = dict(repo=task["repository"],commit=info["revision"],
                all_files=len(paths), python_files=len(files), test_paths=len(tests),
                path=info["path"], module_sha256=paths[info["path"]], license_sha256=paths[info["license_path"]],
                folder=str(folder), siblings=siblings,
                tree_sha256=sha("".join(f"{paths[f]}  {f}\n" for f in sorted(paths)).encode()))
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("cache",type=Path)
    p.add_argument("--download",action="store_true")
    p.add_argument("--record",action="store_true")
    args = p.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    result = audit(args.cache,args.download)
    if args.record:
        with INDEX.open("x") as file:
            file.write(json.dumps(result,indent=2)+"\n")
    if result != json.loads(INDEX.read_bytes()):
        raise ValueError("tree mismatch")


if __name__ == "__main__":
    main()
