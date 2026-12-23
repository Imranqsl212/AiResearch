"""Paired file changes, readback, direction of missed errors and exact bootstrap ranks."""
from __future__ import annotations
from argparse import ArgumentParser
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import lcm
from pathlib import Path
from random import Random
from statistics import mean

from .panel_checks import read,equivalent
from .stats import check,save

PIDS=tuple(f"P{i:02d}" for i in range(1,31))
PROFILES=("olmo","rnj","gemma")
ARMS=("hidden","stated","posterior")
AXES={"mapping":(0,),"menu":(1,),"letter_exchange":(0,1),"row":(4,)}
BOTH=(0,1)

def exact_draws(values):
    """Draw integer sums before conversion to avoid ties due to binary rounding."""
    check(len(values)==30,"30 contrasts")
    L=lcm(*(v.denominator for v in values))
    scores=[int(v*L) for v in values]
    rng=Random(20261222)
    draws=sorted(sum(scores[rng.randrange(30)] for _ in range(30)) for _ in range(10000))
    return [F(d,30*L) for d in (draws[249],draws[9749])]

def sensitivity(main,out):
    obs={(r["profile"],r["project"],r["arm"]):r for r in read(out/"enumeration.csv")}
    check(len(obs)>=270,"enumerated events missing")
    details=[]
    for pid in PIDS:
        vals=[]
        for model in PROFILES:
            l,r=[obs[model,pid,a] for a in ("hidden","stated")]
            lo=F(int(l["errors"]),int(l["comparisons"]))-F(int(r["errors"])+8*int(r["lost"]),int(r["comparisons"]))
            hi=F(int(l["errors"])+8*int(l["lost"]),int(l["comparisons"]))-F(int(r["errors"]),int(r["comparisons"]))
            vals.append((model,lo,hi))
        x={"project":pid}
        for i,k in ((1,"lower"),(2,"upper")):
            x[k]=mean(v[i] for v in vals)
            x["strict_"+k]=mean(v[i] if v[0]!="rnj" else F(-1 if i==1 else 1) for v in vals)
        details.append(x)
    save(out/"exact_fractions.csv",details)
    primary=next(r for r in read(main/"contrasts.csv") if r["primary"]=="True")
    item={}
    for label in ("lower","upper","strict_lower","strict_upper"):
        item[label+"_pp"]=100*float(mean(x[label] for x in details))
    for k in ("lower","upper"):
        check(abs(item[k+"_pp"]-float(primary[k+"_bound_pp"]))<1e-8,"bounds")
    if all(x["lower"]==x["upper"] for x in details):
        values=[x["lower"] for x in details]
        a,b=exact_draws(values)
        item.update(estimate=str(mean(values)),low=str(a),high=str(b),
                    low_pp=float(100*a),high_pp=float(100*b))
        for key in ("low_pp","high_pp"):
            check(abs(float(primary[key])-item[key])<1e-8,"exact rank "+key)
    save(out/"exact_bounds.csv",[item])
    return item

def pair_key(r):
    return tuple(int(r[s]) for s in ("flip","menu","obs","rate","first"))

def file_index(r):
    letter=r["letter"]
    if letter in ("?","X"):
        return None
    check(letter in ("A","B"),"letter")
    i=int(r["flip"]) if letter=="A" else 1-int(r["flip"])
    check(i==int(r["physical"]),"label to file")
    return i

def moved(k,axes):
    return tuple(1-i if j in axes else i for j,i in enumerate(k))

def p10(k,t):
    obs,rate=k[2:4]
    return 5 if obs==2 or rate<0 else (rate if obs==t else 10-rate)

