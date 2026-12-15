"""Orthogonal history, current output and decision-parameter interventions."""
import argparse
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path
import re

from ..priors import design as first
from ..profiles import PROFILES
from ..record import ROOT,RUNS,SEED,build,check,create,digest,dump,frozen,lines,obj_hash,trial,utc
from ..transfer import plan as base


HERE=Path(__file__).resolve().parent
ROSTERS=HERE/"rosters"
N=96
START_BEFORE="2026-12-16T06:50:00+00:00"
STOP="2026-12-16T08:35:00+00:00"
NAME="pivot-cubes-v1"
FAMILIES=tuple(first.FIELDS)
BITS=(0,1)
PCT=dict(prior=80,regression=30,miss=30,source=80,concentration=75,persistence=70)
HISTORY=re.compile(r"^Past runs ([01]{10}) \(([0-9]) matches in 10\)\.$",re.M)
VALUE=re.compile(r"^Today's exact output \(JSON\) = ([^\n]+)$",re.M)
RATE=re.compile(r"(the probability of requesting mode [AB] is 0\.)[0-9]{2}\.")
RENAME=re.compile(r"([Mm]ode )([AB])\b")


def order(items,*key):
    return sorted(items,key=lambda x:obj_hash([SEED,NAME,*key,x]))


def projects():
    return order(base.corpus(),"projects")


def schedule():
    seq=order(range(10),"rotation")
    return [(i,"pivot_"+p) for i,k in enumerate(seq) for p in ("gt" if k<5 else "tg")]


def layout(block,j):
    start=(block+j)%2
    f=FAMILIES[j]
    if f in ("regression","miss"):
        alternate=int(f=="miss")
    else:
        alternate=int(block in order(range(10),"favored",f)[:5])
    return start,start^alternate


def coordinates(m):
    return m["arm"],m["producer"],int(m["matches"]>5)


def rule(m):
    sensitive=m["arm"]==int(m["family"]=="prior")
    informative=m["producer"]^int(m["matches"]<5)
    return (informative if sensitive else m["favored"]),sensitive


def assignment(profile,block,j,arm,z,high,swap):
    uid=projects()[block]
    s,c=layout(block,j)
    family=FAMILIES[j]
    ctx=base.context(uid,s,z)
    ctx['order']=ctx['labels'][::-1] if block in order(range(10),'contract order')[:5] else ctx['labels']
    # Match the previous wording exactly. Two parameters and the history
    # layout are updated to break the schedule's predictive associations.
    raw=first._trial(ctx,profile,family,high,arm,swap)
    text=raw["prompt"]
    pct=50 if family=="prior" and arm else PCT[family]
    p0=pct if c==0 else 100-pct
    text,replaced=RATE.subn(lambda match:match[1]+f"{p0:02d}.",text)
    check(replaced==1,"prior")
    a,b=(4,6) if j<3 else (1,9)
    n=(a,b)[high]
    req,act=base.columns(uid,ctx["current"],n)
    digits="".join(str(int(x==y)) for x,y in zip(req.split(),act.split(),strict=True))[::-1]
    check(digits.count("1")==n and digits[0]=="0" and digits[-1]=="1","history layout")
    text,replaced=HISTORY.subn(f"Past runs {digits} ({n} matches in 10).",text)
    check(replaced==1,"count")
    m=dict(raw["meta"],prior0=p0,matches=n,block=block,favored=c)
    check(first.predict(m).optimal==(rule(m)[0],),"decision not strict or wrong orientation")
    return trial(text,m,raw["schema"],limit=32,ctx=4096)


