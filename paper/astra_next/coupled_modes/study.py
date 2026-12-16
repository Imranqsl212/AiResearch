"""Post hoc pairing of two choices and two delivered edits at exactly opposite evidence levels."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
import gzip
import json

from ..record import ROOT, RUNS, check, create, finished
from ..mailbox_control.study import available
from ..js_transfer.grade import unseal
from ..js_grading.libraries import BY_CASE

PATH = Path(__file__).with_name("results.json")


def keys(language):
    if language=="js":
        return {"raw_1","posterior_1"}
    check(language=="py","unknown language")
    return {"confirmed_0"}|{f"{v}_{x}" for v,x in product(("raw","count","posterior"),(1,4))}


def files(language,k):
    if language=="py":
        x = json.loads(gzip.decompress((ROOT/"transfer/grades.json.gz").read_bytes()))
        raw = json.loads((ROOT/"mechanical/controls.json").read_bytes())
        controls = {(r["uid"],r["start"]):r for r in raw["rows"]}
        return "transfer_"+k,x["profiles"][k],lambda c:available(controls,c,"unique")
    y = unseal(gzip.decompress((ROOT/f"js_transfer/grades_{k}.json.gz").read_bytes()))
    controls = unseal(gzip.decompress((ROOT/"js_handoff/controls.json.gz").read_bytes()))["results"]
    def changeable(c):
        uid,start,_ = c
        d = controls[f"{uid}/{start}"]
        check(d["primary"]==(start if d["declined"] else 1-start),"different toggle")
        return not d["declined"]
    return "js_transfer_"+k,y["grades"],changeable


def index(pairs,grades,language):
    check(len(pairs)==len(grades)==(2160 if language=="py" else 560),"pairing roster")
    IDs = {g["trial_id"]:g for g in grades}
    check(len(IDs)==len(pairs),"duplicate receipt")
    out = defaultdict(lambda:defaultdict(dict))
    for row,end in pairs:
        m = row["meta"]
        g = IDs.pop(row["trial_id"])
        check(end["trial_id"]==row["trial_id"] and all(m[j]==g[j] for j in m),
              "grade metadata")
        v,mode,p,s = m["view"],m["mode"],m["producer"],m["start"]
        if mode not in ("one","edit") or v=="masked":
            continue
        if v=="confirmed":
            if language=="js":
                continue
            check(m["confirmation"] in (0,1),"missing order")
            w = 10*int(m["confirmation"]==p)
        else:
            w = m["n"]
            if w==5:
                continue
            check(w in (1,4,6,9) and m["confirmation"] is None,"unknown evidence")
        slot = mode,int(w>5)
        context = m["uid"],s,p
        cell = out[f"{v}_{min(w,10-w)}"][context]
        check(slot not in cell,"duplicate assignment")
        choice = g["joint"] if g["valid"] else s
        if mode=="one":
            check(g["valid"] and choice in (0,1) and
                  json.loads(end["response"])==dict(answer=m["labels"][choice]),"invalid mode choice")
        cell[slot] = dict(grade=choice,response=end["response"],labels=m["labels"],trial=row["trial_id"])
    check(not IDs and sorted(out)==sorted(keys(language)),"unexpected pair group")
    expected = {(task,i,j) for task,_,_ in out["raw_1"] for i,j in product(range(2),repeat=2)}
    check(len(expected)==(40 if language=="py" else 56) and all(
          set(d)==expected for d in out.values()),"missing task or context")
    return out


def pair(ctx,cell,possible):
    uid,s,p = ctx
    check(set(cell)==set(product(("one","edit"),range(2))) and
          len({a["labels"] for a in cell.values()})==1,"context changed")
    def actions(mode):
        return "".join("-" if g is None else "F" if g==p else "I"
                       for g in (cell[mode,i]["grade"] for i in range(2)))
    e = actions("edit")
    o = actions("one")
    same = cell["edit",0]["response"]==cell["edit",1]["response"]
    check(not same or e[0]==e[1],"equal text different outcome")
    return dict(task=uid,installation=s,producer=p,switch=possible,one=o,edit=e,same=same,
                tool=o if possible else ("FF" if s==p else "II"),
                trials=[cell[m,i]["trial"] for m,i in product(("one","edit"),range(2))])


def value(rows,mode,n):
    correct = wrong = unavailable = weighted = 0
    for row in rows:
        for action,goal in zip(row[mode],"IF",strict=True):
            if action=="-":
                unavailable += 1
            elif action==goal:
                correct += 1
                weighted += 10-n
            else:
                wrong += 1
                weighted += n
    check(correct+wrong+unavailable==2*len(rows) and
          weighted==10*len(rows)-5*unavailable+(5-n)*(correct-wrong),"success identity")
    return dict(success=weighted,right=correct,wrong=wrong,failed=unavailable,
                net=correct-wrong,classes=dict(Counter(r[mode] for r in rows)))


def bounds(rows,left,right,block):
    """Tight min/max intersection preserving the two counts in each specified block."""
    blocks = defaultdict(list)
    for r in rows:
        blocks[block(r)].append(r)
    lo = actual = hi = 0
    for group in blocks.values():
        x = sum(left(r) for r in group)
        y = sum(right(r) for r in group)
        lo += max(0,x+y-len(group))
        hi += min(x,y)
        actual += sum(left(r) and right(r) for r in group)
    check(lo<=actual<=hi,"intersection")
    return [lo,actual,hi]


def summary(rows,n):
    N = len(rows)
    check(N and n in (0,1,4),"empty or unpaired presentation")
    good = lambda r:r["one"]=="IF"
    switch = lambda r:r["tool"]=="IF"
    reverse = lambda r:r["tool"]=="FI"
    same = lambda r:r["same"]
    edit = lambda r:r["edit"]=="IF"
    D = sum(not same(r) for r in rows)
    T = sum(switch(r) for r in rows)
    B = sum(reverse(r) for r in rows)
    H = sum(switch(r) and same(r) for r in rows)
    M = sum(not switch(r) and not same(r) for r in rows)
    ceiling = 10*N+(10-2*n)*D
    scores = {mode:value(rows,mode,n) for mode in ("one","tool","edit")}
    check(scores["edit"]["success"]<=ceiling and
          scores["tool"]["success"]-ceiling==(10-2*n)*(T-D-B)==(10-2*n)*(H-M-B),
          "impossible decoder gap")
    observed = [r for r in rows if good(r)]
    a = dict(all=N,one=len(observed),edit=sum(map(edit,rows)),both=sum(map(edit,observed)),
             repeat=sum(map(same,observed)),one_tool=T,
             decoder_tool=sum(not same(r) and r["switch"] for r in observed),distinct=D)
    def ranges(block):
        return dict(repeat=bounds(rows,good,same,block),both=bounds(rows,good,edit,block),
                    silent_tool=bounds(rows,switch,same,block))
    return dict(counts=a,score=scores,ceiling=ceiling,silent_tool=H,other_distinct=M,
                reversed_tool=B,pooled=ranges(lambda r:0),tasks=ranges(lambda r:r["task"]),
                joint={k:dict(v) for k,v in nested(rows).items()})


def nested(rows):
    table = defaultdict(Counter)
    for r in rows:
        table[r["one"]][r["edit"]] += 1
    return table


def collect():
    out = {}
    seen = set()
    for language,k in product(("py","js"),"tg"):
        name,grades,possible = files(language,k)
        _,events = finished(RUNS/name)
        groups = index(events,grades,language)
        parts = {}
        for key,g in groups.items():
            n = int(key[-1])
            rows = [pair(ctx,g[ctx],possible(ctx)) for ctx in sorted(g)]
            for row in rows:
                check(not seen.intersection(row["trials"]),"reused assignment")
                seen.update(row["trials"])
            packages = {}
            for d in rows:
                packages.setdefault(BY_CASE.get(d["task"],d["task"]),[]).append(d)
            parts[key] = dict(**summary(rows,n),rows=rows,
                packages={name:summary(items,n)["counts"] for name,items in packages.items()})
        out[language+"_"+k] = parts
    check(len(seen)==3136,"paired call count")
    return out


if __name__=="__main__":
    p = ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--write",action="store_true")
    z = collect()
    text = json.dumps(z,sort_keys=True,indent=2)+"\n"
    if p.parse_args().write:
        create(PATH,text)
    check(PATH.read_text()==text,"paired response drift")
    for k,groups in z.items():
        for v,y in sorted(groups.items()):
            print(k,v,*y["counts"].values(),y["tasks"]["repeat"],y["tasks"]["both"])