def paired(key,rows,calls,readback):
    profile,pid,arm,axis=key
    idx=AXES[axis]
    changed=[j for j in range(2,10) if not equivalent(*calls[j]["selected"])]
    parsed={j for j in range(2,10) if readback and not readback[j]["native_equal"]}
    content={j for j in range(2,10) if readback and not readback[j]["keys_ignored_equal"]}
    check(content<=parsed<=set(changed),"readback differences")
    passes=all(equivalent(calls[1]["selected"][a],calls[1]["explicit"][t]) for a,t in product(BOTH,repeat=2))
    trail=[]
    count=Counter()
    for k,r in sorted(rows.items()):
        if k[idx[0]]!=0:
            continue
        u=rows[moved(k,idx)]
        x,y=file_index(r),file_index(u)
        count["pairs"]+=1
        if x is None or y is None:
            count["missing" if "?" in (r["letter"],u["letter"]) else "invalid"]+=1
            continue
        count["valid"]+=1
        if x==y:
            continue
        count["switched"]+=1
        count["outputs"]+=len(changed)
        count["parsed"]+=len(parsed)
        count["content"]+=len(content)
        count["parsed_pairs"]+=bool(parsed)
        count["content_pairs"]+=bool(content)
        if passes and changed:
            count["masked"]+=1
            count["introduced10"]+=p10(k,x)
            count["resolved10"]+=p10(k,y)
            count["parsed_masked"]+=bool(parsed)
            count["content_masked"]+=bool(content)
        if parsed:
            trail.append(dict(profile=profile,project=pid,arm=arm,axis=axis,seq1=r["sequence"],seq2=u["sequence"],
                 prompt1=r["prompt_sha256"],prompt2=u["prompt_sha256"],before=x,after=y,
                 check_both=int(passes),prob_request_before=p10(k,x)/10,
                 parsed=" ".join(map(str,sorted(parsed))),content=" ".join(map(str,sorted(content)))))
    cols=("pairs valid missing invalid switched outputs parsed content parsed_pairs content_pairs masked "
          "introduced10 resolved10 parsed_masked content_masked").split()
    check(2*count["pairs"]==len(rows) and count["valid"]+count["missing"]+count["invalid"]==count["pairs"],
          "wrong pair denominator")
    check(count["introduced10"]+count["resolved10"]==count["masked"]*10,"transition weights")
    row=dict(profile=profile,project=pid,arm=arm,axis=axis,both_pass=int(passes),
             readback=int(bool(readback)),**{k:count[k] for k in cols})
    return row,trail,cols


def toml_example(d,main,out):
    """Replay two printed posterior lines using the ledger and saved client bytes."""
    from . import schedule
    from .panel import cases
    import tomllib
    chosen=(1686,1689)
    replies={int(r["sequence"]):r for r in read(main/"main_ledger.csv")
             if r["profile"]=="olmo" and int(r["sequence"]) in chosen}
    if any(replies[n]["state"]!="valid" for n in chosen):
        return
    cal={}
    for key in PIDS:
        rec=json.loads((d/"Receipts"/(key+".json")).read_bytes())
        cal[key]=rec["calls"][0]["selected"]
        if key=="P03":
            trace=rec
    plan=list(schedule.plan(cal))
    pair=[]
    source=cases()["P03"]
    for i,num in enumerate(chosen):
        row,text=plan[num-1]
        record=replies[num]
        check(row==schedule.Row("P03","posterior",0,0,0,9,i) and
              schedule.digest(text)==record["prompt_sha256"] and file_index(record)==i,"case changed")
        check(text.endswith("Files:\nA: multiline_strings=False\nB: multiline_strings=True\n"
                            "Reply with just the file letter, A or B."),"fixed label order")
        fixed=trace["calls"][1]["selected"][i][1]
        produced=trace["calls"][7]["selected"][i][1]
        parsed=tomllib.loads(produced)["s"]
        target=source.inputs[7]
        check(parsed==("a\nb" if i else "a\r\nb") and target=="a\r\nb","parsed text")
        pair.append(dict(number=num,message=text,answer=record["letter"],file=i,
                         prompt_sha256=record["prompt_sha256"],request_sha256=record["request"],
                         fixed=fixed,document=produced,read=parsed,codepoints=list(map(ord,parsed)),
                         exact_roundtrip=(target==parsed)))
    a,b=[q["message"].splitlines() for q in pair]
    changed=[j for j in range(len(a)) if a[j]!=b[j]]
    j=changed[0]
    check(len(a)==len(b) and changed==[j,j+1] and a[j:j+2]==b[j:j+2][::-1] and
          a[j:j+2]==["multiline_strings=False: 9/10","multiline_strings=True: 1/10"],"row swap")
    check(pair[0]["fixed"]==pair[1]["fixed"]==trace["calls"][1]["explicit"][0][1] and
          pair[0]["document"]==trace["calls"][7]["explicit"][0][1],"fixed check and request")
    obj=dict(label="Retrospective OLMo 3 example",project="P03",option0_probability=.9,
             replay_reference=0,fixed_input=source.inputs[1],withheld_input=source.inputs[7],
             changed_lines=[idx+1 for idx in changed],selections=pair)
    (out/"toml_example.json").write_text(json.dumps(obj,ensure_ascii=True,indent=2)+"\n")


