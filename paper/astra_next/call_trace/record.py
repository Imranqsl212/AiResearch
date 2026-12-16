"""Collect delivered calls and independently profile the original reference. No model access."""
import argparse
import ast
import gzip
import json
from pathlib import Path
from unittest.mock import patch

from ..record import ROOT, check, create, digest, dump, obj_hash
from ..trees import suite
from ..upstream.splice import function, load, signature

HERE = Path(__file__).resolve().parent
RAW = HERE/"calls.json.gz"
PINS = {
    "call_trace/DESIGN.md":"11189c6775464d5d1b6290f7b7cd5e8fe0e905e9959ca0e8b9395f0f711f36ae",
    "trees/references.json":"706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9",
    "trees/suite.py":"254972030ccd7f7d53678295ff4009dfa8678906ab6498699e87e51168998c4f",
    "trees/child.py":"da28b6891bad72e164e797f0c154144496ceb19dd896a0596269905511e283d6",
    "exposure/public_facts.json":"9af20119b345211d710312610420da7ca15f0fedf791647f863891a0ff2a8146",
}


def checked():
    for name,h in PINS.items():
        check(digest((ROOT/name).read_bytes())==h,"changed input "+name)
    refs = json.loads((ROOT/"trees/references.json").read_bytes())
    check(len(refs)==12,"missing revision")
    for uid,(case,meta) in load().items():
        for text in case["files"]:
            f = function(ast.parse(text),case["entry"])
            signature(f)
        for ix in range(len(meta["sources"])):
            check(len(refs[uid+"-"+str(ix)])==2,"mode coverage")
    return refs


def decorate(module,name):
    target = function(ast.parse(module),name)
    check(not target.col_offset and b"_astra_trace_call" not in module,"target")
    lines = module.splitlines(keepends=True)
    lines.insert(target.lineno-1,b"@_astra_trace_call\n")
    return b"".join(lines)


def strip(result,expected):
    check(result["status"]==expected["status"]=="ok","test harness failure")
    tests = result["tests"]
    check(sorted(tests)==sorted(expected["tests"]),"changed selected nodes")
    rows = {}
    for i,node in enumerate(sorted(tests)):
        detail = dict(tests[node])
        calls = detail.pop("visits",[])
        check(detail==expected["tests"][node],"test outcome changed at "+str(i))
        check(bool(calls)==detail["called"],"invocation missed")
        if calls:
            rows[str(i)] = calls
    return rows


def compare(wrapped,base):
    for node,rows in wrapped.items():
        check(rows and len(rows)==len(base[node]),"call count")
        for a,b in zip(rows,base[node],strict=True):
            extra = {"call","call_opaque"}
            if b["end"]=="raise":
                extra.add("raised")
            check(set(a)==set(b)|extra and all(a[k]==v for k,v in b.items()),
                  "wrapper mismatch in node "+node)
    check(wrapped.keys()==base.keys(),"target nodes")


def sources():
    return {name:digest((HERE/name).read_bytes()) for name in ("child.py","fingerprints.py")}


def execute(cache,path,reverse):
    check(not path.exists(),"select a new receipt file")
    refs = checked()
    products = {}
    for key in sorted(refs,reverse=reverse):
        uid,j = key.split("-")
        index = int(j)
        case = load()[uid][0]
        for m in ((1,0) if reverse else (0,1)):
            ref = refs[key][m]
            plain = suite.candidate(cache,uid,index,case["files"][m])
            check(digest(plain)==ref["module"],"reference bytes")
            pair = {}
            for wrapper in ((True,False) if reverse else (False,True)):
                name = "wrapped" if wrapper else "observed"
                plan = dict(selectors=suite.selectors(uid,index),wrapper=wrapper)
                module = decorate(plain,case["entry"]) if wrapper else plain
                with patch.object(suite,"HERE",HERE),patch.object(suite,"selectors",return_value=plan):
                    result = suite.dispatch(cache,uid,index,module)
                rows = strip(result,ref)
                print(key,m,name,len(ref["tests"]),len(rows),sum(map(len,rows.values())),flush=True)
                pair[name] = dict(module=digest(module),tests=obj_hash(ref["tests"]),calls=rows)
            compare(pair["wrapped"]["calls"],pair["observed"]["calls"])
            products[key+"-"+str(m)] = pair
    create(path,gzip.compress((dump(dict(sources=sources(),inputs=PINS,runs=products))+"\n").encode(),mtime=0))


def load_archive(path=RAW):
    refs = checked()
    evidence = json.loads(gzip.decompress(path.read_bytes()))
    check(evidence["inputs"]==PINS and evidence["sources"]==sources(),"probe binding")
    rows = evidence["runs"]
    check(rows.keys()=={k+"-"+str(m) for k in refs for m in (0,1)},"paired coverage")
    for key,item in rows.items():
        uid,rev,m = key.split("-")
        ref = refs[uid+"-"+rev][int(m)]
        check(item["observed"]["module"]==ref["module"],"reference module")
        for part in item.values():
            check(part["tests"]==obj_hash(ref["tests"]),"test status digest")
            called = {str(i) for i,key in enumerate(sorted(ref["tests"])) if ref["tests"][key]["called"]}
            check(called==part["calls"].keys(),"node coverage")
        compare(item["wrapped"]["calls"],item["observed"]["calls"])
    return {k:i["wrapped"]["calls"] for k,i in rows.items()}


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute",type=Path,required=True,help="new file for the receipts")
    p.add_argument("--cache",type=Path,required=True,help="verified trees cache")
    p.add_argument("--reverse",action="store_true")
    args = p.parse_args()
    execute(args.cache,args.execute,args.reverse)
    print(len(load_archive(args.execute)),"paired references")
