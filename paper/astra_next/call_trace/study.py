"""Compare runtime calls with both prompt displays, literal examples and other test suites."""
import argparse
import ast
from collections import Counter, defaultdict
import inspect
import json

from ..exposure import arguments
from ..exposure.archive import fingerprint as static
from ..exposure.fixtures import examples
from ..record import ROOT, check, create, digest, dump
from ..upstream.splice import function, load
from .fingerprints import fingerprint,tag
from .record import HERE, RAW, checked, load_archive

OUT = HERE/"results.json"
VISIBLE = {"sample","doc"}
HIDDEN = {"hidden","option","independent"}
PREVIOUS = {"direct","marker_derived","helper"}


def scheme(node):
    items = []
    first = len(node.args.args)-len(node.args.defaults)
    for i,arg in enumerate(node.args.args):
        default = inspect.Parameter.empty if i<first else ast.literal_eval(node.args.defaults[i-first])
        items.append(inspect.Parameter(arg.arg,inspect.Parameter.POSITIONAL_OR_KEYWORD,default=default))
    return inspect.Signature(items)


def known(value):
    h,other = fingerprint(value)
    check(not other and h==static(value),"typed fingerprints disagree")
    return h


def cards(case,meta,holdout):
    for i,ex in enumerate(case["examples"]):
        args = arguments(case,ex)
        yield "hidden/"+str(i) if i else "sample/0",args,{},ex["outputs"]
        if "option" in meta:
            opt = meta["option"]
            for j,val in enumerate(opt["values"]):
                yield f"option/{i}/{j}",args,{opt["name"]:val},[ex["outputs"][j]]
    for j,e in enumerate(holdout):
        yield f"independent/{j}",e["args"],e["kwargs"],e["outputs"]
    for i,text in enumerate(case["files"]):
        fn = function(ast.parse(text),case["entry"])
        for item in examples(text,fn):
            record = item.literal(case["entry"])
            if record:
                args,kw,want = record
                yield f"doc/{i}/{item.index}",args,kw,[want]


def encode(case,meta,holdout,mode):
    sig = scheme(function(ast.parse(case["files"][mode]),case["entry"]))
    entries = {}
    for key,x,kw,y in cards(case,meta,holdout):
        check(key not in entries,"fixture")
        values = sig.bind(*x,**kw)
        values.apply_defaults()
        bound = list(values.arguments.values())
        entries[key] = dict(first=known(bound[0]),first_type=tag(bound[0]),bound=known(bound),
                            call=known([x,kw]),values=set(map(known,y)))
    return entries


def compare_call(row,entries):
    fields = ("first","call","bound","exact","same_bound")
    hits = {k:[] for k in fields}
    for key,e in entries.items():
        value = row["end"]=="return" and not row["result_opaque"] and row["value"] in e["values"]
        x = row["first"]==e["first"]
        literal = not row["call_opaque"] and row["call"]==e["call"]
        bound = not row["opaque"] and row["bound"]==e["bound"]
        check(not literal or bound,"exact call failed binding")
        check(not bound or x,"first argument drift")
        for name,flag in zip(fields,(x,literal,bound,literal and value,bound and value),strict=True):
            if flag:
                hits[name].append(key)
    return {k:sorted(v) for k,v in hits.items() if v}


def matches_static(facts,visits):
    have = Counter((v["call"],v["value"]) for v in visits if v["end"]=="return" and not v["call_opaque"])
    need = Counter((f["call"],f["value"]) for f in facts if "call" in f)
    return sum(need.values()),sum((need & have).values())


def additional(cases,calls,public,more):
    """Expanded after inspecting calls. A separate, type-relaxed check for the iterator."""
    from ..doc_examples.extract import arguments as adapt
    nonliteral = {}
    for uid in ("U03","U04","U10"):
        case = cases[uid][0]
        requested = set()
        for text in case["files"]:
            fn = function(ast.parse(text),case["entry"])
            for ex in examples(text,fn):
                if ex.literal(case["entry"]) is None:
                    (args,_),_,_ = adapt(uid,ex.source)
                    requested.add(known(args[0]))
        nonliteral[uid] = [sum(row["first"] in requested for events in calls[f"{uid}-0-{m}"].values()
                                for row in events) for m in (0,1)]
    check(nonliteral==dict(U03=[0,0],U04=[0,0],U10=[2,2]),"nonliteral first input")
    case,meta = cases["U04"]
    group = encode(case,meta,more["U04"],0)
    kind,rows = next(iter(public["U04-0"]["called"].values()))
    check(kind=="iterator" and len(rows)==34,"iteration table")
    tags = {"other_example":known(["1","2","3","4","5"])}
    tags.update({k:e["first"] for k,e in group.items()})
    matches = {}
    unknown = []
    for r in rows:
        if "first" not in r:
            unknown.append(r["lines"])
            continue
        same = sorted(k for k,h in tags.items() if r["first"]==h)
        if same:
            matches[str(r["lines"][0])] = same
    check(unknown==[[4333,4333]],"unmatched iterator expression")
    return dict(nonliteral_first=nonliteral,list_table=dict(count=len(rows),matches=matches,unsupported=unknown))


