"""Pin source distributions without executing them. Opt in to requests."""
import argparse
from datetime import datetime
import gzip
import json
from pathlib import Path
import re
import time
from http.client import IncompleteRead
from urllib.parse import urlsplit

from ..record import check, create, digest, dump

HERE = Path(__file__).resolve().parent
PIN = HERE / "selection.json.gz"
LIMIT = 4 * 1024 * 1024
CUTOFFS = (2020, 2023, 2026)
FIELD = "application/vnd.pypi.simple.v1+json"


def normalize(s):
    return re.sub(r"[_.-]+", "-", s).lower()


def frame():
    rows = [x.split() for x in (HERE/"frame.tsv").read_text().splitlines()]
    check(len(rows) == 4 and all(len(row) == 25 for row in rows), "frame counts")
    names = [normalize(k) for row in rows for k in row[1:]]
    check(len(set(names)) == len(names) and all(
        re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", s) for s in names), "package names")
    return names


def verify_url(url, name):
    u = urlsplit(url)
    check(u.scheme == "https" and u.netloc == "files.pythonhosted.org"
          and u.path.startswith("/packages/") and u.path.endswith("/" + name)
          and not (u.query or u.fragment) and ".." not in u.path.split("/"), "archive URL")


def version(package, name):
    match = re.fullmatch(r"([\w.-]+)-(\d+(?:\.\d+)*)\.tar\.gz", name, re.ASCII)
    if match and normalize(match[1]) == package:
        return tuple(map(int, match[2].split(".")))


def choices(package, source):
    check(normalize(source["name"]) == package, "different index")
    files = []
    for f in source["files"]:
        name = f["filename"]
        v = version(package, name)
        if not v or f.get("yanked", False) is not False:
            continue
        stamp = f["upload-time"]
        check(stamp.endswith("Z"), "UTC")
        t = datetime.fromisoformat(stamp[:-1])
        if t.year >= CUTOFFS[-1]:
            continue
        item = dict(name=name, utc=stamp, size=f["size"], sha256=f["hashes"]["sha256"], url=f["url"])
        verify_url(item["url"], name)
        files.append((v, t, name, item))
    result = []
    for cutoff in CUTOFFS:
        valid = [x for x in files if x[1].year < cutoff]
        result.append(max(valid, key=lambda x: x[:3])[3] if valid else None)
    return result


def load():
    data = json.loads(gzip.decompress(PIN.read_bytes()))
    check(sorted(data) == sorted(frame()), "selection coverage")
    for package, series in data.items():
        check(len(series) == 3, "cutoffs")
        for year, x in zip(CUTOFFS, series):
            if x is not None:
                check(version(package, x["name"]) and int(x["utc"][:4]) < year
                      and x["size"] > 0 and re.fullmatch(r"[0-9a-f]{64}", x["sha256"]), "pin")
                verify_url(x["url"], x["name"])
    return data


def fetch(url, kind, cap):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent":"astra-release-comparison/1.0",
                                               "Accept":kind,
                                               "Accept-Encoding":"gzip" if kind==FIELD else "identity"})
    time.sleep(0.6)
    with urllib.request.urlopen(req, timeout=75) as stream:
        check(stream.url == url and stream.status == 200, "unexpected location")
        body = stream.read(cap + 1)
        check(len(body) <= cap, "download too large")
        if stream.headers.get("Content-Encoding","identity") == "gzip":
            from io import BytesIO
            with gzip.GzipFile(fileobj=BytesIO(body)) as data:
                body = data.read(cap+1)
            check(len(body) <= cap, "index too large")
        return body


def index(cache, online):
    out, missing = {}, []
    for k in frame():
        path = cache / (k + ".json")
        if online and not path.is_file():
            try:
                body = fetch(f"https://pypi.org/simple/{k}/", FIELD, 16*1024**2)
            except (OSError, IncompleteRead, EOFError) as err:
                print("Missing index", k, type(err).__name__, flush=True)
                missing.append(k)
                continue
            choices(k, json.loads(body))
            create(path, body)
            print("index", k, flush=True)
        out[k] = choices(k, json.loads(path.read_bytes()))
    check(not missing, "incomplete indexes, resume with same command "+str(missing))
    return out


def pinned_bytes(item, cache, online=False):
    verify_url(item["url"], item["name"])
    check(0 < item["size"] <= LIMIT and re.fullmatch("[a-f0-9]{64}", item["sha256"]), "file pin")
    path = cache / (item["sha256"] + ".tar.gz")
    if online and not path.exists():
        raw = fetch(item["url"], "*/*", item["size"])
        check(len(raw) == item["size"] and digest(raw) == item["sha256"], "unexpected file")
        create(path, raw)
    raw = path.read_bytes()
    check(len(raw) == item["size"] and digest(raw) == item["sha256"], "cache integrity")
    return raw


def status(x):
    return "absent" if x is None else ("too_large" if x["size"] > LIMIT else "available")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cache", type=Path)
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--index", action="store_true", help="select versions from project indexes")
    ap.add_argument("--write", action="store_true", help="record the first local selection only")
    args = ap.parse_args()
    if args.download:
        args.cache.mkdir(parents=True, exist_ok=True)
    check(not args.write or args.index, "write only at index selection")
    if args.index:
        data = index(args.cache, args.download)
        if args.write:
            create(PIN, gzip.compress((dump(data)+"\n").encode(), mtime=0))
        check(data == load(), "cached release indexes do not select the pinned versions")
    else:
        data = load()
    chosen = {x["sha256"]:x for series in data.values() for x in series if status(x)=="available"}
    if not args.index:
        missing = []
        for item in chosen.values():
            try:
                pinned_bytes(item, args.cache, args.download)
            except (OSError, IncompleteRead, EOFError) as err:
                if not args.download:
                    raise
                print("Missing source", item["name"], type(err).__name__, flush=True)
                missing.append(item["name"])
                continue
            print("verified", item["name"], flush=True)
        check(not missing, "incomplete sources, resume with same command "+str(missing))
    print(len(data), "packages,", len(chosen), "individual sources,", sum(x["size"] for x in chosen.values()), "bytes")


if __name__ == "__main__":
    main()
