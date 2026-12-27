"""Retrospective comparisons with fixed binary response maps on the S8 archive.

Uses only archived responses and program outcomes. No fitted value changes
the primary estimate. By default compare the regenerated table byte for byte.
"""
import argparse
from collections import Counter
import csv
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

ARTICLE=Path(__file__).resolve().parent
if __name__=="__main__":
    sys.path.insert(0,str(ARTICLE))
import check_display as raw
from records import render, tabulate

BITS=(0,1)
ARMS=("stated","posterior")
TABLE=ARTICLE/"results/response_maps.csv"
FIELDS=("pairs more opposite split altered masked masked_calls signed "
        "copy_disagree copy_signed named_disagree named_signed").split()


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


@dataclass(frozen=True)
class Pair:
    mode: str
    profile: str
    project: str
    flip: int
    menu: int
    first: int
    modal: int
    choices: tuple
    locations: tuple
    copy: tuple
    named: tuple
    calls: int
    both: bool

    @property
    def clean(self):
        return self.copy==self.named==BITS

    @property
    def arm(self):
        return "stated" if self.first==-1 else "posterior"

    def count(self):
        """A pair has unit signed alignment, zero or minus one. Calls range from zero to eight."""
        good=self.choices.count(self.modal)
        switch=int(good==1)
        sums=Counter(pairs=1,more=int(good==2),opposite=int(good==0),split=switch,
                     altered=switch*self.calls,masked=switch*int(self.both),
                     masked_calls=switch*int(self.both)*self.calls,
                     signed=(good-1)*self.calls)
        for channel, choices in (("copy",self.copy),("named",self.named)):
            pick=choices[self.modal]
            sums[channel+"_disagree"]=sum(choice!=pick for choice in self.choices)
            sums[channel+"_signed"]=(1 if pick==self.modal else -1)*self.calls
        return sums


def cells(mode,profile,pid,outputs,lane):
    require(len(outputs)==10 and all(len(row)==2 for row in outputs),"execution table")
    changed=[x!=y for x,y in outputs]
    k=sum(changed[2:])
    pairs=[]
    margins=Counter()
    touched=set()
    for f,m in product(BITS,repeat=2):
        def read(arm,obs=-1,rate=-1,first=-1,target=-1):
            uid=(pid,arm,f,m,obs,rate,first,target)
            require(uid in lane,"missing "+str(uid))
            file,index=lane[uid]
            require(type(file) is int and file in BITS and type(index) is int and
                    1<=index<=len(lane) and index not in touched,"choice or repeated position")
            touched.add(index)
            return file,index

        copy=tuple(read("copy",target=q^f)[0] for q in BITS)
        named=tuple(read("named",target=q)[0] for q in BITS)
        for q in BITS:
            letter="AB"[q^f]
            margins["copy","letter",letter]+=int(copy[q]==q)
            margins["named","letter",letter]+=int(named[q]==q)
            margins["named","setting",str(q)]+=int(named[q]==q)
        if not changed[0]:
            for rate,first in product((1,9),(-1,0,1)):
                read("stated" if first==-1 else "posterior",2,rate,first)
            continue
        for q,first in product(BITS,(-1,0,1)):
            arm="stated" if first==-1 else "posterior"
            # With r=0.1 the observed file is the opposite of the modal file.
            low=read(arm,1-q,1,first)
            high=read(arm,q,9,first)
            pairs.append(Pair(mode,profile,pid,f,m,first,q,(low[0],high[0]),(low[1],high[1]),
                              copy,named,k,not changed[1]))
    require(len(touched)==(64 if changed[0] else 40),"grid coverage except hidden")
    return pairs,margins


def load():
    calls,lanes=raw.evidence()
    pairs=[]
    direct=Counter()
    for (mode,profile),lane in lanes.items():
        require(len({pos for _,pos in lane.values()})==len(lane),"reused lane position")
        for pid in raw.SETS[mode]:
            rows,counts=cells(mode,profile,pid,calls[pid],lane)
            pairs.extend(rows)
            if mode=="main":
                direct.update({(profile,*key):n for key,n in counts.items()})
    with (ARTICLE/"results/controls.csv").open(encoding="utf8") as stream:
        expected={(r["profile"],r["arm"],r["margin"],r["target"]):int(r["correct"])
                  for r in csv.DictReader(stream)}
    require(len(expected)==18 and dict(direct)==expected,"control margins")
    return calls,pairs