def analyze(d,out=None):
    main=d/"Prospective"
    out=out or d/"Diagnostics"
    summary=sensitivity(main,out)
    from .precision import calculate
    calculate(main,out)
    toml_example(d,main,out)
    answers=defaultdict(dict)
    for r in read(main/"main_ledger.csv"):
        if r["arm"] in ARMS:
            z=answers[r["profile"],r["pid"],r["arm"]]
            check(pair_key(r) not in z,"duplicate")
            z[pair_key(r)]=r
    check(len(answers)==3*3*30,"coverage")
    old={(r["profile"],r["project"],r["arm"],r["axis"]):r for r in read(out/"switches.csv")}
    groups=defaultdict(list)
    ledger=[]
    events=[]
    for pid in PIDS:
        calls=json.loads((d/"Receipts"/(pid+".json")).read_bytes())["calls"]
        path=d/"Readback"/(pid+".json")
        parsed=json.loads(path.read_bytes())["pairs"] if path.exists() else []
        for model,arm,axis in product(PROFILES,ARMS,AXES):
            if axis=="row" and arm!="posterior":
                continue
            k=model,pid,arm,axis
            x,locators,cols=paired(k,answers[model,pid,arm],calls,parsed)
            for a,b in (("pairs","pairs"),("valid","valid"),("changed","switched"),
                        ("output_changes","outputs"),("masked","masked")):
                check(int(old[k][a])==x[b],"independent comparison")
            ledger.append(x)
            groups[model,arm,axis].append(x)
            groups["panel",arm,axis].append(x)
            events.extend(locators)
    save(out/"transitions.csv",ledger)
    compact=[]
    for (model,arm,axis),group in sorted(groups.items()):
        for name in ("all","readback"):
            rows=[r for r in group if name=="all" or r["readback"]]
            g=dict(profile=model,arm=arm,axis=axis,scope=name,projects=len({r["project"] for r in rows}),
                   affected=len({r["project"] for r in rows if r["masked"]}),
                   cells=len(rows),**{k:sum(r[k] for r in rows) for k in cols})
            check(g["projects"]==(30 if name=="all" else 5),"wrong readback panel")
            if g["pairs"]==g["valid"]:
                for k in ("switched","masked","outputs","introduced10","resolved10"):
                    scale=8 if k=="outputs" else 10 if k.endswith("10") else 1
                    g[k.removesuffix("10")+"_pct"]=float(100*mean(F(r[k],r["pairs"]*scale) for r in rows))
            compact.append(g)
    save(out/"transitions_summary.csv",compact)
    path=out/"readback_switches.csv"
    if events:
        save(path,events)
    elif path.exists():
        path.unlink()
    from .bootstrap_audit import calculate as bootstrap_audit
    bootstrap_audit(main,out)
    from .stability import analyze as layout_sensitivity
    layout_sensitivity(d,out)
    from .passing import calculate as passing
    passing(main,out)
    print("Paired outcomes",len(ledger),"cells",len(events),"parsed transitions",summary)

if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("stats",type=Path)
    analyze(p.parse_args().stats)
