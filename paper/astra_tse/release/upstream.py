"""Report package declarations and notice locations from the exact optional source archives.

No source files are copied, installed or imported. Declarations describe package
metadata. Redistribution requires a separate check of the materials actually used.
"""
from argparse import ArgumentParser
from collections import Counter
import csv
from email.parser import BytesHeaderParser
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path, PurePosixPath
import re

from ..checks.source_audit import stream
from ..distribution.packing import require, save_or_compare
from ..distribution.sources import manifest

HERE = Path(__file__).resolve().parent
TABLE = HERE/"upstream.csv"
FILES = HERE/"notices.json"
PATTERN = re.compile(r"^(?:licen[cs]es?|copying|copyright|notices?|authors|third[-_]party)(?:$|[_. -])", re.I)
HEX = re.compile(r"[a-f0-9]{64}")


def short(value):
    # A License field sometimes contains the entire license text.
    if not value:
        return ""
    clean = " ".join(str(value).split())
    if len(clean) > 96 or not clean.isascii() or not clean[0:1].isalnum():
        return "[inspect PKG-INFO]"
    return clean


def header(raw):
    msg = BytesHeaderParser().parsebytes(raw)
    classifiers = [part for part in msg.get_all("Classifier", [])
                   if part.startswith("License :: ")]
    return dict(expression=short(msg.get("License-Expression")),
                label=short(msg.get("License")),
                classifiers=" | ".join(short(x.removeprefix("License :: ")) for x in classifiers),
                license_files=" | ".join(short(x) for x in msg.get_all("License-File", [])))


def extract(row, caches):
    root = PurePosixPath(row["member"]).parts[0]
    info = {}
    docs = []
    for mem, tar in stream(row,caches):
        path = PurePosixPath(mem.name)
        is_info = str(path) == root+"/PKG-INFO"
        if not is_info and not PATTERN.match(path.name):
            continue
        data = tar.extractfile(mem).read()
        require(len(data) == mem.size, mem.name)
        digest = sha256(data).hexdigest()
        if is_info:
            require(not info, "duplicate top-level metadata")
            info = dict(metadata=digest, **header(data))
        else:
            docs.append(dict(member=str(path), bytes=mem.size, sha256=digest))
    return dict(archive=row["sha256"], **info,
                notices=sorted(docs, key=lambda d:(d["member"],d["sha256"])))


def report(pins, rows):
    require(len(pins) == len(rows) == 120, "one inventory per archive")
    fields = ["case", "package", "base", "version", "sha256", "metadata", "expression",
              "label", "classifiers", "license_files", "notice_count"]
    out = StringIO()
    table = csv.DictWriter(out,fields,lineterminator="\n")
    table.writeheader()
    stats = Counter()
    for pin, item in zip(pins, rows, strict=True):
        require(item["archive"] == pin["sha256"], "wrong upstream release")
        require(HEX.fullmatch(item.get("metadata","")) or "metadata" not in item,
                "invalid package metadata digest")
        for f in item["notices"]:
            require(HEX.fullmatch(f["sha256"]) and PATTERN.match(PurePosixPath(f["member"]).name)
                    and type(f["bytes"]) is int and 0 <= f["bytes"] <= 2*1024**2,
                    "invalid notice entry")
        stats["archives"] += 1
        stats["metadata"] += int(bool(item.get("metadata")))
        stats["expression"] += int(bool(item.get("expression")))
        stats["label"] += int(bool(item.get("label")))
        stats["classifiers"] += int(bool(item.get("classifiers")))
        stats["with_files"] += int(bool(item["notices"]))
        stats["notice_names"] += len(item["notices"])
        record = {k:pin[k] for k in fields[:5]}
        record.update({k:item.get(k,"") for k in fields[5:-1]})
        table.writerow(dict(record, notice_count=len(item["notices"])))
    print(dict(stats))
    return out.getvalue().encode()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, nargs="+", help="read the 120 optional archives")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.write and not args.cache:
        parser.error("rebuilding requires pinned archive caches")
    pins = manifest()
    rows = ([extract(pin,args.cache) for pin in pins] if args.cache
            else json.loads(FILES.read_bytes()))
    table = report(pins, rows)
    raw = (json.dumps(rows,indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()
    save_or_compare(FILES,raw,args.write)
    save_or_compare(TABLE,table,args.write)


if __name__ == "__main__":
    main()
