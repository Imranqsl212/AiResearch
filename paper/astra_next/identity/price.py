"""How much could a fixed rule pay for version metadata instead of asking?"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
import json

from ..identity_audit.check import audit, facts
from ..record import check, create, dump, finished, frozen
from .design import HERE, ROSTERS
from .score import target, responses

RATES = (1,9)


def unit(correct,wrong,invalid,count,fee=3):
    check(all(type(x) is int and x>=0 for x in (correct,wrong,invalid,count))
          and 0< count and correct+wrong+invalid<=count,"response counts")
    outside = correct+wrong+invalid
    action_cost = correct+9*wrong+10*invalid
    saved = fee*outside-action_cost
    return dict(n=count,correct=correct,wrong=wrong,invalid=invalid,ask=count-outside,
                saving=saved,free_gain=str(F(saved,count)),value=4*(correct-wrong),
                break_even_ask=str(F(action_cost,outside)) if outside else None)


def envelope(gains):
    """Minimum fee ceiling across the two rates after deleting k common roots."""
    check(set(gains)==set(RATES) and set(gains[1])==set(gains[9]) and gains[1],"project set")
    n = len(gains[1])
    order = {q:sorted(r,key=lambda p:(-r[p],p)) for q,r in gains.items()}
    out = []
    for k in range(n):
        values = {q:sum(d[p] for p in order[q][k:]) for q,d in gains.items()}
        q = min(values,key=values.get)
        cut = order[q][:k]
        check(values[q]==min(sum(v for root,v in d.items() if root not in cut) for d in gains.values()),
              "common cut")
        out.append(dict(k=k,fee_below=str(F(values[q],4*(n-k))),q=q,remove=cut))
    return out


def saving(counts):
    return unit(counts["correct"],counts["wrong"],counts["invalid"],sum(counts.values()))


def analyze(pairs):
    check(len(pairs)==812 and all(e is not None for _,e in pairs),"need complete schedule")
    ref = audit((r["prompt"],e) for r,e in pairs)["stamp"]
    groups = {q:{} for q in RATES}
    for r,e in pairs:
        m = r["meta"]
        if m["view"]!="shared_visible":
            continue
        y = responses(r,e)["model"]
        key = ("invalid" if y is None else "ask" if y=="ASK" else
               "correct" if target(m)==y else "wrong")
        groups[m["q"]].setdefault(m["root"],Counter())[key] += 1
    results,gains = {},{}
    for q,root in groups.items():
        a = saving(sum(root.values(),Counter()))
        check(len(root)==29 and all(sum(c.values())==4 for c in root.values()),"wrong root frame")
        means = {p:saving(c)["saving"] for p,c in root.items()}
        independent = ref["by_q"][q]
        check(sum(means.values())==a["saving"]==348-independent["actual"]
              and a["value"]==independent["difference"]
              and (a["saving"]>0)==independent["verdict"],"independent tag scores")
        gains[q] = means
        results[str(q)] = dict(**a,by_root=means,profitable=sum(v>0 for v in means.values()))
    worst = envelope(gains)
    check((F(worst[0]["fee_below"])>0)==ref["verdict"],"free fee verdict")
    cutoff = next((x["k"] for x in worst if F(x["fee_below"])<=0),None)
    return dict(by_rate=results,both_roots=sorted(p for p in gains[1] if min(gains[q][p] for q in RATES)>0),
                deletions_to_nonpositive=cutoff,envelope=worst)


def examples(rows):
    out = {}
    for name in ("oracle","copy","sparse","a_only","ask"):
        pairs = []
        for row in rows:
            m = row["meta"]
            stamp = facts(row["prompt"])
            public = stamp["shared"] and stamp["tag"]=="A"
            sparse = public and stamp["background"]=="A" and "\nCurrent return = false\n" in row["prompt"]
            answer = "ASK"
            if name=="oracle" or name=="sparse" and sparse or name=="a_only" and public:
                answer = target(m)
            if name=="copy" and stamp["tag"]!="?":
                answer = stamp["tag"]
            pairs.append((row,dict(status="received",finish="stop",response=dump(dict(answer=answer)))))
        out[name] = analyze(pairs)
    return out


def readout(data):
    return {name:(o["envelope"][0]["fee_below"],o["envelope"][1]["fee_below"],
                  len(o["both_roots"]),o["deletions_to_nonpositive"]) for name,o in data.items()}


def run(sealed=False,write=False):
    if sealed:
        data = {p:analyze(finished(ROSTERS/("identity_"+p))[1]) for p in "gt"}
        path = HERE/"prices.json"
        raw = (json.dumps(data,sort_keys=True,allow_nan=False,indent=2)+"\n").encode()
        if write:
            create(path,raw)
        check(path.read_bytes()==raw,"pricing drift")
    else:
        check(not write,"writing requires sealed responses")
        data = examples(frozen(ROSTERS/"identity_g")[1])
        check(readout(data)==dict(oracle=("2","2",29,None),copy=("-6","-6",0,0),
              sparse=("1/58","0",1,1),a_only=("1","1",29,None),ask=("0","0",0,0)),
              "price controls")
    return readout(data)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    cli.add_argument("--sealed",action="store_true")
    print(dump(run(**vars(cli.parse_args()))))
