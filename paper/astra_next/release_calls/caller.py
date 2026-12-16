"""Check all three-site variants of the two utility functions on each host release."""
import argparse
import ast
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
import tarfile

from ..record import check, digest, obj_hash, create, dump
from .material import HERE, sources
from .oracle import matches, load
from .run import direct
from .variants import change, payload

ALPHABET = ("A","a","B","b","ß","ẞ","SS","Σ","σ","ς","İ","i\u0307")
CLIENTS = ("one_str","merge_str_mappings")
MERGE = "utilities.iterables.merge_str_mappings"
GRID = HERE/"grid.json.gz"
REPORT = HERE/"caller.json"
HOSTS = ((True,True,False),(False,False,None))


def upstream(cache,pin):
    path = "src/tests/test_iterables.py"
    with tarfile.open(cache/(pin["revision"]+".tar.gz")) as a:
        entry, = [m for m in a if m.isfile() and m.name.endswith("/"+path)]
        raw = a.extractfile(entry).read()
    cls, = [k for k in ast.parse(raw).body if isinstance(k,ast.ClassDef)
            and k.name=="TestMergeStrMappings"]
    func, = [f for f in cls.body if isinstance(f,ast.FunctionDef) and f.name=="test_main"]
    calls = [x for x in ast.walk(func) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name)]
    draw, = [x for x in calls if x.func.id=="sampled_from"]
    call, = [x for x in calls if x.func.id=="merge_str_mappings"]
    check(ast.unparse(call)=="merge_str_mappings(mapping1, mapping2, case_sensitive=case_sensitive)",
          "upstream call")
    maps = {n.targets[0].id:ast.literal_eval(n.value) for n in func.body
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
            and n.targets[0].id in ("mapping1","mapping2")}
    check(any(isinstance(n,ast.Assert) and ast.unparse(n.test)=="result == expected"
              for n in func.body), "test assertion")
    cases = [[b,x] for b,x in ast.literal_eval(draw.args[0])]
    return dict(path=path,sha256=digest(raw),rows=[cls.lineno,func.end_lineno],
                args=[maps["mapping1"],maps["mapping2"]],cases=cases)


def cases(x,y,ref):
    opts = ({},{"case_sensitive":True},{"case_sensitive":False})
    table = load()["tasks"]
    direct_inputs = iter(payload(1,0,""))
    for k,flag in zip(CLIENTS,(x,y)):
        for test in table[k]["cases"]:
            for j,r in enumerate((flag,True,False)):
                yield "direct", k+"/"+test["id"]+"/"+str(j), next(direct_inputs), test["old" if r else "new"]
    for a,b in product(ALPHABET,repeat=2):
        for j,flag in enumerate((y,True,False)):
            collision = (a==b if flag else a.lower()==b.lower())
            answer = {b:2} if collision else {a:1,b:2}
            yield "cross", f"{a}/{b}/{j}", [MERGE,[{a:1},{b:2}],opts[j],False], {"return":answer}
    for r,expected in ref["cases"]:
        yield "upstream", str(r), [MERGE,ref["args"],{"case_sensitive":r},False], {"return":expected}


def grid():
    return product((True,False),(True,False),(None,True,False))


def patch(code,j,settings):
    table = load()["tasks"]
    for k,old,new in zip(CLIENTS,HOSTS[j],settings):
        if old!=new:
            code = change(code,table[k],j)
    def param(flag):
        return "" if flag is None else ", case_sensitive="+str(flag)
    def call(flag):
        return ("key_del = one_str(out, key_add"+param(flag)+")").encode()
    original = call(HOSTS[j][2])
    check(code.count(original)==1, "internal call")
    return code.replace(original,call(settings[2]))


def collect(cache,reverse):
    receipts = []
    for j in (0,1):
        files,path,pin = sources(cache,1,j)
        ref = upstream(cache,pin)
        for x,y,h in grid():
            code = patch(files[path],j,(x,y,h))
            calls = [c for _,_,c,_ in cases(x,y,ref)]
            result = direct(files,path,code,calls[::-1] if reverse else calls)
            if reverse:
                result.reverse()
            receipts.append(dict(host=j,settings=[x,y,h],reference=ref,
                                 source=digest(code),batch=obj_hash(calls),outputs=result))
    return receipts


def analyze(rows):
    observed, good = [], []
    counts = Counter()
    for (j,choices),row in zip(product((0,1),grid()),rows,strict=True):
        x,y,h = choices
        check(row["host"]==j and row["settings"]==list(choices), "variant order")
        ref = row["reference"]
        check(ref["cases"]==rows[0]["reference"]["cases"] and len(ref["cases"])==2
              and ref["args"]==rows[0]["reference"]["args"],"upstream settings")
        expected = list(cases(x,y,ref))
        check(row["batch"]==obj_hash([q[2] for q in expected]),"cross-call signature")
        failed = Counter()
        for (section,key,call,want),got in zip(expected,row["outputs"],strict=True):
            counts[section] += 1
            if not matches(want,got):
                failed[section] += 1
        if not failed:
            good.append((j,choices))
        changed = sum(a!=b for a,b in zip(choices,HOSTS[j]))
        observed.append(dict(host=j,lookup=x,merge=y,helper=h,changed=changed,misses=dict(failed)))
    dist = []
    for j,x,y in product((0,1),(False,True),(False,True)):
        allowed = [(sum(a!=b for a,b in zip(settings,HOSTS[j])),settings[2])
                   for r,settings in good if r==j and settings[:2]==(x,y)]
        m = min(t for t,_ in allowed) if allowed else None
        dist.append(dict(host=j,lookup=x,merge=y,minimum=m,
                         helpers=[h for t,h in allowed if t==m]))
    return dict(sha256=obj_hash(rows),programs=len(rows),totals=dict(counts),passing=len(good),
                input_keys=list(ALPHABET),changes=dist,table=observed)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute-in",type=Path)
    p.add_argument("--reverse",action="store_true")
    p.add_argument("--save",type=Path)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    if args.execute_in:
        rows = collect(args.execute_in,args.reverse)
        if args.save:
            create(args.save,gzip.compress((dump(rows)+"\n").encode(),mtime=0))
        else:
            check(rows==json.loads(gzip.decompress(GRID.read_bytes())),"replay grid")
    else:
        check(not args.reverse and not args.save,"offline flags")
        rows = json.loads(gzip.decompress(GRID.read_bytes()))
    data = analyze(rows)
    s = json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+"\n"
    if args.write:
        create(REPORT,s)
    if not args.save:
        check(s==REPORT.read_text(),"caller summary")
    print(data["programs"],data["totals"],data["passing"],data["sha256"])


if __name__=="__main__":
    main()
