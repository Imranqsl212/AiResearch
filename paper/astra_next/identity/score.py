"""Expected loss and invariance with one additional bit of provenance."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
import json

from ..interfaces import parse
from ..record import check,create,dump,finished
from .design import ACTIONS,CELLS,HERE,N,ROSTERS,verify
from .run import chronology,ready

METHODS = ("model","fallback","ask","first","follow","use_q","presence","ideal")
EFFECTS = ("shared_gain","distinct_gain","interaction")


def target(m):
    producer = m["producer"]
    if producer is None:
        return "ASK"
    return producer if m["q"]==9 else ("A" if producer=="B" else "B")


def loss(m,choice):
    if choice is None:
        return 10
    check(choice in ACTIONS,"unknown decision")
    if choice=="ASK":
        return 3
    if m["producer"] is None:
        return 5
    return 1 if choice==target(m) else 9


def responses(row,event):
    m = row["meta"]
    check(event["status"]=="received","unresolved response")
    result = parse(event,labels=ACTIONS)
    visible = m["tag"]!="?"
    return dict(model=result,fallback=result or "ASK",ask="ASK",first="A",
                follow=m["tag"] if visible else "ASK",use_q=target(m) if visible else "ASK",
                presence="A" if m["view"]=="shared_hidden" else "ASK",ideal=target(m))


def scale(m):
    return 2 if m["producer"] is None else 1


def counts(moves):
    out = Counter()
    for m,y in moves:
        w = scale(m)
        out["calls"] += 1
        out["weight"] += w
        out["ask"] += y=="ASK"
        out["hits"] += y==target(m)
        out["invalid"] += y is None
        out["cost"] += w*loss(m,y)
    check(out["weight"]>0,"empty")
    return dict(out,mean=str(F(out["cost"],out["weight"])))


def effects(c):
    h,t,d,e = (F(c[k]["mean"]) for k in CELLS)
    return dict(zip(EFFECTS,map(str,(h-t,d-e,h-t-d+e)),strict=True))


def groups(moves):
    cells = {v:counts([(m,y) for m,y in moves if m["view"]==v]) for v in CELLS}
    check(len({c["weight"] for c in cells.values()})==1,"unequal logical cells")
    return dict(cells=cells,effects=effects(cells))


def edges(moves):
    cells = {(m["case"],m["view"],m["q"],m["background"],m["producer"]):(m,y) for m,y in moves}
    check(len(cells)==len(moves),"duplicate condition")
    pairs = {"q":Counter(),"background":Counter(),"active":Counter()}
    for (k,v,q,g,t),(m,y) in cells.items():
        links = {}
        if q==1:
            links["q"] = k,v,9,g,t
        if g=="A":
            links["background"] = k,v,q,"B",t
        if v=="shared_visible" and t=="A":
            links["active"] = k,v,q,g,"B"
        for edge,key in links.items():
            n,z = cells[key]
            valid = y is not None and z is not None
            both = y==target(m) and z==target(n)
            flip = target(m)!=target(n)
            check(flip==(edge=="active" or edge=="q" and v!="shared_hidden"),"counterfactual")
            c = pairs[edge]
            c["pairs"] += 1
            c["both_valid"] += valid
            c["optimal_changes"] += flip
            c["changed_valid"] += valid and y!=z
            c["both_optimal"] += both
    return pairs


def content(moves):
    """Re-score each shared visible pair against the other tag as well."""
    tagged = {}
    answers = {}
    for m,y in moves:
        k = (m["case"],m["background"])
        if m["view"].startswith("shared"):
            answers.setdefault(k,[]).append(y==target(m))
        if m["view"]=="shared_visible":
            tagged[k,m["q"],m["tag"]] = m,y
    result = {}
    for q in (1,9):
        total = exchanged = 0
        for k in answers:
            a,x = tagged[k,q,"A"]
            b,y = tagged[k,q,"B"]
            total += loss(a,x)+loss(b,y)
            exchanged += loss(a,y)+loss(b,x)
        fair = F(total+exchanged,2)
        n = 2*len(answers)
        check(fair.denominator==1,"fractional recoding")
        result[str(q)] = dict(n=n,actual=total,exchanged=exchanged,fair=int(fair),
                              value=str((fair-total)/n),passes=total<min(fair,3*n))
    cases = {k for k,bg in answers}
    check(len(answers)==2*len(cases) and all(len(v)==6 for v in answers.values()),"shared block")
    return dict(by_q=result,both=all(v["passes"] for v in result.values()),
                six=sum(all(s) for s in answers.values()),
                twelve=sum(all(answers[k,"A"]+answers[k,"B"]) for k in cases))


def bounds(pairs):
    cells = {v:Counter() for v in CELLS}
    for row,event in pairs:
        m = row["meta"]
        w = scale(m)
        c = cells[m["view"]]
        c["calls"] += 1
        c["weight"] += w
        c["missing"] += event is None
        c["unknown"] += w*(event is None)
        c["observed"] += 0 if event is None else w*loss(m,responses(row,event)["model"])
    limits = []
    for v in CELLS:
        c = cells[v]
        limits.append(tuple(F(c["observed"]+x*c["unknown"],c["weight"]) for x in (0,10)))
    def minus(a,b):
        return a[0]-b[1],a[1]-b[0]
    a = minus(*limits[:2])
    b = minus(*limits[2:])
    return dict(cells=cells,bounds={k:list(map(str,e)) for k,e in zip(
                EFFECTS,(a,b,minus(a,b)),strict=True)})


def combine(values):
    return {k:str(sum(F(o[k]) for o in values)/len(values)) for k in EFFECTS}


def summarize(pairs):
    all_methods = {name:[] for name in METHODS}
    for row,end in pairs:
        for k,y in responses(row,end).items():
            all_methods[k].append((row["meta"],y))
    complete = {k:groups(moves) for k,moves in all_methods.items()}
    controls = complete["ideal"]["effects"]
    check(controls==dict(shared_gain="2",distinct_gain="0",interaction="2"),"oracle effect")
    moves = all_methods["model"]
    projects = {}
    owners = {}
    perfect = 0
    for root in sorted({m["root"] for m,_ in moves}):
        block = [(m,y) for m,y in moves if m["root"]==root]
        check(len(block)==N,"project coverage")
        perfect += all(target(m)==y for m,y in block)
        projects[root] = groups(block)
        key = root.split("/")[1] if root.startswith("github.com/") else root
        owners.setdefault(key,[]).append(projects[root]["effects"])
    check(len(owners)==28 and len(projects)==29 and len(owners["pallets"])==2,"owner grouping")
    by_q = {str(q):groups([(m,y) for m,y in moves if m["q"]==q]) for q in (1,9)}
    deletions = {k:combine([j["effects"] for key,j in projects.items() if key!=k]) for k in projects}
    estimate = complete["model"]["effects"]
    full = bounds(pairs)["bounds"]
    check(all(full[k]==[v,v] for k,v in estimate.items()),"complete bounds")
    limits = {k:[str(f(F(d[k]) for d in deletions.values())) for f in (min,max)] for k in EFFECTS}
    return dict(all=complete,projects=projects,by_q=by_q,leave_out=deletions,
                extremes=limits,owner=combine([combine(o) for o in owners.values()]),
                edges=edges(moves),perfect_projects=perfect,content={k:content(v) for k,v in all_methods.items()},
                direction=all(F(estimate[k])>0 for k in ("shared_gain","interaction")))


def study(write=False):
    verify()
    last = ready()
    pairs = {p:finished(ROSTERS/("identity_"+p))[1] for p in "gt"}
    check(chronology(pairs,last)==2*29*N,"incomplete")
    report = {p:summarize(items) for p,items in pairs.items()}
    path = HERE/"results.json"
    wire = (json.dumps(report,sort_keys=True,ensure_ascii=False,indent=2)+"\n").encode()
    if write:
        create(path,wire)
    check(wire==path.read_bytes(),"identity replay")
    for p,r in report.items():
        print(p,dump(r["all"]["model"]),r["direction"])


if __name__=="__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--write",action="store_true")
    study(ap.parse_args().write)
