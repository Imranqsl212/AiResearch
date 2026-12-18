"""Index the 120 selected archives. The default operation checks only the saved catalogue."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
import gzip
from io import StringIO
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
import time

from ..checks.source_audit import CASES, MIB, ROOT, TAGS, pinned, require


CATALOGUE = Path(__file__).resolve().with_name("archives.csv")
INDEX = {
    "release_defaults/selection.json.gz":
        "f28f43fc481f7d2996b493ad40b02add127e7b4158ccc0ce08f7402bc7280eff",
    "release_expansion/extra.json.gz":
        "347f03712979fd095bc4a684b9f985f46453aea338d5d2bacbeab72940a31197",
}
HOST = "files.pythonhosted.org"
FILE = re.compile(r"/packages/[0-9a-f]{2}/[0-9a-f]{2}/[0-9a-f]{60}/[a-zA-Z0-9_.-]+\.tar\.gz")


def manifest():
    sizes = {}
    for name, digest in INDEX.items():
        raw = (ROOT/name).read_bytes()
        require(sha256(raw).hexdigest()==digest, name)
        for project, versions in json.loads(gzip.decompress(raw)).items():
            for p in versions:
                if p:
                    key = (project,p["sha256"],p["url"])
                    require(sizes.setdefault(key,p["size"]) == p["size"], "inconsistent archive size")
    records = []
    for c in pinned("release_expansion/cases.json",CASES)[:60]:
        for side in TAGS:
            record = c[side]
            sha, url = record["sha256"], record["url"]
            amount = sizes[(c["project"],sha,url)]
            require(0 < amount <= 4*MIB and re.fullmatch(r"[a-f0-9]{64}",sha), "pin")
            base = f"https://{HOST}"
            require(url.startswith(base) and FILE.fullmatch(url[len(base):]), "archive URL")
            records.append(dict(case=c["id"],package=c["project"],base=side,version=record["version"],
                                bytes=amount,sha256=sha,url=url,member=record["member"],
                                module_sha256=record["source_sha256"]))
    require(len(records)==len(set(r["sha256"] for r in records))==120,"120 unique files")
    return records


def content(entries):
    out = StringIO()
    rows = csv.DictWriter(out,tuple(entries[0]),lineterminator="\n")
    rows.writeheader()
    rows.writerows(entries)
    return out.getvalue().encode("utf-8")


def download(item):
    """Only used when the user explicitly enables downloads. Never follow redirects."""
    from http.client import HTTPSConnection
    prefix = f"https://{HOST}"
    path = item["url"].removeprefix(prefix)
    require(item["url"].startswith(prefix) and FILE.fullmatch(path),"unexpected location")
    conn = HTTPSConnection(HOST, timeout=45)
    try:
        conn.request("GET",path,headers={"User-Agent":"Default-selection-study/1.0"})
        with conn.getresponse() as res:
            if res.status != 200:
                raise OSError(f"HTTP {res.status} for {item['package']} {item['version']}")
            return res.read(item["bytes"]+1)
    finally:
        conn.close()


def check(data, row):
    require(len(data)==row["bytes"] and sha256(data).hexdigest()==row["sha256"],
            f"archive mismatch for {row['case']} {row['base']}")


def locate(row, folders, *, fetch=None):
    filename = row["sha256"]+".tar.gz"
    for root in folders:
        path = root/filename
        if path.exists():
            require(path.is_file() and path.stat().st_size == row["bytes"], "existing archive size")
            check(path.read_bytes(),row)
            return "cached"
    if fetch is None:
        raise FileNotFoundError(f"Missing {filename} for {row['case']} {row['base']}")
    data = fetch(row)
    check(data,row)
    # Link only a complete file into the cache. Concurrent or interrupted acquisition
    # cannot replace an earlier archive.
    with NamedTemporaryFile(dir=folders[0]) as tmp:
        tmp.write(data)
        tmp.flush()
        os.link(tmp.name,folders[0]/filename)
    return "new"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="regenerate the local CSV catalogue")
    parser.add_argument("--cache",type=Path,nargs="+",help="also check these archive directories")
    parser.add_argument("--download",action="store_true",help="fetch missing sources into first cache")
    parser.add_argument("--start",type=int,default=1)
    parser.add_argument("--stop",type=int,default=60)
    args = parser.parse_args()
    if not 1 <= args.start <= args.stop <= 60:
        parser.error("choose an inclusive interval of sites in [1, 60]")
    if not args.cache and (args.download or (args.start,args.stop)!=(1,60)):
        parser.error("provide --cache to verify or fetch source distributions")
    entries = manifest()
    csv_data = content(entries)
    if args.write:
        CATALOGUE.write_bytes(csv_data)
    require(CATALOGUE.read_bytes()==csv_data,"catalogue mismatch")
    print(len(entries),"pinned archives,",sum(x["bytes"] for x in entries),"compressed bytes.")
    if args.cache:
        if args.download:
            args.cache[0].mkdir(parents=True,exist_ok=True)
        items = entries[2*(args.start-1):2*args.stop]
        count = 0
        for item in items:
            result = locate(item,args.cache,fetch=download if args.download else None)
            if result=="new":
                count += 1
                time.sleep(.3)
        print(len(items),"archive digests checked,",count,"downloaded.")


if __name__ == "__main__":
    main()
