"""Offline counts for the two-runner crossing. Policy matches and paired changes have separate units."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ..interfaces import parse
from ..record import RUNS,build,check,create,dump,finished,lines
from .plan import (PROFILES,ARMS,BLANKS,KEYS,FILES,DESIGN,N,BLOCK,plan,schedule,contexts)

HERE = Path(__file__).resolve().parent
FIELDS = ("task","start","producer","swap","order","current","reverse","arm","iris","opal")


def observation(row,end):
    m = row["meta"]
    label = parse(end)
    mode = m['labels'].index(label) if label else None
    active = (m['iris'],m['opal'])[m['current']]
    return dict(m,mode=mode,follow=None if mode is None else int(mode==m['producer']),
                keep=None if mode is None else int(mode==m['start']),active=active,
                match=active is not None and mode is not None and (mode==m['producer'])==(active==9),
                input_tokens=end["input_tokens"])


def responses(data):
    valid = [r for r in data if r["mode"] is not None]
    decisive = [r for r in valid if r["active"] is not None]
    w = sum(r["active"] if r["follow"] else 10-r["active"] for r in decisive)
    return dict(n=len(data),valid=len(valid),follow=sum(r["follow"] for r in valid),
                keep=sum(r["keep"] for r in valid),matches=sum(r["match"] for r in data),
                decisive=sum(r["active"] is not None for r in data),
                expected_tenths=w+5*(len(valid)-len(decisive)),total_tenths=10*len(data),
                input_tokens=sum(r['input_tokens'] for r in data))


def key(m,**changes):
    x = {**m,**changes}
    return tuple(x[f] for f in FIELDS)


def paired(pairs):
    counts = Counter()
    for a,b in pairs:
        x,y = a['follow'],b['follow']
        counts["pairs"] += 1
        counts["equal_tokens"] += int(a["input_tokens"]==b["input_tokens"])
        if x is None or y is None:
            counts["unknown"] += 1
            counts["lower"] += (y or 0)-(1 if x is None else x)
            counts["upper"] += (1 if y is None else y)-(x or 0)
        else:
            counts[("neither","gain","loss","both")[x*2+y]] += 1
            counts["lower"] += y-x
            counts["upper"] += y-x
    counts["net"] = counts["gain"]-counts["loss"]
    return {name:counts[name] for name in ("pairs","neither","gain","loss","both","unknown",
                                          "net","lower","upper","equal_tokens")}


def metrics(rows):
    index = {key(r):r for r in rows}
    check(len(index)==len(rows) and len(rows)%BLOCK==0,"incomplete design")
    strata = len(rows)//BLOCK
    views = {v:[r for r in rows if r["arm"]==v] for v in ARMS+BLANKS}
    result = {"contexts":strata,"counts":{v:responses(part) for v,part in views.items()},"by_view":{}}

    for v,part in views.items():
        relatives = {}
        for name in ("swap","order","reverse"):
            relatives[name] = paired((r,index[key(r,**{name:1})]) for r in part if r[name]==0)
        if v not in ARMS:
            relatives["same_evidence_name"] = paired((r,index[key(r,current=1)]) for r in part
                                                     if r["current"]==0)
            result["by_view"][v] = relatives
            continue
        # Same log strings, opposite implications. Only the caller name changes.
        left = [r for r in part if r["iris"]!=r["opal"] and r["active"]==1]
        agreement = [r for r in part if r["iris"]==r["opal"] and r["current"]==0]
        relatives["name_conflict"] = paired((r,index[key(r,current=1-r["current"])]) for r in left)
        relatives["name_agreement"] = paired((r,index[key(r,current=1)]) for r in agreement)
        for name in ("active","other"):
            def pairs():
                for r in part:
                    field = ("iris","opal")[r["current"] ^ int(name=="other")]
                    if r[field]==1:
                        yield r,index[key(r,**{field:9})]
            relatives[name] = paired(pairs())
        agreement_rows = [r for r in part if r["iris"]==r["opal"]]
        conflict_rows = [r for r in part if r["iris"]!=r["opal"]]
        relatives["conflict"] = responses(conflict_rows)
        relatives["agreement"] = responses(agreement_rows)
        d = relatives["name_conflict"]
        if all(r["mode"] is not None for r in part):
            check(relatives["active"]["net"]-relatives["other"]["net"]==2*d["net"],
                  "factorial identity")
            check(sum(r["match"] for r in conflict_rows)==d["pairs"]+d["net"] and
                  sum(r["match"] for r in part)==len(part)//2+relatives["active"]["net"],
                  "incorrect policy count")
        grouped = Counter()
        for r in part:
            group = tuple(r[f] for f in FIELDS[:5]+("reverse",))
            grouped[group] += int(r["match"])
        check(len(grouped)==8*strata and relatives['name_conflict']['pairs']==16*strata
              and relatives['active']['pairs']==relatives['other']['pairs']==32*strata,"wrong grouping")
        relatives["all_eight"] = {"cells":len(grouped),"perfect":sum(n==8 for n in grouped.values()),
                                  "distribution":{str(i):sum(n==i for n in grouped.values()) for i in range(9)}}
        result["by_view"][v] = relatives
    result["between"] = {a+"_"+b:paired((r,index[key(r,arm=b)]) for r in views[a])
                         for a,b in [("raw","reordered"),("raw","probability"),("short","neutral")]}
    result["paired_correct"] = {}
    for v in ("reordered","probability"):
        a = Counter()
        for r in views["raw"]:
            s = index[key(r,arm=v)]
            a["both" if r["match"] and s["match"] else
              "loss" if r["match"] else "gain" if s["match"] else "neither"] += 1
        result["paired_correct"][v] = {n:a[n] for n in ("both","loss","gain","neither")}
    return result


def summary(rows):
    check(len(rows)==N,"incomplete crossing")
    return {"all":metrics(rows),
            "by_task":{task:metrics([r for r in rows if r["task"]==task]) for task in sorted({r["task"] for r in rows})},
            "by_start":{tag:metrics([r for r in rows if int(r['start']!=r['producer'])==i])
                        for i,tag in enumerate(("follow_to_keep","follow_to_switch"))}}


def replay():
    times,results = {},{}
    for k in KEYS:
        name = "crossed_"+k
        h,pairs = finished(RUNS/name)
        check((h["model"],h["manifest"])==PROFILES[k] and h["ollama"]=="0.35.0" and
              set(h["sources"])==set(FILES) and h["design"]==DESIGN,"wrong crossing")
        check(lines(build(name,h["model"],plan(k,audit=True)))==lines(r for r,_ in pairs),"changed plan")
        check(all(e["input_tokens"]+e["output_tokens"]<r["options"]["num_ctx"] for r,e in pairs),"limit")
        for i,ctx in enumerate(contexts()):
            batch = pairs[i*BLOCK:(i+1)*BLOCK]
            check({key(r["meta"])[:3] for r,_ in batch}=={ctx},"wrong context")
            times[i,name] = batch[0][1]["started_utc"],batch[-1][1]["finished_utc"]
        results[k] = summary([observation(r,e) for r,e in pairs])
    last = ""
    for pair in schedule():
        start,end = times[pair]
        check(last<=start,"unexpected service order")
        last = end
    return results


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    path = HERE/"results.json"
    results = replay()
    if args.write:
        create(path,json.dumps(results,indent=2,sort_keys=True)+"\n")
    check(dump(json.loads(path.read_bytes()))==dump(results),"changed crossing results")
    for k,values in results.items():
        print(k,[(v,values["all"]["by_view"][v]["name_conflict"]) for v in ARMS])
