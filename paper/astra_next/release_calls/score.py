"""Replay all release behavior from receipts, without running a dependency."""
import argparse
from collections import Counter
from itertools import product
import json

from ..record import check, create, dump, digest, obj_hash
from .material import HERE, TASKS, spec
from .oracle import records, matches, RELEASES, MODES, load
from .run import read
from .variants import payload

OUTPUT = HERE/"comparison.json"
LOCK = "9944e04a134d0ea55a56c15013f1f4391d63735b593db124dbd8a45ac8d70d70"


def index(data):
    check(data["sha256"]==obj_hash(data["receipts"])==LOCK, "execution receipt digest")
    for file,expected in data["inputs"].items():
        check(digest((HERE/file).read_bytes())==expected,"execution file "+file)
    config = spec()
    table = {}
    for r in data["receipts"]:
        t = r["trial"]
        i,j,name = t["event"],t["side"],t["key"]
        p = config["versions"][i]["versions"][j]
        check(p["revision"]==t["revision"],"host version")
        if t["client"] or name=="original":
            check(p["module_sha256"]==t["source"],"unchanged installed file")
        else:
            check(t["source"]!=p["module_sha256"],"intervention")
        replay = payload(i,j,t["client"])
        check(len(replay)==t["count"]==len(r["outcomes"]) and t["batch"]==obj_hash(replay),
              "input signature")
        key = i,j,name
        check(key not in table,"duplicate")
        contexts = [(a,c["id"],c["mode"]) for a in TASKS[i] for c in records(a,RELEASES[j])]
        check(len(contexts)==len(set(contexts)), "duplicate case")
        table[key] = dict(zip(contexts,r["outcomes"],strict=True))
    return table


def study(data):
    table = index(data)
    oracle = load()["tasks"]
    size = sum(len(row) for row in table.values())
    input_n = sum(len(q["cases"]) for q in oracle.values())
    agreement = Counter()
    discrepancies = []
    for i,j in product(range(5),range(2)):
        control = table[i,j,"original"]
        for task in TASKS[i]:
            for r in records(task, RELEASES[j]):
                result = control[task,r["id"],r["mode"]]
                if matches(r["expected"],result):
                    agreement[task] += 1
                else:
                    discrepancies.append(dict(task=task,id=r["id"],mode=r["mode"],
                        side=j,predicted=r["expected"],actual=result))

    rows = []
    summary = Counter()
    examples = []
    def mismatch(got,want,task,mode):
        return [q["id"] for q in oracle[task]["cases"]
                if not matches(want[task,q["id"],mode],got[task,q["id"],mode])]

    def grade(got,base,target,k,unchanged=False):
        mode = MODES[0]
        errors = mismatch(got,target,k,mode)
        fixed = {m:mismatch(got,base,k,m) for m in MODES[1:]}
        damage = [] if unchanged else mismatch(got,base,k,mode)
        return dict(omitted_misses=errors, explicit_misses=fixed, legacy_damage=damage,
                    all_correct=not errors and not any(fixed.values()))

    for i,j in product(range(5),range(2)):
        base = table[i,j,"original"]
        target = table[i,1-j,"original"]
        for k in TASKS[i]:
            contrast = mismatch(base,target,k,"omitted")
            check(contrast,"no observed release difference")
            row = dict(task=k,installed=RELEASES[j],cases=len(oracle[k]["cases"]),
                       different=len(contrast))
            summary["switched_calls"] += len(contrast)
            for method,batch in (("keep",base),("release",target),("local",table[i,j,"local-"+k]),
                                 ("global",table[i,j,"global-"+k])):
                out = grade(batch,base,target,k,method=="local")
                row[method] = out
                summary[method+"_pass"] += out["all_correct"]
                summary[method+"_legacy_damage"] += len(out["legacy_damage"])
                summary[method+"_explicit_damage"] += sum(map(len,out["explicit_misses"].values()))
            offers = {name:grade(batch,base,target,k) for (a,b,name),batch in table.items()
                      if (i,j)==(a,b) and name.startswith("tool-"+k+"-")}
            row["tools"] = offers
            summary["tool_supported"] += bool(offers)
            summary["tool_pass"] += any(o["all_correct"] for o in offers.values())
            summary["candidates"] += len(offers)
            rows.append(row)

    checks = []
    for j in (0,1):
        base = table[1,j,"original"]
        target = table[1,1-j,"original"]
        for k in TASKS[1]:
            for method in ("local","global"):
                batch = table[1,j,method+"-"+k]
                untouched, = set(TASKS[1])-{k}
                errors = {m:mismatch(batch,base,untouched,m) for m in MODES}
                checks.append(dict(installed=RELEASES[j], changed=k, observed=untouched,
                                   policy=method, errors=errors))
                for mode,ids in errors.items():
                    if ids:
                        x = ids[0]
                        examples.append(dict(installed=RELEASES[j],method=method,
                             edited=k,caller=untouched,mode=mode,input=x,
                             before=base[untouched,x,mode],after=batch[untouched,x,mode]))
            checks.append(dict(installed=RELEASES[j], changed="both", observed=k, policy="global",
                               result=grade(table[1,j,"both"],base,target,k)))
    return dict(events=len(TASKS),directions=len(rows),inputs=input_n,
                batches=len(table),executions=size, observed_match=dict(agreement),
                all_references=sum(agreement.values())+len(discrepancies),
                differences=discrepancies, summary=dict(summary), rows=rows,
                other_callers=checks, examples=examples)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    out = study(read())
    s = json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False)+"\n"
    if args.write:
        create(OUTPUT,s)
    check(OUTPUT.read_text()==s,"release comparison")
    print(out["all_references"],len(out["differences"]),out["summary"],out["examples"])


if __name__=="__main__":
    main()
