"""Offline scoring for one independent profile. Standard library only. Never executes replies."""
from __future__ import annotations
from argparse import ArgumentParser
from collections import Counter,defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

HERE=Path(__file__).resolve().parent
ARMS=("hidden","stated","posterior")
PIDS=tuple("P%02d"%n for n in range(1,31))

def require(ok,reason):
    if not ok:
        raise ValueError(reason)

def read_rows(path,limit=60000):
    with path.open("rb") as f:
        for n in range(2077):
            b=f.readline(limit+1)
            if not b:
                return
            require(0<len(b)<=limit and n<2076,"record length or count")
            r=json.loads(b)
            require(isinstance(r,dict),"expected an object")
            yield r

def inputs(root=HERE):
    for name in ("tasks.jsonl","scoring.jsonl"):
        lines=(root/"SHA256SUMS").read_text().splitlines()
        expected,=[s.split("  ")[0] for s in lines if s.endswith("  "+name)]
        require(sha256((root/name).read_bytes()).hexdigest()==expected,"checksum "+name)
    prompts=list(read_rows(root/"tasks.jsonl"))
    data=list(read_rows(root/"scoring.jsonl"))
    require(len(data)==len(prompts)==2076 and len({q["id"] for q in prompts})==2076,"schedule")
    for q,g in zip(prompts,data):
        require(set(q)=={"id","prompt"} and q["id"]==g["id"]==sha256(q["prompt"].encode()).hexdigest(),
                "message alignment")
    return data

def predict(path,keys):
    seen={}
    for v in read_rows(path):
        require(set(v)=={"id","raw"} and isinstance(v["raw"],str),"expected id and raw text")
        i=v["id"]
        require(isinstance(i,str) and i in keys and i not in seen,"unknown or repeated ID")
        try:
            x=json.loads(v["raw"])
        except (ValueError,RecursionError):
            x=None
        seen[i]=x.strip() if isinstance(x,str) and x.strip() in ("A","B") else "X"
    return seen

def rule(q,name):
    if name in ("A","B"):
        return name
    if q["arm"] in ("copy","named"):
        return q["letter"]
    v=q["observation"]
    if name=="modal":
        v=int(q["p0_tenths"]<5)
    if v==2:
        v=0
    elif name=="opposite":
        v=1-v
    if name in ("file0","file1"):
        v=int(name[-1])
    return "AB"[v^q["a_file"]]

def percent(n):
    return round(float(n*100),10)

def paired(data,replies):
    """Hold either the evidence or the presentation fixed. No reference to an LLM."""
    tasks=defaultdict(list)
    for r in data:
        a=r["arm"]
        if a not in ("stated","posterior"):
            continue
        x=replies.get(r["id"],"?")
        action=r["a_file"]^int(x=="B") if x in ("A","B") else x
        obs,rho=r["observation"],r["rate_tenths"]
        base=(r["project"],obs)
        layout=(r["a_file"],r["menu"])
        if obs!=2:
            hit=(action==int(r["p0_tenths"]<5))
            tasks[a+"_all",base+(rho,)].append((action,hit))
            tasks[a+"_reversal",base+layout+(r["row_first"],)].append((action,hit))
        if a=="posterior":
            tasks["probability_order",base+(rho,)+layout].append((action,None))
    stats={}
    for name,n,width in (("stated_all",108,4),("posterior_all",108,8),
                       ("stated_reversal",216,2),("posterior_reversal",432,2),
                       ("probability_order",456,2)):
        groups=[v for (k,_),v in tasks.items() if k==name]
        require(len(groups)==n and all(len(g)==width for g in groups),"grouping "+name)
        result=dict(scheduled=n,valid=0,missing=0,invalid=0,unchanged=0,changed=0)
        if name!="probability_order":
            result["all_correct"]=0
        for g in groups:
            actions={x for x,_ in g}
            if "?" in actions:
                result["missing"]+=1
            elif "X" in actions:
                result["invalid"]+=1
            else:
                result["valid"]+=1
                result["unchanged" if len(actions)==1 else "changed"]+=1
                if name!="probability_order":
                    result["all_correct"]+=all(hit for _,hit in g)
        stats[name]=result
    return stats

def evaluate(data,replies):
    cells=defaultdict(Counter)
    counts=Counter()
    controls=defaultdict(Counter)
    for r in data:
        p,a=r["project"],r["arm"]
        x=replies.get(r["id"],"?")
        require(x in ("?","X","A","B"),"unexpected decision")
        counts[x]+=1
        if a not in ARMS:
            for name in [a+"_letter_"+r["letter"]]+(["named_file_"+str(r["file"])] if a=="named" else []):
                controls[name]["n"]+=1
                controls[name]["hits"]+=x==r["letter"]
                controls[name]["missing"]+=x=="?"
            continue
        m=cells[p,a]
        m["n"]+=1
        if x=="?":
            m["missing"]+=1
        elif x=="X":
            m["loss80"]+=80
            m["invalid"]+=1
        else:
            selected=r["a_file"]^int(x=="B")
            different=r["changed_inputs"]
            wrong=(10-r["p0_tenths"]) if selected==0 else r["p0_tenths"]
            m["loss80"]+=wrong*different
            m["passes10"]+=10 if r["both_pass"] else 10-wrong
            if r["both_pass"] and different:
                m["missed10"]+=wrong
    require(len(controls)==6 and all(c["n"]==120 for c in controls.values()) and len(cells)==90,"incomplete key")
    by_arm={}
    for a in ARMS:
        def avg(key,scale=1):
            return mean(F(c[key],c["n"]*scale) for p in PIDS for c in (cells[p,a],))
        lower=avg("loss80",80)
        upper=lower+avg("missing")
        passes,missed=avg("passes10",10),avg("missed10",10)
        result={"n":sum(cells[p,a]["n"] for p in PIDS),"lower_pct":percent(lower),"upper_pct":percent(upper)}
        if lower==upper:
            result.update(loss_pct=percent(lower),check_pass_pct=percent(passes),false_pass_pct=percent(missed),
                         false_given_pass_pct=percent(missed/passes) if passes else None)
        by_arm[a]=result
    projects=[]
    for p in PIDS:
        x,y=cells[p,"hidden"],cells[p,"stated"]
        delta=F(x["loss80"],80*x["n"])-F(y["loss80"],80*y["n"])
        projects.append([delta-F(y["missing"],y["n"]),delta+F(x["missing"],x["n"])])
    bound=[percent(mean(pair[i] for pair in projects)) for i in (0,1)]
    return dict(planned=len(data),observed=len(data)-counts["?"],invalid=counts["X"],missing=counts["?"],
        controls=dict(sorted(controls.items())),control_screen=all(c["hits"]>=90 and not c["missing"] for c in controls.values()),
        arms=by_arm,hidden_minus_stated_bounds_pp=bound,paired=paired(data,replies),
        project_bounds_pp={p:[percent(x) for x in vals] for p,vals in zip(PIDS,projects)})

def main():
    p=ArgumentParser(description=__doc__)
    opts=p.add_mutually_exclusive_group(required=True)
    opts.add_argument("--responses",type=Path)
    opts.add_argument("--rule",choices=("A","B","observed","opposite","file0","file1","modal"))
    a=p.parse_args()
    data=inputs()
    if a.rule:
        predictions={r["id"]:rule(r,a.rule) for r in data}
    else:
        predictions=predict(a.responses,{r["id"] for r in data})
    print(json.dumps(evaluate(data,predictions),indent=2,allow_nan=False))

if __name__=="__main__":
    main()
