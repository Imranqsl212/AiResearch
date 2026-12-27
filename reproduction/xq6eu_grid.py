"""Post hoc truth tables at fixed XQ6EU layouts. Outputs on stdout only.

Runs on the complete archived letter schedules. All combinations are
observed replies. An additive threshold is fitted after seeing a table.
"""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys
from typing import NamedTuple

PAPER=Path(__file__).resolve().parents[1]/"paper/xq6eu_tse"
SIGNS=(-1,1)
POINTS=tuple(product(SIGNS,repeat=2))     # observed file, rate (low then high)
TARGET=tuple(int(o*r>0) for o,r in POINTS)
CLASSES=("modal","inverse","one_miss","one_hit","constant","observation","rate")
RULES=frozenset(tuple(int(a+b*o+c*r>0) for o,r in POINTS)
                for a,b,c in product((-1,0,1),repeat=3))


def need(ok,msg):
    if not ok:
        raise ValueError(msg)


def hits(y):
    return sum(a==q for a,q in zip(y,TARGET,strict=True))


def name(y):
    need(type(y) is tuple and len(y)==4 and all(type(a) is int and a in (0,1) for a in y),
         "four physical choices")
    score=hits(y)
    if score!=2:
        return {0:"inverse",1:"one_hit",3:"one_miss",4:"modal"}[score]
    if len(set(y))==1:
        return "constant"
    if y[0]==y[1]:
        return "observation"
    need(y[0]==y[2],"non-partition")
    return "rate"


def distance(y):
    return min(sum(x!=a for x,a in zip(rule,y,strict=True)) for rule in RULES)


class Table(NamedTuple):
    mode: str
    profile: str
    project: str
    flip: int
    menu: int
    first: int
    outputs: tuple
    clean: bool
    different: int
    both: bool

    def counts(self):
        n=hits(self.outputs)
        d=distance(self.outputs)
        correct=sum(self.outputs[i:i+2]==TARGET[i:i+2] for i in (0,2))
        opposite=sum(self.outputs[i:i+2]==TARGET[i:i+2][::-1] for i in (0,2))
        return Counter(tables=1,hits=n,clean=int(self.clean),signed=self.different*(n-2),
                       edits=d,applications=d*self.different,masked=d*int(self.both),
                       masked_applications=d*self.different*int(self.both),
                       correct_switch=correct,opposite_switch=opposite,
                       rate_switch_obs0=int(self.outputs[0]!=self.outputs[1]),
                       rate_switch_obs1=int(self.outputs[2]!=self.outputs[3]))


def reconstruct(pairs):
    by=defaultdict(dict)
    for row in pairs:
        key=row.mode,row.profile,row.project,row.flip,row.menu,row.first
        need(type(row.modal) is int and row.modal in (0,1) and row.modal not in by[key],
             "duplicate or invalid mode")
        by[key][row.modal]=row
    for key,items in sorted(by.items()):
        need(set(items)=={0,1},"missing pair")
        a,b=items[0],items[1]
        need((a.copy,a.named,a.calls,a.both)==(b.copy,b.named,b.calls,b.both)
             and len(set(a.locations+b.locations))==4,"inconsistent layout")
        # For a low reliability pair the mode is the opposite of the observed file.
        outputs=(b.choices[0],a.choices[1],a.choices[0],b.choices[1])
        name(outputs)
        yield Table(*key,outputs,a.clean,a.calls,a.both)


def archive():
    sys.path.insert(0,str(PAPER))
    try:
        import response_maps
        _,pairs=response_maps.load()
    finally:
        sys.path.pop(0)
    return list(reconstruct(pairs))