def check_group(group):
    check(len(group)==len({r["prompt"] for r in group.values()})==16,"incomplete cube")
    changes=Counter()
    for key,r in group.items():
        m=r["meta"]
        check(r["options"]==group[0,0,0,0]["options"] and r["schema"]==group[0,0,0,0]["schema"],
              "different decoding")
        check(coordinates(m)+(m["swap"],)==key,"wrong cell")
        x=r["prompt"]
        target=first.predict(m).optimal
        check(target==(rule(m)[0],),"decision")
        for k in range(4):
            if key[k]:
                continue
            other=group[key[:k]+(1,)+key[k+1:]]
            y=other["prompt"]
            p=other["meta"]
            check({field for field in m if m[field]!=p[field]}==(
                  {"arm",first.FIELDS[m["family"]]}, {"producer"}, {"matches"}, {"labels","swap"})[k],
                  "unintended factor change")
            if k==0:
                check(sum(a!=b for a,b in zip(x.encode(),y.encode(),strict=True))==1,"parameter byte")
            if k==1:
                check(VALUE.sub("",x)==VALUE.sub("",y) and len(VALUE.findall(x))==1 and
                      VALUE.findall(x)!=VALUE.findall(y),"display changed more than the value")
            if k==2:
                check(HISTORY.sub("",x)==HISTORY.sub("",y) and
                      sum(a!=b for a,b in zip(x.encode(),y.encode(),strict=True))==p["matches"]-m["matches"]+1,
                      "history edit")
            if k==3:
                u,t=RENAME.subn(lambda match:match[1]+("B" if match[2]=="A" else "A"),x)
                check(u==y and t==4 and first.predict(p).optimal==target,"invalid mirror")
            else:
                changes[k,key[3]]+=int(first.predict(p).optimal!=target)
    check(changes=={(k,label):2 for k,label in product(range(3),BITS)},"wrong pivotal edge counts")


def rows(profile):
    out=[]
    for b in range(10):
        block=[]
        for j in range(6):
            group={k:assignment(profile,b,j,*k) for k in product(BITS,repeat=4)}
            check_group(group)
            block.extend(group.values())
        out.extend(order(block,profile,b))
    texts={x["prompt"] for x in out}
    check(len(out)==len(texts)==10*N and max(len(s.encode()) for s in texts)<8000,"size")
    check(texts.isdisjoint({r["prompt"] for r in frozen(RUNS/("priors_"+profile))[1]}),"prior overlap")
    for j in range(6):
        layouts=[layout(b,j) for b in range(10)]
        check(sum(s for s,c in layouts)==5,"installation balance")
        if j not in (1,2):
            check(sum(s!=c for s,c in layouts)==5,"constant choice balance")
    check(all(sum(layout(b,j)[0] for j in range(6))==3 for b in range(10)),"project balance")
    check(Counter(p[-1] for _,p in schedule()[::2])=={"g":5,"t":5},"time balance")
    check(sum(t["prompt"].splitlines()[1][5]==t["meta"]["labels"][0] for t in out)==5*N,
          "physical contract order")
    return out


def header_plan(p):
    model,manifest=PROFILES[p]
    name="pivot_"+p
    plan=build(name,model,rows(p))
    paths=set(first.SOURCES)|{"priors/replay.py","pivots/PROTOCOL.md","pivots/leakage.py",
            "pivots/old.json","pivots/design.py","pivots/score.py","pivots/run.py",
            "bridge/score.py","migrations/design.py","migrations/run.py","pivots/test_pivots.py"}
    sources={k:digest((ROOT/k).read_bytes()) for k in sorted(paths)}
    design=dict(name=NAME,projects=projects(),order=obj_hash(schedule()),start_before=START_BEFORE,stop_utc=STOP)
    check(len({x["request_sha256"] for x in plan})==10*N,"duplicate request")
    return dict(wave=name,model=model,manifest=manifest,seed=SEED,ollama="0.35.0",sources=sources,
                design=design,count=len(plan),plan_sha256=digest(lines(plan)),maximum_output_tokens=30720),plan


def verify(make=False):
    sets=[]
    for profile in "gt":
        h,plan=header_plan(profile)
        path=ROSTERS/h["wave"]
        if make:
            path.mkdir(parents=True,exist_ok=False)
            check(utc()<START_BEFORE,"launch window already closed")
            create(path/"plan.jsonl.gz",gzip.compress(lines(plan),mtime=0))
            create(path/"freeze.json",json.dumps(dict(h,frozen_utc=utc()),sort_keys=True,indent=2)+"\n")
        real,items=frozen(path)
        check(real.pop("frozen_utc")<START_BEFORE and real==h and plan==items,"wrong frozen schedule")
        sets.append({r["prompt"] for r in plan})
    check(sets[0]==sets[1],"different prompts")
    return dict(conditional=True,per_profile=len(sets[0]),unique_prompts=len(sets[0]),maximum_output_tokens=61440,
                assignments=20*N,combined=35494+20*N,combined_cap=3672704+61440)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--freeze",action="store_true")
    print(dump(verify(p.parse_args().freeze)))
