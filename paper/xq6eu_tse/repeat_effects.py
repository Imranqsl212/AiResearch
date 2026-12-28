"""Consequences of the planned repeat, keeping H1 and the repeat separate.

Compare the answers as files. Enumerate the ten weighted requests and eight
held-out inputs even for controls, where this is only a file diagnostic.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import ARMS, PROFILES, REPEAT, clients
from estimands import cells, evaluate, mean, percent
from records import HERE, PIDS, Source, pretty, render, require, tabulate
from streams import read_all


def counts(c,t,selected):
    """Integer disagreements out of 80 and false passes out of 10."""
    require(selected in (0,1) and 0<=t.p0()<=10,"selection or request")
    loss=fp=0
    for i in range(10):
        goal=int(i>=t.p0())
        missed=sum(x[goal]!=x[selected] for x in c.tests)
        loss+=missed
        fp+=int(missed>0 and c.checks[goal]==c.checks[selected])
    return loss,fp


def delta(table,ids):
    return mean(table[k,pid,"hidden"].risk-table[k,pid,"stated"].risk
                for pid in ids for k in PROFILES)


def consequences(panel,bank):
    changes=[]
    out=[]
    totals=Counter()
    net=F()
    for key in PROFILES:
        main,rep=bank["main",key],bank["repeat",key]
        require({t.pid for t in rep}==set(REPEAT) and set(rep)=={t for t in main if t.pid in REPEAT},
                "exact six-project roster")
        by_arm=Counter((t.pid,t.arm) for t in rep)
        for arm in ("copy","named",*ARMS):
            stats=Counter()
            for t,b in rep.items():
                if t.arm!=arm:
                    continue
                a,c=main[t],panel[t.pid]
                require(a.task==b.task==t and a.request==b.request and a.prompt==b.prompt
                        and a.prompt_tokens==b.prompt_tokens and a.state==b.state=="valid",
                        "nonidentical request, length or response status")
                stats["pairs"]+=1
                if a.choice==b.choice:
                    require(a.raw==b.raw,"same file with changed syntax")
                    continue
                require(a.letter!=b.letter and a.raw!=b.raw,"file coding")
                different=[i+1 for i,x in enumerate(c.tests) if x[a.choice]!=x[b.choice]]
                mode="H1" if arm in ("hidden","stated") else "posterior" if arm=="posterior" else "control"
                old,oldfp=counts(c,t,a.choice)
                new,newfp=counts(c,t,b.choice)
                if arm in ARMS:
                    for d,l,q in [(a,old,oldfp),(b,new,newfp)]:
                        v=evaluate(c,t,d)
                        require(v.loss==F(l,80) and v.missed==F(q,10),"repeat arithmetic")
                stats.update(dict(switched=1,outputs_changed=len(different),both=int(c.both),
                                  higher=int(new>old),lower=int(new<old),unchanged=int(new==old)))
                totals[mode]+=1
                totals[mode+"_outputs"]+=len(different)
                totals[mode+"_both"]+=int(c.both)
                sign={"hidden":1,"stated":-1}.get(arm,0)
                shift=F(sign*(new-old),80*by_arm[t.pid,arm]*len(PROFILES)*len(PIDS))
                net+=shift
                changes.append(dict(profile=key,pid=t.pid,arm=arm,scope=mode,uid=t.uid(),main_index=a.index,
                        repeat_index=b.index,request=a.request,prompt_n=a.prompt_tokens,
                        main_letter=a.letter,repeat_letter=b.letter,main_file=a.choice,repeat_file=b.choice,
                        differing_inputs=" ".join(map(str,different)),changes=len(different),both_pass=int(c.both),
                        main_mismatch_80=old,repeat_mismatch_80=new,main_false_pass_10=oldfp,repeat_false_pass_10=newfp,
                        panel_shift_pp=percent(shift)))
            out.append(dict(profile=key,arm=arm,**{name:stats[name] for name in
                ("pairs","switched","outputs_changed","both","lower","higher","unchanged")}))
    base=cells(panel,bank,policies=())
    subset={pid:panel[pid] for pid in REPEAT}
    alternate=cells(subset,bank,mode="repeat",policies=())
    first=delta(base,REPEAT)
    second=delta(alternate,REPEAT)
    primary=delta(base,PIDS)
    # Sensitivity only. Swap all six repeated projects while retaining the
    # other 24 solely to express the scale of a realized difference.
    swapped=delta({**base,**alternate},PIDS)
    require(swapped-primary==net==(second-first)*len(REPEAT)/len(PIDS),"reaggregation")
    n=sum(r["pairs"] for r in out)
    h1=sum(r["pairs"] for r in out if r["arm"] in ("hidden","stated"))
    summary=dict(pairs=n,switched=len(changes),outputs_changed=sum(r["changes"] for r in changes),
                 both=sum(r["both_pass"] for r in changes),probes=8*n,h1_pairs=h1,h1_probes=8*h1,
                 subset_main_pp=percent(first),subset_repeat_pp=percent(second),main_pp=percent(primary),
                 swap_sensitivity_pp=percent(swapped),shift_pp=percent(net),**totals)
    return changes,out,summary


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    with Source() as src:
        panel=clients(src)
        bank,_,_=read_all(src,panel)
    detail,rows,summary=consequences(panel,bank)
    for name,raw in [("repeat_changes.csv",tabulate(detail)),("repeat_effects.csv",tabulate(rows)),
                     ("repeat_sensitivity.json",pretty(summary))]:
        render(HERE/"results"/name,raw,args.write)
    print(summary)
    print("Unchanged primary schedule. A single paired replay is not a sampling distribution.")


if __name__=="__main__":
    main()