def summaries(tables):
    with (PAPER/"results/response_maps.csv").open(encoding="utf8") as file:
        refs=list(csv.DictReader(file))
    repeat={"P01","P05","P07","P17","P23","P30"}
    # The repeat includes P05. It has no unique mode but keeps its original risk weight.
    need({t.project for t in tables if t.mode=="repeat"}==repeat-{"P05"},"repeat scope")
    for r in refs:
        schedule,profile,arm,group=(r[k] for k in ("scope","profile","arm","group"))
        mode="main" if schedule=="subset" else schedule
        n=4 if arm=="stated" else 8
        chosen=[t for t in tables if t.mode==mode and (profile=="panel" or t.profile==profile)
                and (schedule!="subset" or t.project in repeat)
                and (arm=="stated")== (t.first==-1)
                and (group=="all" or (group=="four_correct")==t.clean)]
        zero=Counter(tables=0,hits=0,clean=0,signed=0,edits=0,applications=0,masked=0,
                     correct_switch=0,opposite_switch=0,
                     masked_applications=0,rate_switch_obs0=0,rate_switch_obs1=0)
        by={k:zero.copy() for k in (*CLASSES,"all")}
        patterns=Counter()
        for t in chosen:
            c=t.counts()
            by[name(t.outputs)].update(c)
            by["all"].update(c)
            patterns["".join(map(str,t.outputs))]+=1
        v=by["all"]
        need(2*v["tables"]==int(r["pairs"]) and v["signed"]==int(r["signed"]) and
             v["hits"]==2*int(r["more"])+int(r["split"]),"pair totals")
        need(v["edits"]==by["modal"]["tables"]+by["inverse"]["tables"],"threshold distance")
        need(v["correct_switch"]+v["opposite_switch"]==v["rate_switch_obs0"]+v["rate_switch_obs1"]
             and v["correct_switch"]==2*by["modal"]["tables"]+by["one_miss"]["tables"]+by["rate"]["tables"]
             and v["opposite_switch"]==2*by["inverse"]["tables"]+by["one_hit"]["tables"]+by["rate"]["tables"],
             "reversal decomposition")
        # Mean over layouts, including the zero gains of the tied projects.
        denom=40*n*int(r["project_profiles"])
        for c in by.values():
            c["pp"]=F(100*c["signed"],denom)
        need(v["pp"]==F(r["contribution"])==sum(by[k]["pp"] for k in CLASSES),"arm gain")
        yield dict(scope=schedule,profile=profile,arm=arm,group=group,counts=by,patterns=patterns)


def limits(left,right):
    """Intersection of two sets after bijectively reordering the second vector."""
    n=len(left)
    need(n==len(right) and n in (4,8) and all(type(x) is bool for x in (*left,*right)),
         "paired layouts")
    a,b=sum(left),sum(right)
    return Counter(left=a,right=b,lo=max(0,a+b-n),hi=min(a,b),average=F(a*b,n),
                   same=sum(x and y for x,y in zip(left,right)),blocks=1,layouts=n)


def envelopes(tables):
    """Keep the rate pair intact. Bounds for each direction are separate optimizations."""
    groups=defaultdict(list)
    for t in tables:
        if t.mode!="main":
            continue
        for key in (("stated",) if t.first==-1 else ("posterior-fixed","posterior-free")):
            groups[key,t.profile,t.project,t.first if key=="posterior-fixed" else -1].append(t)
    report=defaultdict(Counter)
    for (key,p,pid,first),items in sorted(groups.items()):
        size=8 if key=="posterior-free" else 4
        need(len(items)==len({(t.flip,t.menu,t.first) for t in items})==size,
             "layout support")
        for label,target in (("modal",TARGET),("opposite",tuple(1-x for x in TARGET))):
            a=[t.outputs[:2]==target[:2] for t in items]
            b=[t.outputs[2:]==target[2:] for t in items]
            counts=limits(a,b)
            for profile in (p,"panel"):
                report[key,profile,label].update(counts)
    return [dict(arm=key,profile=p,direction=d,**v)
            for (key,p,d),v in sorted(report.items())]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    opts=parser.add_mutually_exclusive_group()
    opts.add_argument("--json",action="store_true")
    opts.add_argument("--tables",action="store_true")
    opts.add_argument("--bounds",action="store_true",help="re-pairing ranges at fixed margins")
    args=parser.parse_args()
    tables=archive()
    rows=list(summaries(tables))
    if args.bounds:
        print(json.dumps(envelopes(tables),default=str,sort_keys=True,indent=2))
        return
    if args.json or args.tables:
        print(json.dumps([t._asdict() for t in tables] if args.tables else rows,
                         default=str,sort_keys=True))
        return
    print("POST HOC. S8 stored choices only. Signed columns are numerators, pp is a contrast.")
    print("scope profile arm |"," ".join(CLASSES),"| full partial | pp | edits applications")
    for r in rows:
        if r["group"]!="all":
            continue
        c=r["counts"]
        print(r["scope"],r["profile"],r["arm"],"|",*(c[g]["tables"] for g in CLASSES),"|",
              c["modal"]["signed"]+c["inverse"]["signed"],
              c["one_hit"]["signed"]+c["one_miss"]["signed"],"|",f'{float(c["all"]["pp"]):.4f}',"|",
              c["all"]["edits"],c["all"]["applications"])


if __name__=="__main__":
    main()
