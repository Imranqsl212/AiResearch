"""Optional, separate macOS rerun of the two buffer operands. One process at a time."""
from argparse import ArgumentParser
from contextlib import contextmanager
import os
from pathlib import Path
import platform
import sys

from paper.astra_next.record import check,create,dump,obj_hash,utc
from ..replay import worker
from ..replay.audit import raw_pairs
from ..replay.collect import entries, materials, resume
from .plan import HERE,check_tests,expected,site,task
from .score import validate


@contextmanager
def driver():
    previous = worker.DRIVER
    check(previous.resolve()==(HERE.parent/"replay"/"one_call.py").resolve(),"unexpected driver")
    try:
        worker.DRIVER = HERE/"one_call.py"
        yield
    finally:
        worker.DRIVER = previous


def preflight():
    expected()
    with driver():
        worker.preflight()


def trees(caches):
    _,rows = expected()
    case = site()
    check_tests(caches)
    sources = {row["tree"]:row for row in rows}
    check(len(sources)==4,"expected four variants")
    for row in sources.values():
        materials(caches,case,row)
    print("Four trees and both test sources match. No distribution imported.")


def collect(folder,caches,count,ready=None):
    design,rows = expected()
    check(sys.platform=="darwin" and platform.python_version()==design["python"],"interpreter")
    check(1<=count<=24,"batch limit")
    folder.mkdir(parents=True,exist_ok=True)
    try:
        os.nice(16)
    except OSError:
        pass
    start,link = resume(folder,design,rows)
    if start:
        validate(design,rows,raw_pairs(folder,rows))
    if start==len(rows):
        print("All buffer comparisons recorded.")
        return
    case = site()
    check_tests(caches)
    previous = None
    with driver():
        for row in rows[start:start+count]:
            i = row["position"]
            if ready:
                ready(i)
            if row["tree"] != previous:
                src = materials(caches,case,row)
                previous = row["tree"]
            data = task(row)
            a,b = entries(folder,i)
            sent = dict(task=row,previous=link,request=obj_hash(data),utc=utc())
            create(a,dump(sent)+"\n")
            items,usage = worker.execute_once(src,data)
            reply, = items
            check(all(dump(reply[k])==dump(row[k]) for k in ("probe","route","choice")),"address")
            received = dict(start=obj_hash(sent),call=reply,usage=usage,utc=utc())
            create(b,dump(received)+"\n")
            link = obj_hash(received)
            if i%6 == 0 or i == start+count:
                print(i,row["variant"],link[:16],flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("cache",nargs="*",type=Path)
    parser.add_argument("--folder",type=Path)
    parser.add_argument("--count",type=int,default=6)
    mode = parser.add_mutually_exclusive_group(required=True)
    for flag in ("--check-trees","--preflight","--execute"):
        mode.add_argument(flag,action="store_true")
    args = parser.parse_args()
    if args.preflight:
        preflight()
    elif args.check_trees:
        trees(args.cache)
    elif args.folder and args.cache:
        collect(args.folder,args.cache,args.count)
    else:
        parser.error("supply a new result folder and the source cache(s)")


if __name__=="__main__":
    main()
