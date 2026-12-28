"""Where can leave-one-payload-out choices help? Historical S5 and S9 only.

S5 supplies archived fixture indicators. For S9 recover expected strings and
membership from the stored per-repository facts before reading result tables.
No project code or data acquisition. This is a post hoc diagnostic.
"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import sys

ARTICLE = Path(__file__).resolve().parents[1]/"paper/xq6eu_tse"
sys.path.insert(0, str(ARTICLE))

from body_contracts import load_sites
from history import checked_archive, rows
from records import require, tabulate

sys.path.pop(0)
POLICIES = ("C", "L")
GROUPED = ("payload", "unshared")


@dataclass(frozen=True)
class Target:
    payload: str
    c: int
    l: int
    paths: frozenset = frozenset()

    def __post_init__(self):
        require(self.payload and all(type(x) is int and x in (0,1) for x in (self.c,self.l)),
                "invalid target")


@dataclass(frozen=True)
class Fold:
    key: str
    c: int
    l: int
    train_c: int
    train_l: int

    def use_l(self,tie):
        return int(self.train_l < self.train_c or (tie == "L" and self.train_l == self.train_c))


def equality_proof(losses,tie_order):
    """Nonempty disjoint groups by fixed policies. Lower total loss wins.

    For a partition, the complement of each fold must use the SAME additive
    loss, including weights. The first three terms of the result are a sum
    identity. The last gives the stronger lower bound over all used policies.
    """
    require(len(losses)>=2 and losses[0] and all(len(r)==len(losses[0]) for r in losses)
            and sorted(tie_order)==list(range(len(losses[0]))), "partition or tie order")
    require(all(type(v) in (int,F) and v>=0 for r in losses for v in r),"nonnegative costs")
    totals = tuple(sum(x) for x in zip(*losses,strict=True))
    best = min(tie_order,key=totals.__getitem__)
    selected = []
    actual = regret = train = 0
    for row in losses:
        rest = tuple(t-v for t,v in zip(totals,row,strict=True))
        action = min(tie_order,key=rest.__getitem__)
        selected.append(action)
        actual += row[action]
        regret += totals[action]-totals[best]
        train += rest[best]-rest[action]
    worst = max(totals[i] for i in selected)
    require(actual == totals[best]+regret+train and actual>=worst, "complement identity")
    tight = train == 0 and sum(totals[i]>totals[best] for i in selected) <= 1
    require((actual==worst)==tight,"equality criterion")
    return dict(best=totals[best],regret=regret,train=train,worst_used=worst,actual=actual,
                selected=tuple(selected))


def folds(targets, path_pairs=False):
    # One vote per distinct string. A string with any other source path
    # survives file exclusion, subject to the common payload restriction.
    if len({t.payload for t in targets.values()})<2:
        return {}
    def fit(key, pool):
        target = targets[key]
        return Fold(key,target.c,target.l,sum(t.c for t in pool),sum(t.l for t in pool))
    single, matched, file = [], [], []
    for key,t in sorted(targets.items()):
        train = [v for v in targets.values() if v.payload != t.payload]
        single.append(fit(key,train))
        if path_pairs:
            require(t.paths,"missing site")
            for path in sorted(t.paths):
                fewer = [v for v in train if v.paths-{path}]
                if fewer:
                    matched.append(single[-1])
                    file.append(fit(key,fewer))
    out = {"payload":single}
    if file:
        out.update(matched=matched,file=file)
    return out


def score(frame,slot,mode,tie,targets,items):
    require(tie in POLICIES and items,"tie policy or empty fold")
    use = [f.use_l(tie) for f in items]
    n,k = len(items),sum(use)
    c,l = sum(f.c for f in items),sum(f.l for f in items)
    adaptive = sum(f.l if x else f.c for f,x in zip(items,use,strict=True))
    kind = "C" if k == 0 else "L" if k == n else "mixed"
    gap = adaptive-max(c,l)
    proof = {}
    if mode in GROUPED:
        grouped = defaultdict(list)
        for f in items:
            grouped[targets[f.key].payload].append(f)
        losses = [(sum(f.c for f in group),sum(f.l for f in group))
                  for group in grouped.values()]
        detail = equality_proof(losses,(0,1) if tie=="C" else (1,0))
        require(detail["actual"] == adaptive and
                all(all(f.use_l(tie)==a for f in group)
                    for a,group in zip(detail["selected"],grouped.values(),strict=True)),
                "payload scoring mismatch")
        require((kind!="mixed" or gap>=0) and (adaptive>=c or kind=="L"),
                "positive gain without a constant legacy choice")
        proof = detail
    return dict(frame=frame,slot=slot,mode=mode,tie=tie,n=n,C=c,L=l,selected=adaptive,
                count_L=k,kind=kind,gain=c-adaptive,gap=gap,
                regret=proof.get("regret",""),train=proof.get("train",""),
                within=F(c-adaptive,n)-F(k*(c-l),n*n))


def score_all(frame,slot,targets,unshared=False):
    for scheme,items in folds(targets,path_pairs=frame=="E").items():
        label = scheme if not unshared else "unshared" if scheme=="payload" else scheme+"_unshared"
        for tie in POLICIES:
            yield score(frame,slot,label,tie,targets,items)


def releases(z):
    folder = "S5/Statistics/external/"
    index = {r["repo"]:i for i,r in enumerate(rows(z,folder+"inventory.csv"),1)}
    require(len(index)==14,"S5 membership")
    projects = defaultdict(dict)
    for r in rows(z,folder+"A_scores.csv"):
        key = r["fixture"]
        items = projects[index[r["repo"]]]
        require(key not in items,"duplicate S5 target")
        items[key] = Target(r["payload"],int(r["C"]),int(r["L"]))
    for slot,v in sorted(projects.items()):
        yield from score_all("S5",slot,v)


def snapshots(z):
    sites,shared,scanned = load_sites(z)
    for drop in (False,True):
        refs = defaultdict(dict)
        for s in sites:
            if drop and s.blob in shared:
                continue
            key = s.target
            ref = refs[s.slot]
            t = ref.setdefault(key,Target(s.canonical,s.compact,s.legacy))
            require((t.payload,t.c,t.l)==(s.canonical,s.compact,s.legacy),"ambiguous string")
            ref[key] = Target(t.payload,t.c,t.l,t.paths|{s.path})
        for slot,items in sorted(refs.items()):
            yield from score_all(scanned[slot],slot,items,drop)


def aggregate(group,weights):
    """Common use, between-project covariance, within-project remainder."""
    require(len(group)==len({r["slot"] for r in group}) and group,"project denominator")
    require(weights in ("project","target"),"weights")
    norm = sum(r["n"] for r in group) if weights=="target" else len(group)
    def mean(fn):
        return sum((r["n"] if weights=="target" else 1)*fn(r) for r in group)/norm
    def rate(r,key):
        return F(r[key],r["n"])
    avg = {k:mean(lambda r:rate(r,k)) for k in ("C","L","selected","count_L","gain")}
    common = avg["count_L"]*(avg["C"]-avg["L"])
    between = mean(lambda r:(rate(r,"count_L")-avg["count_L"])*(
        rate(r,"C")-rate(r,"L")-avg["C"]+avg["L"]))
    within = mean(lambda r:r["within"])
    require(common+between+within==avg["gain"]==avg["C"]-avg["selected"],
            "gain partition")
    classes = Counter(r["kind"] for r in group)
    mix = [r for r in group if r["kind"]=="mixed"]
    totals = dict(projects=len(group),targets=sum(r["n"] for r in group),
                  only_C=classes["C"],only_L=classes["L"],mixed=len(mix),
                  wins=sum(r["gain"]>0 for r in group),
                  mixed_wins=sum(r["gain"]>0 for r in mix),
                  mixed_equal_worse=sum(r["gap"]==0 for r in mix),
                  mixed_above_worse=sum(r["gap"]>0 for r in mix),
                  mixed_below_worse=sum(r["gap"]<0 for r in mix),
                  positive_within=sum(r["within"]>0 for r in group))
    gain_L = mean(lambda r:rate(r,"gain") if r["kind"]=="L" else F(0))
    gain_mixed = mean(lambda r:rate(r,"gain") if r["kind"]=="mixed" else F(0))
    require(gain_L+gain_mixed==avg["gain"],"constant and variable contributions")
    for k,v in dict(**avg,common=common,between=between,within=within,
                    gain_L=gain_L,gain_mixed=gain_mixed).items():
        totals[k]=v
        totals[k+"_pct"]=round(float(v*100),10)
    return totals


def summaries(projects):
    cells = defaultdict(list)
    for r in projects:
        names = [r["frame"]]
        if names[0]=="E" and r["mode"] in GROUPED:
            names.append("E_early" if r["slot"]<=373 else "E_late")
        for name in names:
            cells[name,r["mode"],r["tie"]].append(r)
    for (frame,mode,tie),cell in sorted(cells.items()):
        for weights in ("project","target"):
            yield dict(frame=frame,mode=mode,tie=tie,weights=weights,**aggregate(cell,weights))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--projects",action="store_true",help="emit project rows instead of the summary")
    args=parser.parse_args()
    with checked_archive(5) as z:
        projects=list(releases(z))
    with checked_archive(9) as z:
        projects.extend(snapshots(z))
    summary=list(summaries(projects))
    sys.stdout.buffer.write(tabulate(projects if args.projects else summary))


if __name__=="__main__":
    main()
