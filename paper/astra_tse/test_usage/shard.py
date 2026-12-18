"""A post hoc calculation about row indices in the one two-literal example.

No dependency import, package execution or execution of the upstream test.
The optional check reads the pinned source syntax at the reported locations.
"""
from argparse import ArgumentParser
import ast
from collections import Counter
import csv
import json
from pathlib import Path
import sys

from .scan import HERE, TAGS, checksum, frame, require, stream
from ..analysis.produce import json_bytes

SAVE = HERE.parent/"results"/"shard.json"
TEST = "datasets-4.4.2/tests/test_arrow_dataset.py"
TEST_HASH = "f420be885c5c886ea62409082cc5a0eb2dbddcb58a62adc3db16258983c83935"
N = 10
TRIALS = ((2795,8,1,False,[1,9]),(2805,3,0,True,[0,1,2,3]))
SIZES = [4,3,3]
SITE = "R011"


def indices(n,s,i,contiguous):
    """Rank sets for the two mathematical partition rules, in row order."""
    require(type(n) is type(s) is type(i) is int and n>=0 and s>0 and 0<=i<s,"invalid dimensions")
    require(type(contiguous) is bool,"non-Boolean setting")
    if not contiguous:
        return list(range(n))[i::s]
    q,r = divmod(n,s)
    cuts = [j*q+min(j,r) for j in (i,i+1)]
    return list(range(*cuts))


def projection():
    outcomes = []
    for line,s,i,mode,desired in TRIALS:
        by_mode = {str(m):indices(N,s,i,m) for m in (False,True)}
        require(by_mode[str(mode)]==desired!=by_mode[str(not mode)],"unexpected membership")
        require(len(by_mode["True"])==len(by_mode["False"]),"unexpected length")
        outcomes.append(dict(keyword_line=line,shards=s,index=i,explicit=mode,expected=desired,
                             indices_if_omitted=by_mode))
    for mode in (True,False):
        require([len(indices(N,3,i,mode)) for i in range(3)]==SIZES,"unexpected sizes")
    return outcomes


def check_grid():
    """Finite regression check of the algebra in the text, with redundant partitions."""
    totals = Counter()
    for n in range(65):
        for s in range(1,17):
            buckets = [[] for _ in range(s)]
            for j in range(n):
                buckets[j%s].append(j)
            offset = 0
            for i,scattered in enumerate(buckets):
                contiguous = list(range(offset,offset+len(scattered)))
                require(scattered==indices(n,s,i,False) and contiguous==indices(n,s,i,True),"indices")
                require((scattered==contiguous)==(s==1 or n<=s),"membership boundary")
                totals["equal" if scattered==contiguous else "different"] += 1
                offset += len(scattered)
            require(offset==n,"partition size")
    return dict(rows=[0,64],shards=[1,16],total=totals.total(),**totals)


def example():
    site = frame()[10]
    require((site["id"],site["function"],site["parameter"])==(SITE,"Dataset.shard","contiguous"),
            "selected example")
    require([site[t]["default"] for t in TAGS]==["False","True"],"default change")
    links = []
    with (HERE.parent/"results"/"pairs.csv").open(encoding="utf-8",newline="") as fh:
        for r in csv.DictReader(fh):
            if r["case"]!=SITE or r["scoring"]!="primary" or r["series"]=="release_c":
                continue
            require(r["installed"]=="old" and r["shown"]=="new","display")
            for part in ("left","right"):
                key = r[part+"_binding"]
                target = r[part+"_target"]
                require(key in (*TAGS,"invalid") and target in TAGS,"binding")
                line,s,i,mode,expected = TRIALS[TAGS.index(target)]
                candidate = None if key=="invalid" else indices(N,s,i,key=="new")
                lengths = None if candidate is None else len(candidate)==len(expected)
                require((candidate==expected)==(target==key),"row check")
                links.append(dict(trial=r[part+"_id"],series=r["series"],mode_A=r["mode_A"],
                                  task=r["task"],arm=r[part+"_arm"],choice=key,target=target,
                                  test_line=line,omission_membership=candidate==expected,
                                  omission_size=lengths))
    require(len(links)==len({r["trial"] for r in links})==32,"complete primary choices")
    return dict(case=SITE,project=site["project"],test=TEST,test_sha256=TEST_HASH,rows=N,
                releases=[site[k]["version"] for k in TAGS],tests=projection(),sizes=SIZES,
                grid=check_grid(),links=links)


