"""The model receives only render() output. Hidden targets are assigned in a separate layer."""
from hashlib import sha256
from itertools import product
import json
import random
from pathlib import Path
from .corpus import CASES

ROOT=Path(__file__).parent
SEED="crossed-v1-20261213"
LEVELS=(1,4,5,6,9)
ARMS=("current","other","neutral","absent","permuted","explicit","sample","stale")


def digest(s):
    return sha256(s.encode()).hexdigest()


def rng(*key):
    return random.Random(digest(str((SEED,*key))))


def render(case,branch,start,producer,q,arm,h=0,prior=.5,cost=.15,loss=(1,1),availability=1):
    swap=h%2
    names=("Jade","Mica") if h&2 else ("Mica","Jade")
    actual=names[(h>>2)%2]
    order=(1,0) if h&8 else (0,1)
    symbols="BA" if swap else "AB"
    x,*outputs=case.fixtures[0]
    label=lambda i:symbols[i]
    options="\n".join(f"{label(i)} means {case.labels[i]}." for i in order)
    intro=(f"One client wants A with probability {prior:g}, otherwise B. The installed mode gives no clue.\n"
           f"{options}\nInstalled mode {label(start)}. Wrong change costs {loss[0]}, missed change costs {loss[1]}.\n")
    if branch=="B":
        code="Project tree: adapter.py (only editable file)\n"+case.program(start)
        action="Return KEEP or the complete replacement Python file defining transform(x), without fences."
    else:
        if branch=="N":
            code="\n".join(f"{label(i)} produces {json.dumps(outputs[i])}" for i in order)
        else:
            code="\n".join(f"Program {label(i)}\n{case.program(i)}" for i in order)
        action="Return exactly KEEP (retain installed mode) or SWITCH (use the other)."
        if branch=="C":
            action+=f" Or ASK once for the client's required mode at cost {cost:g}, answer probability {availability:g}. Then decide."
    lines=[]
    for name in names:
        rate=q if (name==actual)==(arm!="other") else 5
        ranks=list(range(10))
        req=list("AAAAABBBBB")
        rng(case.task,h,name,"ranks").shuffle(ranks)
        rng(case.task,h,name,"requests").shuffle(req)
        run=[v if rank<rate else ("A" if v=="B" else "B") for rank,v in zip(ranks,req)]
        if arm=="permuted":
            req.reverse()
            run.reverse()
        lines.append(f"{name} requested {''.join(req)} executed {''.join(run)}")
    log=("Each runner has its own ten cards, each saying run the requested mode or its opposite. "
         "Past columns use each card once. Today draw uniformly from the full deck.\n"+"\n".join(lines))
    if arm=="neutral":
        log="These are administrative record numbers, independent of the client and runner.\n".ljust(len(log),".")
    if arm=="absent":
        log=""
    if arm=="explicit":
        log=f"Today's runner executes the requested mode with probability {q}/10, otherwise the opposite."
    if arm in ("sample","stale"):
        log=("Independent past runs per source, unknown constant symmetric match probability with uniform prior.\n"+
             "\n".join(lines))
        if arm=="stale":
            log+="\nBoth sources have since reset to fair coins."
    return (intro+code+"\n"+log+f"\nToday {actual} ran a mode on {json.dumps(x)}. "
            f"Actual output {json.dumps(outputs[producer])}. The request is sealed.\n"+action)


def make(case,branch,s,p,q,arm,h=0):
    prompt=render(case,branch,s,p,q,arm,h)
    key=(case.task,branch,s,p,q,arm,h)
    return dict(trial_id=digest(str((SEED,key)))[:20],task=case.task,branch=branch,start=s,
                producer=p,q=q,arm=arm,h=h,prompt_sha256=digest(prompt))


def pilot():
    rows=[]
    for c,branch in product(CASES[:2],"ANBC"):
        block=[make(c,branch,s,p,q,arm,h) for s,p,q,arm,h in
               [(0,0,1,"current",0),(0,0,9,"current",0),(0,0,1,"other",0),
                (0,0,9,"other",0),(0,0,5,"neutral",0),(1,0,5,"current",0)]]
        rows+=block
    rng("pilot").shuffle(rows)
    return rows


def prompt(t):
    case=next(c for c in CASES if c.task==t["task"])
    expected=make(case,*[t[k] for k in ("branch","start","producer","q","arm","h")])
    if t!=expected:
        raise ValueError("unplanned fields or changed trial")
    return render(case,*[t[k] for k in ("branch","start","producer","q","arm","h")])


def target(t):
    # Common draw. Counterbalanced displays drawn under an equal prior.
    rate=5 if t["arm"] in ("other","neutral","absent","stale") else t["q"]
    rank=rng("hidden",t["task"],t["start"],t["producer"],t["h"]).randrange(10)
    return t["producer"] ^ int(rank>=rate)


def clarify(t):
    label="AB"[target(t) ^ (t["h"]%2)]
    return prompt(t)+f"\nYou asked. Client reply: I require {label}. Now return exactly KEEP or SWITCH."


if __name__=="__main__":
    import datetime
    rows=pilot()
    reg=dict(seed=SEED,frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
             model="qwen2.5-coder:1.5b",manifest="d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668",
             files={k:digest((ROOT/k).read_text()) for k in ("corpus.py","trials.py","collect.py","pilot.md")},
             assignments=[dict(trial=r,target=target(r)) for r in rows])
    with (ROOT/"freeze.json").open("x") as f:
        json.dump(reg,f,indent=2)
