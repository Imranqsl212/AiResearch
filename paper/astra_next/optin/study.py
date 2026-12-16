"""Pair a migrating client with a legacy client in the same complete Python package."""
import argparse
from collections import Counter
from functools import cache
import gzip
import itertools
import json
from pathlib import Path
from unittest.mock import patch

from ..extra_checks.study import extra
from ..record import ROOT,check,create,digest,dump,obj_hash
from ..transfer.checks import corpus,checks
from ..trees import suite

HERE = Path(__file__).resolve().parent
IDS = [f"U{i:02}" for i in range(3,11)]
FILES = {
    "optin/nodes.json":"fccddb6cdd0acfdff9d5652158f6ffa7eac85f258cabe1073c0eeb7e5cd6dc81",
    "optin/DESIGN.md":"337a831a3637ce6b373237e4fd25bc1b8968f1880e5aa2b902c7a9799712daed",
    "trees/child.py":"da28b6891bad72e164e797f0c154144496ceb19dd896a0596269905511e283d6",
    "trees/suite.py":"254972030ccd7f7d53678295ff4009dfa8678906ab6498699e87e51168998c4f",
    "trees/references.json":"706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9",
}
DEFAULT = {"keep":0,"global":1,"optin":0,"compat":1}
RAW = HERE/"executions.json.gz"


def inputs():
    for name,sha in FILES.items():
        check(digest((ROOT/name).read_bytes())==sha,"input drift "+name)
    nodes = json.loads((HERE/"nodes.json").read_bytes())
    matrix = json.loads((ROOT/"trees/references.json").read_bytes())
    expected = {(u,n) for u in IDS for n,t in matrix[u+"-0"][1]["tests"].items() if t["result"]=="failed"}
    check(len(nodes)==len(expected)==15 and {(w["uid"],w["node"]) for w in nodes}==expected,
          "unmatched project witnesses")
    return {u:matrix[u+"-0"] for u in IDS},{u:[w for w in nodes if w["uid"]==u] for u in IDS}


def address(x):
    return digest(json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(",",":"),allow_nan=False))


@cache
def fixtures(uid):
    rows = checks(uid)+[("extra",x,y) for _,x,y,_ in extra()[uid]]
    result = {address(x):(x,y) for _,x,y in rows}
    check(len(result)==len(rows),"duplicate call")
    return result


def design(uid,policy,order,stress):
    case,provenance = corpus()[uid]
    rows = fixtures(uid)
    return dict(uid=uid,policy=policy,order=order,option=provenance["option"],
                nodes=suite.selectors(uid,0),calls={k:x for k,(x,_) in rows.items()},
                first=checks(uid)[0][1][0],stress={w["node"]:[w["args"],w["kwargs"]] for w in stress})


def collect(root,destination):
    check(not destination.exists(),"existing execution archive")
    matrix,stress = inputs()
    products = []
    driver = {p.name:digest(p.read_bytes()) for p in (HERE/"bind.py",HERE/"child.py")}
    # Reuse the exact verified disposable checkout, resource limits and isolated
    # launcher. The new child consumes a plan in place of a list of node selectors.
    for uid,policy,order in itertools.product(IDS,DEFAULT,(0,1)):
        plan = design(uid,policy,order,stress[uid])
        mode = DEFAULT[policy]
        module = suite.candidate(root,uid,0,corpus()[uid][0]["files"][mode])
        check(digest(module)==matrix[uid][mode]["module"],"spliced module")
        with patch.object(suite,"HERE",HERE),patch.object(suite,"selectors",return_value=plan):
            row = suite.dispatch(root,uid,0,module,debug=True)
        print(uid,policy,order,row["status"],len(row["tests"]),len(row.get("pairs",{})),flush=True)
        check(row["status"]=="ok","collection failure")
        products.append(dict(uid=uid,policy=policy,order=order,module=digest(module),
                             plan_sha256=obj_hash(plan),driver=driver,**row))
    create(destination,gzip.compress((dump(products)+"\n").encode(),mtime=0))


def score(pairs,expected):
    counts = Counter(legacy_errors=0,new_errors=0,extra_keywords=0)
    check(pairs.keys()==expected.keys(),"pair support")
    for key,results in pairs.items():
        check(len(results)==2,"client pair")
        for client,r in enumerate(results):
            if r["status"]=="error":
                counts["exceptions"] += 1
            else:
                check(r["status"]=="ok" and type(r["added"]) is bool,"reply type")
                counts["extra_keywords"] += int(r["added"])
            if r["status"]!="ok" or dump(r["output"])!=dump(expected[key][client]):
                counts[("legacy_errors","new_errors")[client]] += 1
    return counts


