"""Test two unlabelled implementations against real packages and paired client calls."""
from argparse import ArgumentParser
from collections import Counter
from pathlib import Path
import gzip
import json

from ..extra_checks.material import references
from ..independent.boundary import SIZE
from ..record import check, digest, dump, obj_hash
from ..transfer.checks import corpus, excerpt, wrapped
from ..transfer.grade import Bank, grade
from .selector import source
from .study import HERE, IDS, fixtures, inputs

RAW = HERE/"controls.json.gz"
OUTPUT = HERE/"controls.json"


def outcomes(outputs,targets):
    check(len(outputs)==len(targets),"call count")
    counts = Counter(calls=len(outputs),legacy_errors=0,new_errors=0,neither=0,disagreements=0)
    for y,(a,b) in zip(outputs,targets,strict=True):
        old = dump(y)!=dump(a)
        new = dump(y)!=dump(b)
        counts.update(legacy_errors=old,new_errors=new,neither=old and new,disagreements=dump(a)!=dump(b))
    return counts


def batch(uid, text, requests, bank):
    entry = corpus()[uid][0]["entry"]
    program = text.rstrip()+"\n\ndef transform(batch):\n    return ["+entry+"(*args, **options) for args,options in batch]\n"
    out = []
    for i in range(0,len(requests),SIZE):
        xs = requests[i:i+SIZE]
        r = bank(program,xs)
        check(r["status"]=="ok" and len(r["output"])==len(xs),"batch failure "+uid+" "+str(i))
        out.extend(r["output"])
    return out


def decimals(uid,witnesses,grid,actual,bank):
    related = [x for x,_ in fixtures(uid).values()]+grid+[[w["args"],w["kwargs"]] for w in witnesses]
    forms = {x[0][0] for x in related if isinstance(x[0][0],str)}
    names = list(map(str,range(10,100)))
    predictions = {r:batch(uid,text,[[[n],{}] for n in names],bank) for r,text in actual.items()}
    seen, fresh, examples = {},{},{}
    for i,n in enumerate(names):
        pair = [int(n,10),int(n,16)]
        conditions = [int(n)%6==0,n[0]!=n[1] and n[1]!="0"]
        expected = [pair[int(not pick)] for pick in conditions]
        observed = [predictions[rule][i] for rule in ("A","B")]
        check(dump(observed)==dump(expected) and pair[0]!=pair[1],"decimal prediction")
        table = seen if n in forms else fresh
        table[n] = observed
        if n in ("13","60"):
            check(n not in seen and observed[0]!=observed[1],"missing counterexample")
            examples[n] = observed
    def summary(d):
        return dict(calls=len(d),differences=[k for k,(a,b) in d.items() if a!=b])
    return dict(any_related_input=summary(seen),unseen_value=summary(fresh),witnesses=examples)


def assess(uid,rule,bank,matrix,grid,other):
    # The diagnostic has its own identifier and no entry in any model stream.
    submission = source(uid,rule)
    row = dict(trial_id=f"authored-{uid}-{rule}",meta=dict(mode="edit",uid=uid,start=0))
    end = dict(finish="stop",response="```python\n"+submission+"```")
    result = grade(row,end,bank)
    text = excerpt(uid,0,submission)
    check(result["valid"] and result["details"]["file"]==digest(text),"control admission")
    key = obj_hash([uid,0,text])
    integrated = bank.used["trees"][key]
    tests = integrated["tests"]
    legacy = matrix[uid][0]["tests"]
    check(integrated["status"]=="ok" and set(tests)==set(legacy),"missing selected test")
    check(all(x["result"]=="passed" for x in legacy.values()),"failed baseline")
    calls = list(fixtures(uid).values())
    observed = [bank(wrapped(uid,text),x) for x,_ in calls]
    check(all(r["status"]=="ok" for r in observed),"call failed")
    paired = outcomes([r["output"] for r in observed],[y for x,y in calls])
    boundary = batch(uid,text,grid,bank)
    extra = outcomes(boundary,other)
    summary = dict(tests=len(tests),passed=sum(t["result"]=="passed" for t in tests.values()),
                   reached=sum(t["called"] for t in tests.values()),
                   changes_in_reach=sum(tests[k]["called"]!=v["called"] for k,v in legacy.items()),
                   joint=result["joint"],file=digest(text),module=integrated["module"],
                   calls=paired,additional=extra)
    return summary,text,boundary


def study(root,folder):
    check(digest((HERE/"CONTROL.md").read_bytes())=="8aee61b12b04d9eedbb970a748d7bf824ca96063ef38a77b3db2486417e7ba4f",
          "control design")
    matrix,nodes = inputs()
    labels = references()
    if root:
        folder.mkdir(parents=True,exist_ok=False)
        bank = Bank(root,folder/"controls.json.gz")
        bank.storage = folder/"cache"
        bank.storage.mkdir()
    else:
        bank = Bank(receipt=RAW)
    cases,totals = {},{}
    for rule in ("A","B"):
        totals[rule] = dict(projects=Counter(),calls=Counter(),additional=Counter())
    for uid in IDS:
        grid,other = labels[uid]
        cases[uid] = {}
        actual,predictions = {},{}
        for rule in ("A","B"):
            z,text,new = assess(uid,rule,bank,matrix,grid,other)
            cases[uid][rule] = z
            actual[rule],predictions[rule] = text,new
            summary = totals[rule]
            for name in ("calls","additional"):
                summary[name].update(z[name])
            summary["projects"].update(tests=z["tests"],passed=z["passed"],reached=z["reached"],
                                       changes_in_reach=z["changes_in_reach"],switch=z["joint"]==1,
                                       all_passed=z["tests"]==z["passed"] and z["calls"]["new_errors"]==0)
        cases[uid]["different_on_grid"] = sum(dump(x)!=dump(y) for x,y in zip(*predictions.values(),strict=True))
        if uid=="U06":
            cases[uid]["two_digits"] = decimals(uid,nodes[uid],grid,actual,bank)
        else:
            check(actual["A"]==actual["B"] and cases[uid]["different_on_grid"]==0,"variant scope")
    stats = bank.close()
    receipt = obj_hash(json.loads(gzip.decompress(bank.receipt.read_bytes())))
    return dict(receipts=stats,execution_sha256=receipt,cases=cases,totals=totals)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--execute-in",type=Path,help="Mac package cache for isolated execution")
    parser.add_argument("--destination",type=Path,help="Fresh directory outside the distribution")
    parser.add_argument("--write",action="store_true",help="Write summary from the stored controls")
    a = parser.parse_args()
    check(bool(a.destination)==bool(a.execute_in) and not (a.write and a.destination),"check paths")
    r = study(a.execute_in,a.destination)
    print(dump(r["totals"]))
    print(dump(r["cases"]["U06"]["two_digits"]))
    if a.write:
        OUTPUT.write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    if not a.destination or OUTPUT.exists():
        check(dump(r)==dump(json.loads(OUTPUT.read_bytes())),"changed control")


if __name__=="__main__":
    main()
