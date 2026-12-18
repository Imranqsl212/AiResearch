"""Optional source-only replication of the caller observations on macOS.

The regular analysis and CI never invoke this module. Use a new directory for
a fresh comparison. The directory also permits resumption between calls.
"""
from argparse import ArgumentParser
import json
import os
from pathlib import Path
import platform
import sys

from paper.astra_next.record import check, create, digest, dump, obj_hash, utc
from .plan import CASES, SIDES, expected


def materials(caches, case, task):
    """Rebuild the same source tree and verify it before starting any distribution code."""
    from paper.astra_next.runtime_pairs.run import files
    endpoint = case[task["side"]]
    name = endpoint["sha256"]+".tar.gz"
    archive = next((root/name for root in caches if (root/name).is_file()), None)
    check(archive is not None and 0 < archive.stat().st_size <= 4*2**20,
          "missing or unexpected compressed archive")
    src = files(caches, case, SIDES.index(task["side"]), task["edit"])
    check(obj_hash({k:digest(v) for k,v in src.items()}) == task["tree"] and
          digest(src[case["module"]]) == task["target"], "source tree drift")
    return src


def request(case, task):
    return dict(file=case["module"], function=case["function"], parameter=case["parameter"],
                project=case["project"], values=[case[k]["default"] for k in SIDES],
                def_line=case[task["side"]]["def_line"], probe=task["probe"], choice=task["choice"])


def entries(folder, pos):
    return (folder/f"{pos:03d}-start.json", folder/f"{pos:03d}-end.json")


def read(path):
    obj = json.loads(path.read_bytes())
    check(path.read_bytes() == (dump(obj)+"\n").encode(), path.name)
    return obj


def resume(folder, design, tasks):
    link = obj_hash(design)
    first = None
    for i, task in enumerate(tasks):
        start, end = entries(folder,i+1)
        if not start.exists():
            check(not end.exists(), "missing start")
            if first is None:
                first = i
            continue
        check(first is None and end.exists(), "unresolved start or discontinuity, retain the evidence")
        a,b = read(start),read(end)
        check(a["task"] == task and a["previous"] == link and b["start"] == obj_hash(a),
              "receipt chain")
        link = obj_hash(b)
    return (first if first is not None else len(tasks)),link


def record(folder, caches, count, ready=None, *, build_only=False):
    info, rows = expected()
    cases = {r["id"]:r for r in json.loads(CASES.read_bytes())[:60]}
    check(1 <= count <= len(rows), "require a finite number of calls")
    if build_only:
        for r in rows[::6]:
            materials(caches, cases[r["case"]],r)
        print("All 48 trees match. No distribution imported.")
        return
    from .worker import execute_once
    check(sys.platform == "darwin" and platform.python_version() == info["python"],
          "same macOS CPython release required")
    folder.mkdir(parents=True, exist_ok=True)
    try:
        os.nice(16)
    except OSError:
        pass
    pos, link = resume(folder, info, rows)
    if pos == len(rows):
        print("No pending calls.")
        return
    source = src = None
    for task in rows[pos:pos+count]:
        n, case = task["position"], cases[task["case"]]
        if ready:
            ready(n)
        if task["tree"] != source:
            src = materials(caches, case, task)
            source = task["tree"]
        data = request(case,task)
        start, end = entries(folder,n)
        a = dict(task=task, previous=link, request=obj_hash(data), utc=utc())
        create(start, dump(a)+"\n")
        results, usage = execute_once(src, data)
        call, = results
        check((call["probe"],call["choice"]) == (task["probe"],task["choice"]), "wrong call")
        b = dict(start=obj_hash(a), call=call, usage=usage, utc=utc())
        create(end, dump(b)+"\n")
        link = obj_hash(b)
        if n%6 == 0 or n == pos+count:
            print(n, task["project"], task["variant"], link[:10], flush=True)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path, nargs="+")
    p.add_argument("--output", type=Path)
    p.add_argument("--count", type=int, default=6, help="at most this many fresh calls in this batch")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--execute", action="store_true", help="execute pinned code in isolated interpreters")
    mode.add_argument("--check-trees", action="store_true", help="compare source hashes, no imports")
    args = p.parse_args()
    if args.execute and args.output is None:
        p.error("provide --output for the new records")
    record(args.output, args.cache, args.count, build_only=args.check_trees)


if __name__ == "__main__":
    main()