def summarize(calls,pairs):
    """Include probability ties in each arm mean. Pair diagnostics require a unique mode."""
    with (ARTICLE/"results/sort_risks.csv").open(encoding="utf8") as stream:
        risks={(r["scope"],r["profile"],r["policy"]):F(r["loss"])
               for r in csv.DictReader(stream)}
    for scope,profile,arm in product(raw.SETS,raw.PROFILES,ARMS):
        mode="main" if scope=="subset" else scope
        ids=raw.SETS[scope]
        labels=raw.NAMES if profile=="panel" else (profile,)
        n=len(ids)*len(labels)
        orders=1 if arm=="stated" else 2
        rows=[r for r in pairs if r.mode==mode and r.profile in labels and r.project in ids and r.arm==arm]
        shared=sum(calls[p][0][0]==calls[p][0][1] for p in ids)*len(labels)
        base=F(sum(sum(a!=b for a,b in calls[p][2:]) for p in ids),16*len(ids))
        require(base==risks[scope,profile,"hidden"],"hidden anchor")
        require(len(rows)==(n-shared)*8*orders,"modal pair count")
        # Change for one pair relative to hidden = signed * k/20.
        normal=20*n*8*orders
        groups={}
        for name in ("all","four_correct","other"):
            counts=Counter(dict.fromkeys(FIELDS,0))
            for r in rows:
                if name=="all" or (name=="four_correct")==r.clean:
                    counts.update(r.count())
            require(list(counts)==FIELDS and counts["more"]+counts["opposite"]+
                    counts["split"]==counts["pairs"],"partition of pairs")
            groups[name]=dict(counts)|{"contribution_pp":F(100*counts["signed"],normal)}
        total=groups["all"]
        risk=base-F(total["signed"],normal)
        require(risk==risks[scope,profile,arm],"arm risk")
        require(all(total[k]==groups["four_correct"][k]+groups["other"][k] for k in FIELDS),
                "all pairs in disjoint control groups")
        require(groups["four_correct"]["contribution_pp"]+groups["other"]["contribution_pp"]
                ==100*(base-risk),"reconstruction")
        yield dict(scope=scope,profile=profile,arm=arm,project_profiles=n,tied=shared,
                   hidden=base,risk=risk,copy_map=base-F(total["copy_signed"],normal),
                   named_map=base-F(total["named_signed"],normal),groups=groups)


def table(rows):
    """Control groups contribute to the same full-panel mean. Risks apply only to 'all'."""
    for r in rows:
        for group,g in r["groups"].items():
            out={k:r[k] for k in ("scope","profile","arm")}
            out.update(group=group,project_profiles=r["project_profiles"],
                       tied_project_profiles=r["tied"],decisions=2*g["pairs"],
                       call_pairs=8*g["pairs"])
            out.update({k:g[k] for k in FIELDS})
            out.update(contribution=g["contribution_pp"],
                       contribution_pp=round(float(g["contribution_pp"]),10))
            for key in ("hidden","risk","copy_map","named_map"):
                out[key]=r[key] if group=="all" else ""
                out[key+"_pct"]=round(100*float(r[key]),10) if group=="all" else ""
            yield out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--json",action="store_true",help="all exact aggregate results")
    mode.add_argument("--pairs",action="store_true",help="pair lookup, low rate first, with lane positions")
    mode.add_argument("--write",action="store_true",help="replace the derived CSV only")
    args=p.parse_args()
    calls,pairs=load()
    rows=list(summarize(calls,pairs))
    if args.json or args.pairs:
        print(json.dumps([asdict(r) for r in pairs] if args.pairs else rows,default=str,sort_keys=True))
        return
    render(TABLE,tabulate(table(rows)),args.write)
    print("POST HOC. No inference. Risks in percent, contributions in percentage points.")
    print("schedule profile arm | pairs more opposite split changed_calls masked_pairs | recorded copy named | all four_correct other")
    for r in rows:
        a=r["groups"]["all"]
        print(r["scope"],r["profile"],r["arm"],"|",
              *(a[k] for k in ("pairs","more","opposite","split","altered","masked")),"|",
              *("%.4f"%(100*r[k]) for k in ("risk","copy_map","named_map")),"|",
              *("%.4f"%g["contribution_pp"] for g in r["groups"].values()))


if __name__=="__main__":
    main()