def get_bytes(pin,caches,path,expected):
    matches = [tar.extractfile(m).read() for m,tar in stream(pin,caches) if m.name==path]
    require(len(matches)==1 and checksum(matches[0])==expected,"unverified "+path)
    return matches[0]


def verify_source(caches):
    """Compare the two method bodies and the explicit assertions without running them."""
    require(sys.version_info[:2]==(3,11),"parse pinned syntax with CPython 3.11")
    site = frame()[10]
    trees,files = [],[]
    for k in TAGS:
        pin = site[k]
        raw = get_bytes(pin,caches,pin["member"],pin["source_sha256"])
        module = ast.parse(raw)
        cls, = [c for c in module.body if isinstance(c,ast.ClassDef) and c.name=="Dataset"]
        func, = [n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="shard"]
        offset = len(func.args.args)-len(func.args.defaults)
        j = next(i for i,arg in enumerate(func.args.args) if arg.arg=="contiguous")
        require(func.args.defaults[j-offset].value is (k=="new"),"default")
        require(ast.get_docstring(func) is not None,"docstring")
        block = ast.Module(body=func.body[1:],type_ignores=[])
        trees.append(ast.dump(block))
        files.append((pin["version"],func.body[1].lineno,func.end_lineno))
        del module,func,cls,block
    require(trees[0]==trees[1],"shard source difference")
    raw = get_bytes(site["new"],caches,TEST,TEST_HASH)
    fn, = [x for x in ast.walk(ast.parse(raw)) if isinstance(x,ast.FunctionDef) and
           x.name=="test_shard" and x.lineno==2786]
    nodes = [n for n in ast.walk(fn) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
    checks = {n.lineno:n for n in nodes if n.func.attr=="assertEqual"}
    require(ast.literal_eval(checks[2790].args[1])==N,"test size")
    require(ast.literal_eval(checks[2811].args[0])==SIZES,"asserted lengths")
    for loc,s,i,mode,expected in TRIALS:
        call, = [c for c in nodes if c.func.attr=="shard" and c.lineno==loc-1]
        props = {kw.arg:ast.literal_eval(kw.value) for kw in call.keywords
                 if kw.arg in ("num_shards","index","contiguous")}
        require(props==dict(num_shards=s,index=i,contiguous=mode),"test settings")
        expected_expr = checks[2807 if mode else 2798].args[0]
        if not mode:
            rows = [int(x.rsplit("_",1)[1]) for x in ast.literal_eval(expected_expr)]
        else:
            require(isinstance(expected_expr,ast.ListComp) and len(expected_expr.generators)==1,
                    "comprehension form")
            gen = expected_expr.generators[0]
            require(not gen.ifs and isinstance(gen.target,ast.Name),"comprehension filter")
            value, = [v for v in expected_expr.elt.values if isinstance(v,ast.FormattedValue)]
            require(value.value.id==gen.target.id,"index expression")
            rows = list(ast.literal_eval(gen.iter))
        require(rows==expected,"asserted membership positions")
    print("Matched two source bodies",files,"and upstream row assertions.")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--cache",nargs="+",type=Path)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    if args.cache:
        verify_source(args.cache)
    study = example()
    data = json_bytes(study)
    if args.write:
        SAVE.write_bytes(data)
    require(SAVE.read_bytes()==data,"row results changed")
    print("Checked two row examples and",study["grid"]["total"],"arithmetic cases.")


if __name__=="__main__":
    main()
