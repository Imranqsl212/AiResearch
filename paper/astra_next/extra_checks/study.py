"""Apply an append-only sensitivity test to previously accepted Python behaviors."""
import argparse
from collections import Counter
from functools import cache
import json
from pathlib import Path
from .. import sandbox
from ..record import ROOT,RUNS,check,create,digest,dump,finished
from ..interfaces import parse
from ..transfer import checks as probes, score as patch
from ..transfer.grade import score_all, narrow
from ..clarify import score as clarify

HERE = Path(__file__).resolve().parent
POOL_SHA = "43f3d53e0aefcd6c34a066fdc8beb9b0a746322507566005e2ae3f96ec192fac"
MIN_SHA = "084922bf4c1a0a668a9a24834043294100d7ba2e2cba9ae702c8c7daf21c676f"


@cache
def extra():
    folder = ROOT/"suite_strength"
    a,b = [(folder/f).read_bytes() for f in ("witnesses.json","supplement.json")]
    check((digest(a),digest(b))==(POOL_SHA,MIN_SHA),"witness pool drift")
    pool,subset = json.loads(a),json.loads(b)
    check(set(pool)==set(subset)==set(probes.corpus()),"missing case")
    counts = Counter()
    rows = {}
    for uid,items in pool.items():
        minimal = {r["origin"]:[r["args"],r["kwargs"],r["outputs"]] for r in subset[uid]}
        check(len(minimal)==len(subset[uid]) and all(dump(items[k])==dump(v) for k,v in minimal.items()),
              "incorrect subset")
        seen = {dump(x) for _,x,_ in probes.checks(uid)}
        tests = []
        for name,(args,kwargs,targets) in items.items():
            x = [args,kwargs]
            check(len(targets)==2 and dump(x) not in seen,"duplicate or unpaired input")
            seen.add(dump(x))
            counts.update(tests=1,minimal=int(name in minimal),distinct=int(dump(targets[0])!=dump(targets[1])))
            tests.append((name,x,targets,name in minimal))
        rows[uid] = tests
    check(counts==dict(tests=68,minimal=13,distinct=18),"witness counts")
    return rows


def run_case(uid,source,y,bank):
    check(y in (0,1) and narrow(source),"ineligible program")
    program = probes.wrapped(uid,source)
    failures = []
    for name,x,targets,small in extra()[uid]:
        r = bank(program,x)
        if r["status"]!="ok" or dump(r["output"])!=dump(targets[y]):
            failures.append(dict(name=name,subset=small,status=r["status"]))
    return failures


def controls(execute):
    bank = sandbox.ReceiptBank(HERE/"controls.json.gz",execute)
    for uid,(case,_) in probes.corpus().items():
        for y,source in enumerate(case["files"]):
            check(not run_case(uid,source,y,bank),f"mismatch {uid} {y}")
    result = bank.close()
    check(result["unique_file_input_pairs"]==136,"incorrect reference count")
    return result


def tighten(grades,pairs,bank):
    ends = {row["trial_id"]:end for row,end in pairs}
    checked,failed = [],[]
    extended = []
    for g in grades:
        y = g["joint"]
        minimal = full = y
        if y is not None:
            check(g["valid"] and g["mode"]=="edit","bad original grade")
            uid,s = g["uid"],g["start"]
            answer = parse(ends[g["trial_id"]],"fence")
            source = probes.excerpt(uid,s,answer)
            check(source is not None and digest(source)==g['details']['file'],"wrong insertion")
            errors = run_case(uid,source,y,bank)
            checked.append((uid,digest(source),y))
            if errors:
                check(g["kind"]=="change","unchanged reference failed")
                full = None
                if any(e['subset'] for e in errors):
                    minimal = None
                failed.append(dict(trial=g["trial_id"],uid=uid,file=digest(source),side=y,failures=errors))
        extended.append(dict(g,tight=minimal,all_extra=full))
    return extended,dict(eligible=len(checked),unique_eligible=len(set(checked)),reclassified=failed,
                         reclassified_files=len({r["file"] for r in failed}))


def profile_patch(grades,meta):
    levels = {}
    for grade in ("joint","tight","all_extra"):
        res = patch.by_condition(grades,grade)
        levels[grade] = dict(views=res,raw_minus_masked=patch.delta(res["raw"],res["masked"]))
    for a,b in (("joint","tight"),("tight","all_extra")):
        for v,x in levels[a]["views"].items():
            y = levels[b]["views"][v]
            check(all(x[k]>=y[k] for k in ("repaired_mass","kept_mass","identified")),"credit increased")
    return dict(n=len(grades),**meta,levels=levels)


def profile_ask(data,grades,meta):
    def key(r):
        return (r["uid"],r["start"],r["confirmation"])
    views = {}
    for grade in ("joint","tight","all_extra"):
        orders = {key(g):dict(g,joint=g[grade]) for g in grades}
        check(len(orders)==40,"missing orders")
        result = {}
        for arm,m in data["arms"].items():
            # Replace outcomes solely on the implementation tickets.
            rows = [dict(row['meta'],action=act) for row,act in m]
            s = clarify.summary(rows,orders)
            result[arm] = s['implementation']
            if grade=="joint":
                check(dump(result[arm])==dump(data["baseline"][arm]),"primary replay differs")
        views[grade] = result
    return dict(n=len(grades),**meta,levels=views)


def evaluate(series,execute):
    models = score_all()["profiles"] if series=="transfer" else clarify.run()["models"]
    bank = sandbox.ReceiptBank(HERE/(series+"_checks.json.gz"),execute)
    out = {}
    for k,model in models.items():
        pairs = finished(RUNS/(series+"_"+k))[1]
        if series=="transfer":
            scores = [g for g in model if g["mode"]=="edit"]
            check(len(scores)==720,"wrong patch denominator")
            out[k] = profile_patch(*tighten(scores,pairs,bank))
        else:
            arms = {key:[(r,parse(e,labels=clarify.ACTIONS)) for r,e in pairs
                         if r["meta"]["stage"]=="decision" and r["meta"]["arm"]==key]
                    for key in clarify.PANELS}
            check(all(len(items)==200 for items in arms.values()),"missing decisions")
            data = dict(arms=arms,baseline={k:r["all"]["implementation"] for k,r in model["arms"].items()})
            out[k] = profile_ask(data,*tighten(model["tickets"],pairs,bank))
    return dict(models=out,execution=bank.close())


def report(series,execute=False):
    target = HERE/(series+".json")
    if execute:
        check(not target.exists(),"supplement already recorded")
    result = controls(execute) if series=="controls" else evaluate(series,execute)
    if execute:
        create(target,json.dumps(result,sort_keys=True,indent=2)+"\n")
    check(dump(result)==dump(json.loads(target.read_bytes())),"supplement drift")
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("series",choices=("controls","transfer","clarify"))
    parser.add_argument("--execute-isolated",action="store_true",help="Run fresh sandboxed inputs on macOS")
    a = parser.parse_args()
    d = report(a.series,a.execute_isolated)
    if a.series=="controls":
        print(d)
    else:
        for k,r in d["models"].items():
            print(k,len(r["reclassified"]),"of",r["eligible"],"additional failures")