def summarize(path):
    matrix,stress = inputs()
    data = path.read_bytes()
    rows = json.loads(gzip.decompress(data))
    check(len(rows)==len(IDS)*len(DEFAULT)*2,"run count")
    driver = {p.name:digest(p.read_bytes()) for p in (HERE/"bind.py",HERE/"child.py")}
    archive = {}
    for row in rows:
        u,p,o = row["uid"],row["policy"],row["order"]
        check(u in IDS and p in DEFAULT and type(o) is int and o in (0,1),"arm")
        check((u,p,o) not in archive and row["driver"]==driver,"driver identity or repeat")
        check(row["plan_sha256"]==obj_hash(design(u,p,o,stress[u])),"plan or input drift")
        ref = matrix[u][DEFAULT[p]]
        check(all(dump(row[k])==dump(v) for k,v in ref.items()),"imperfect reproduction of incumbent tests")
        archive[u,p,o] = row

    cases = {}
    summary = Counter()
    policies = {p:Counter() for p in DEFAULT}
    for uid in IDS:
        given = {k:y for k,(_,y) in fixtures(uid).items()}
        nodes = {w["node"]:w["outputs"] for w in stress[uid]}
        positions = {f"position{i}":[v,v] for i,v in enumerate(checks(uid)[0][2])}
        tests = matrix[uid][0]["tests"]
        profile = dict(calls=len(given),distinguishing=sum(dump(x)!=dump(y) for x,y in given.values()),
                       selected_tests=len(tests),called_tests=sum(v["called"] for v in tests.values()),
                       node_examples=len(nodes))
        summary.update(profile)
        cases[uid] = dict(inputs=profile,policies={})
        for policy in DEFAULT:
            row = archive[uid,policy,0]
            check(all(dump(row[k])==dump(archive[uid,policy,1][k]) for k in ("tests","pairs","stress")),
                  "order-sensitive outcomes")
            counts = score(row["pairs"],given)
            counts["test_losses"] = sum(r["result"]!="passed" for r in row["tests"].values())
            counts["joint_projects"] = int(not any(counts[k] for k in ("legacy_errors","new_errors","test_losses")))
            extra_rows = row["stress"]
            expected = nodes|positions
            check(set(extra_rows)==set(expected)|({"outer","forward"} if uid in ("U04","U10") else set()),
                  "missing stress test")
            for k,outputs in expected.items():
                for i,r in enumerate(extra_rows[k]):
                    routed = i if policy in ("optin","compat") else DEFAULT[policy]
                    check(r["status"]=="ok" and dump(r["output"])==dump(outputs[routed]),"direct witness "+k)
                    check(r["added"]==(routed!=DEFAULT[policy] and k in nodes),"explicit argument lost")
            if uid in ("U04","U10"):
                baseline = [archive[uid,p,0]["stress"]["outer"][0]["output"] for p in ("keep","global")]
                for key in ("outer","forward"):
                    observed = [r["output"] for r in extra_rows[key]]
                    counts[key+"_errors"] = sum(dump(x)!=dump(y) for x,y in zip(observed,baseline,strict=True))
            cases[uid]["policies"][policy] = dict(counts)
            policies[policy].update(counts)
    check(summary["distinguishing"]==policies["keep"]["new_errors"]==policies["global"]["legacy_errors"],
          "lower bound attainment")
    return dict(sha256=digest(data),processes=len(rows),orders_match=True,cases=cases,
                inputs=dict(summary),policies={p:dict(c) for p,c in policies.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Update the summary from the recorded receipts")
    parser.add_argument("--execute-in",type=Path,help="Run 64 sandboxed processes using a prepared package cache")
    parser.add_argument("--destination",type=Path,help="New execution archive path for independent reproduction")
    args = parser.parse_args()
    if args.execute_in:
        check(args.destination and not args.write,"specify a new --destination and omit --write")
        collect(args.execute_in,args.destination)
    else:
        check(not args.destination,"unexpected replay path")
    output = HERE/"results.json"
    result = summarize(args.destination or RAW)
    if args.write:
        output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    recorded = json.loads(output.read_bytes())
    if args.destination:
        # gzip headers can differ between systems. Compare the entire decompressed record.
        check(gzip.decompress(RAW.read_bytes())==gzip.decompress(args.destination.read_bytes()),"run drift")
        result["sha256"] = digest(RAW.read_bytes())
    check(dump(result)==dump(recorded),"summary drift")
    print(result["inputs"],result["policies"])


if __name__=="__main__":
    main()
