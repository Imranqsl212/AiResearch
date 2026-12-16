"""Scan the pinned test sources statically. Never import or extract package code."""
from argparse import ArgumentParser
import ast
from collections import Counter
import json
from pathlib import Path, PurePosixPath
import sys
import warnings

from ..checks.source_audit import CASES, TAGS, checksum, pinned, require, stream

HERE = Path(__file__).resolve().parent


def frame():
    sites = pinned("release_expansion/cases.json",CASES)
    require(len(sites)==61,"unexpected site count")
    return sites[:60]


def is_test(path):
    path = PurePosixPath(path.lower())
    parts = path.parts
    name = path.name
    return (name.endswith(".py") and
            (name in ("test.py","tests.py") or name.startswith("test_") or name.endswith("_test.py")
             or any(p in ("test","tests") for p in parts[1:-1])))


def name(site):
    path = site["function"].split(".")
    return path[-2] if path[-1]=="__init__" else path[-1]


def category(site,expr):
    if isinstance(expr,ast.UnaryOp) and isinstance(expr.op,(ast.UAdd,ast.USub)):
        if not isinstance(expr.operand,ast.Constant) or type(expr.operand.value) not in (int,float):
            return "other"
    elif not isinstance(expr,ast.Constant):
        return "other"
    x = ast.literal_eval(expr)
    for side in TAGS:
        y = ast.literal_eval(site[side]["default"])
        if type(x) is type(y) and x==y:
            return side
    return "other"


def terminal(node):
    if isinstance(node,ast.Name):
        return node.id
    if isinstance(node,ast.Attribute):
        return node.attr
    return None


def span(x):
    return [x.lineno,x.col_offset,x.end_lineno,x.end_col_offset]


def calls(site,tree):
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call) or terminal(node.func)!=name(site):
            continue
        for kw in node.keywords:
            if kw.arg==site["parameter"]:
                yield dict(call=span(node),function=span(node.func),keyword=span(kw),argument=span(kw.value),
                           choice=category(site,kw.value))


def capture(site,side,caches):
    pin = site[side]
    files = Counter()
    failures = []
    records = []
    seen = set()
    for mem,tar in stream(pin,caches):
        if not is_test(mem.name):
            continue
        require(mem.name not in seen,"ambiguous archive path")
        seen.add(mem.name)
        files["tests"] += 1
        raw = tar.extractfile(mem).read()
        require(len(raw)==mem.size,"truncated test file")
        if site["parameter"].encode("ascii") not in raw:
            files["no_keyword_bytes"] += 1
            continue
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",category=SyntaxWarning)
                root = ast.parse(raw)
        except (ValueError,SyntaxError,UnicodeError,RecursionError) as exc:
            files["unparsed"] += 1
            failures.append(dict(member=mem.name,sha256=checksum(raw),error=type(exc).__name__))
            continue
        files["parsed"] += 1
        found = sorted(calls(site,root),key=lambda x:x["keyword"])
        del root
        if found:
            records.append(dict(member=mem.name,sha256=checksum(raw),calls=found))
    require(files["tests"]==files["no_keyword_bytes"]+files["unparsed"]+files["parsed"],"file balance")
    tally = {k:files[k] for k in ("tests","no_keyword_bytes","unparsed","parsed")}
    return dict(case=site["id"],project=site["project"],side=side,archive=pin["sha256"],
                terminal=name(site),keyword=site["parameter"],files=tally,
                failures=sorted(failures,key=lambda x:x["member"]),
                records=sorted(records,key=lambda x:x["member"]))


def serialize(records):
    return "".join(json.dumps(r,ensure_ascii=True,sort_keys=True,separators=(",",":"))+"\n"
                   for r in records).encode("ascii")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("cache",nargs="+",type=Path)
    cli.add_argument("--first",type=int,default=1)
    cli.add_argument("--last",type=int,default=60)
    cli.add_argument("--save",type=Path,help="save a new partial or complete ledger without overwriting")
    args = cli.parse_args()
    require(sys.version_info[:2]==(3,11),"use CPython 3.11 for the source scan")
    require(1<=args.first<=args.last<=60,"range")
    items = [capture(c,k,args.cache) for c in frame()[args.first-1:args.last] for k in TAGS]
    result = serialize(items)
    if args.save:
        with args.save.open("xb") as fh:
            fh.write(result)
    else:
        lines = (HERE/"locations.jsonl").read_bytes().splitlines(keepends=True)
        require(len(lines)==120 and b"".join(lines[2*(args.first-1):2*args.last])==result,
                "source recapture differs")
    print("Captured",len(items),"releases,",sum(r["files"]["tests"] for r in items),"candidate files,",
          sum(len(f["calls"]) for r in items for f in r["records"]),"calls with matching names.")


if __name__=="__main__":
    main()