def verify_archive(cache):
    """Optional provenance check against local pinned package trees."""
    from ..trees import suite
    from .record import decorate
    import gzip
    docs = json.loads(gzip.decompress(RAW.read_bytes()))["runs"]
    for key,item in docs.items():
        uid,index,mode = key.split("-")
        case = load()[uid][0]
        base = suite.candidate(cache,uid,int(index),case["files"][int(mode)])
        check(digest(base)==item["observed"]["module"] and
              digest(decorate(base,case["entry"]))==item["wrapped"]["module"],"changed probe source")
    body = suite.tree(cache,"U04",0)[0]["tests/test_more.py"]
    line = body.splitlines(keepends=True)[4332]
    check(digest(body)=="25ff3da26039fa99b2b859f35b5105fd378b58d6289c56d8afb90fc5f63e4a3b" and
          digest(line)=="e8677b802443d02ecd8235f71f20364c291d65acc2314a704ee1c4c0e0f81f36" and
          b"float('nan')" in line,"nonliteral row")


def analysis():
    refs = checked()
    check(digest(RAW.read_bytes())=="35d82f890412d3d89317cf0fbfb57864cbbe0beb92e5d4adaff1f13a696ddd50",
          "changed archive")
    calls = load_archive()
    public = json.loads((ROOT/"exposure/public_facts.json").read_bytes())
    more = json.loads((ROOT/"independent/holdout.json").read_bytes())
    cases = load()
    groups,sites,types = defaultdict(Counter),defaultdict(Counter),defaultdict(Counter)
    static_audit = Counter()
    disagreements = []
    witnesses = []
    flags = {}
    for key,rows in sorted(calls.items()):
        uid,index,m = key.split("-")
        revision = uid+"-"+index
        case,meta = cases[uid]
        entries = encode(case,meta,more[uid],int(m))
        release = index==m
        source = "release" if release else "alternate"
        family = "pytest" if revision in public else "doc"
        label = source+"_"+family
        group = groups[label]
        group["selected"] += len(refs[revision][int(m)]["tests"])
        for node,events in rows.items():
            kind,facts = public[revision]["called"][node] if family=="pytest" else ("doctest",[])
            if release and family=="pytest":
                needed,matched = matches_static(facts,events)
                check((needed>0)==(kind in PREVIOUS),"classification")
                static_audit.update(nodes=1,with_triple=int(needed>0),expected=needed,found=matched)
                if needed!=matched:
                    disagreements.append(dict(key=key,node=node,expected=needed,found=matched))
            node_stats = Counter(calling=1,events=len(events))
            where = set()
            for seq,e in enumerate(events):
                failed = e["end"]=="raise"
                partial = bool(e["call_opaque"])
                if partial:
                    types[label].update(e["call_opaque"])
                if not failed:
                    check(not e["result_opaque"],"opaque result")
                node_stats.update(raises=int(failed),opaque=int(partial),complete=int(not (failed or partial)))
                if failed or partial:
                    why = "exception" if failed else "opaque"
                    identifier = uid+"/"+why+"/"+e["first_type"]
                    flags.setdefault(identifier,Counter())[source] += 1
                if partial and e["first_type"] in {f["first_type"] for f in entries.values()}:
                    node_stats["opaque_same_first_type"] += 1
                hits = compare_call(e,entries)
                matched = set()
                for field,keys in hits.items():
                    for problem in keys:
                        name = problem.partition("/")[0]
                        suffix = "visible" if name in VISIBLE else "other"
                        check(name in VISIBLE|HIDDEN,"unknown fixture")
                        matched.update([field+"_"+name,field+"_"+suffix])
                where.update(matched)
                node_stats.update(matched)
                if hits:
                    witnesses.append(dict(key=key,node=int(node),sequence=seq,kind=kind,hits=hits))
            node_stats.update("nodes_"+k for k in where)
            group.update(node_stats)
            sites[source+"_"+kind].update(node_stats)
            if kind!="doctest" and kind not in PREVIOUS:
                sites[source+"_partial_static"].update(node_stats)
    for source in ("release","alternate"):
        p,g = groups[source+"_pytest"],groups[source+"_doc"]
        check((p["selected"],p["calling"],g["selected"],g["calling"])==(670,88,10,9),"callers")
        check(sites[source+"_partial_static"]["calling"]==28,"indirect cases")
        for subtotal in (p,g):
            check(subtotal["complete"]+subtotal["raises"]+subtotal["opaque"]==subtotal["events"],
                  "incomplete accounting")
    check([static_audit[x] for x in ("nodes","with_triple","expected")]==[88,60,65],"static inventory")
    for group in ("release_pytest","alternate_pytest"):
        check(not groups[group]["opaque_same_first_type"],"cannot exclude a literal first argument")
    return dict(archive_sha256=digest(RAW.read_bytes()),groups=groups,sites=sites,
                expanded=additional(cases,calls,public,more),
                unsupported=types,nonliteral_or_raise=flags,static=static_audit,
                disagreements=disagreements,matched=witnesses)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    from pathlib import Path
    parser.add_argument("--cache",type=Path)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = analysis()
    if args.cache:
        verify_archive(args.cache)
    if args.write:
        create(OUT,json.dumps(data,sort_keys=True,indent=2)+"\n")
    check(dump(json.loads(OUT.read_bytes()))==dump(data),"exposure results drift")
    print(dict(data["static"]),data["disagreements"])
    for name,r in data["groups"].items():
        print(name,{k:r[k] for k in ("calling","events","complete","raises","opaque","first_visible",
                                     "call_visible","exact_visible","same_bound_visible","exact_other")})
