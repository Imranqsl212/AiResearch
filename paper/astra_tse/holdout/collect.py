"""Optional isolated macOS execution, serial and resumable at completed receipt boundaries."""
from argparse import ArgumentParser
from contextlib import contextmanager
import json
import os
from pathlib import Path
import platform
import sys

from paper.astra_next.record import check, create, dump, obj_hash, utc
from ..replay import worker
from ..replay.collect import entries, materials, request, resume
from ..replay.plan import CASES
from .plan import HERE, expected


@contextmanager
def local_driver():
    """Use the earlier single-worker implementation with only the committed local script."""
    original = worker.DRIVER
    check(original.resolve()==(HERE.parent/"replay"/"one_call.py").resolve(),"unexpected worker")
    try:
        worker.DRIVER = HERE/"one_call.py"
        yield
    finally:
        worker.DRIVER = original


def preflight():
    expected()
    with local_driver():
        worker.preflight()


def check_trees(caches):
    _,_,rows = expected()
    cases = {r["id"]:r for r in json.loads(CASES.read_bytes())[:60]}
    done = set()
    for r in rows:
        if r["tree"] not in done:
            materials(caches,cases[r["case"]],r)
            done.add(r["tree"])
    check(len(done)==28,"tree inventory")
    print("All",len(done),"source trees verified without importing distributions.")


def collect(folder,caches,count,ready=None):
    config,_,rows = expected()
    check(sys.platform=="darwin" and platform.python_version()==config["python"],"interpreter")
    check(1<=count<=48,"one bounded batch, at most one round")
    cases = {r["id"]:r for r in json.loads(CASES.read_bytes())[:60]}
    folder.mkdir(parents=True,exist_ok=True)
    try:
        os.nice(16)
    except OSError:
        pass
    start,link = resume(folder,config,rows)
    if start==len(rows):
        print("All calls recorded.")
        return
    if start:
        from .audit import validate
        from ..replay.audit import raw_pairs
        validate(config,rows,raw_pairs(folder,rows))
    prev = src = None
    with local_driver():
        for row in rows[start:start+count]:
            case = cases[row["case"]]
            i = row["position"]
            if ready:
                ready(i)
            if row["tree"]!=prev:
                src = materials(caches,case,row)
                prev = row["tree"]
            task = request(case,row)
            a,b = entries(folder,i)
            launched = dict(task=row,previous=link,request=obj_hash(task),utc=utc())
            create(a,dump(launched)+"\n")
            results,usage = worker.execute_once(src,task)
            call, = results
            check(all(dump(call[k])==dump(row[k]) for k in ("choice","probe")), "caller address")
            received = dict(start=obj_hash(launched),call=call,usage=usage,utc=utc())
            create(b,dump(received)+"\n")
            link = obj_hash(received)
            if i%12==0 or i==start+count:
                print(i,row["project"],row["probe"],link[:12],flush=True)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path,nargs="*")
    p.add_argument("--folder",type=Path)
    p.add_argument("--count",type=int,default=3)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check-trees",action="store_true")
    mode.add_argument("--preflight",action="store_true")
    mode.add_argument("--execute",action="store_true")
    args = p.parse_args()
    if args.preflight:
        preflight()
    elif args.check_trees:
        check_trees(args.cache)
    elif args.folder:
        collect(args.folder,args.cache,args.count)
    else:
        p.error("--execute requires --folder for the fresh records")


if __name__=="__main__":
    main()
