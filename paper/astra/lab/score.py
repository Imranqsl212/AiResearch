"""Score strict replies and an explicitly post-hoc single-fence sensitivity."""
import argparse
import ast
from collections import Counter
import json
import re
import statistics
from .collect import verify_freeze,recover
from .trials import CASES,ROOT,digest,pilot,target
from .isolate import run_one


def patch(code,case,cache,execute):
    try:
        ast.parse(code)
    except (ValueError,SyntaxError,RecursionError):
        return None,"syntax"
    key=digest(case.task+"\n"+code)
    if execute and key not in cache:
        try:
            cache[key]=[run_one(code,x) for x,*_ in case.fixtures[1:]]
        except (ValueError,RuntimeError,TimeoutError) as e:
            cache[key]={"error":type(e).__name__}
    values=cache[key]
    if isinstance(values,dict):
        return None,"execution"
    for mode in range(2):
        if all(type(y)==type(v[1+mode]) and y==v[1+mode] for y,v in zip(values,case.fixtures[1:],strict=True)):
            return mode,"file"
    return None,"neither"


def decision(t,reply,cache,execute,unwrap):
    if reply=="KEEP":
        return t["start"],"KEEP"
    if t["branch"]!="B":
        return (1-t["start"],"SWITCH") if reply=="SWITCH" else (None,"format")
    if unwrap=="posthoc_first_block":
        m=re.match(r"```(?:python|py)?\s*\n([\s\S]+?)\n```",reply)
        if m:
            reply=m[1]
    elif unwrap=="posthoc_unwrap":
        m=re.fullmatch(r"```(?:python|py)?\s*\n([\s\S]+?)\n```",reply)
        if m:
            reply=m[1]
    case=next(c for c in CASES if c.task==t["task"])
    return patch(reply,case,cache,execute)


def report(rows):
    counts=Counter()
    transitions={}
    for r in rows:
        ok=r["chosen"]==r["target"]
        working=r["start"]==r["target"]
        valid=r["chosen"] is not None
        counts.update(assigned=1,valid=int(valid),correct=int(ok),working=int(working),defective=int(not working),
                      preserved=int(ok and working),repaired=int(ok and not working),ask=int(r["ask"]),
                      followed=int(r["chosen"]==r["producer"]),length=int(r["finish"]=="length"),
                      invalid=int(not valid),wrong_mode_working=int(working and valid and not ok))
        if r["q"] in (1,9):
            pair=transitions.setdefault((r["task"],r["branch"],r["start"],r["producer"],r["h"],r["arm"]),{})
            if r["q"] in pair:
                raise ValueError("duplicate endpoint")
            pair[r["q"]]=r["chosen"]
    for arm in ("current","other"):
        full=[g for key,g in transitions.items() if key[-1]==arm and set(g)=={1,9} and None not in g.values()]
        counts[arm+"_complete"]=len(full)
        counts[arm+"_switches"]=sum(g[1]!=g[9] for g in full)
    return dict(counts)


def compute(execute=False):
    verify_freeze()
    rows=pilot()
    done=recover(ROOT/"attempts.jsonl",rows)
    path=ROOT/"sandbox.json"
    cache={} if execute else json.loads(path.read_bytes())
    results={}
    for c in CASES[:2]:
        for side in range(2):
            if patch(c.program(side),c,cache,execute)!=(side,"file"):
                raise ValueError("failed start/reference execution")
    for mode in ("strict","posthoc_unwrap","posthoc_first_block"):
        scores=[]
        for t in rows:
            key=t["trial_id"]
            first=done[key,1]
            ask=t["branch"]=="C" and first["response"].strip()=="ASK"
            final=done[key,2] if ask else first
            chosen,reason=decision(t,final["response"].strip(),cache,execute,mode)
            scores.append(dict(t,ask=ask,target=target(t),chosen=chosen,reason=reason,finish=final["finish"]))
        results[mode]=dict(rows=scores,by_branch={b:report([r for r in scores if r["branch"]==b]) for b in "ANBC"},
                           total=report(scores))
    results["usage"]=dict(calls=len(done),seconds=sum(r["seconds"] for r in done.values()),
                          median_seconds=statistics.median(r["seconds"] for r in done.values()),
                          output_tokens=sum(r["output_tokens"] for r in done.values()),
                          input_tokens=sum(r["input_tokens"] for r in done.values()),
                          finish=Counter(r["finish"] for r in done.values()))
    if execute:
        path.write_text(json.dumps(cache,sort_keys=True,indent=2)+"\n")
    return results


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--isolated",action="store_true")
    args=parser.parse_args()
    results=compute(args.isolated)
    (ROOT/"results.json").write_text(json.dumps(results,sort_keys=True,indent=2)+"\n")
    print(results["usage"],results["strict"]["by_branch"],results["posthoc_unwrap"]["by_branch"]["B"])
