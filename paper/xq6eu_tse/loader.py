"""Conditional Rnj reply sets on the fixed panel. No collection or imputation.

The missing original runtime keeps its OSF bounds. These separate deterministic
extrema range over hypothetical complete replies, conditional on the same tasks,
client outcomes and two recorded profiles. Loss units are integers throughout.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path
import random
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import BITS, PROFILES, clients
from records import HERE, PIDS, Source, file_hash, pretty, render, require, tabulate
from streams import read_all

RESULTS = HERE/"results"
ARMS = ("hidden","stated")
SETS = ("valid", "including_invalid")
SCALE = 80*16*3  # eight inputs, ten tenths, up to 16 rows per arm, three profiles
TOTAL = SCALE*len(PIDS)
BENCHMARK = TOTAL//20


@dataclass(frozen=True)
class Change:
    pid: str
    uid: str
    arm: str
    index: int
    choice: int
    original: int
    switched: int
    invalid: int
    weight: int

    def shifts(self, kind):
        require(kind in SETS, "response set")
        moves = {"flip":self.weight*(self.switched-self.original)}
        if kind=="including_invalid":
            moves["invalidate"] = self.weight*(self.invalid-self.original)
        return moves


def loss_units(calls, task, file):
    """Compare with both explicit references on each input. Return 80 times risk."""
    if file is None:
        return 80
    cal = calls[0]["selected"]
    require((cal[0]==cal[1])==(task.obs==2), "calibration class")
    # Enumerate the possible runner settings for each true request and rate.
    observed = cal[task.obs%2]
    rates = (1,9) if task.arm=="hidden" else (task.rate,)
    masses = [sum((r if runner==t else 10-r) for r in rates for runner in BITS
                  if cal[runner]==observed) for t in BITS]
    require(sum(masses)>0, "unreachable output")
    mismatches = [sum(call["selected"][file]!=call["explicit"][t] for call in calls[2:]) for t in BITS]
    scaled = F(10*sum(k*w for k,w in zip(mismatches,masses,strict=True)),sum(masses))
    require(scaled.denominator==1 and 0<=scaled<=80, "integer loss")
    return int(scaled)


def inputs(src, panel, bank):
    calls = {pid:src.obj(f"Inputs/Executions/{pid}-0.json")["calls"] for pid in PIDS}
    require(all(len(seq)==10 and all(r["selected"]==r["explicit"] for r in seq)
                for seq in calls.values()), "explicit reference")
    origin, adjustments = Counter(),Counter()
    changes = {p:[] for p in PIDS}
    for profile in PROFILES:
        lane = bank["main",profile]
        counts = Counter((t.pid,t.arm) for t in lane)
        require(len(lane)==2076 and all(d.state=="valid" and d.choice in BITS for d in lane.values()),
                "requires the complete, valid main panel")
        for t,decision in lane.items():
            if t.arm not in ARMS:
                continue
            p = t.pid
            n = counts[p,t.arm]
            require(n==(4 if panel[p].ambiguous else 8)*(1 if t.arm=="hidden" else 2), "primary counts")
            weight = (16//n)*(1 if t.arm=="hidden" else -1)
            score = loss_units(calls[p], t, decision.choice)
            origin[p] += score*weight
            if profile=="rnj":
                adjustments[p] += score*weight
                choices = loss_units(calls[p],t,1-decision.choice)
                changes[p].append(Change(p,t.uid(),t.arm,decision.index,decision.choice,
                                         score,choices,loss_units(calls[p],t,None),weight))
    require(sum(map(len,changes.values()))==684 and set(origin)==set(PIDS), "Rnj contrast items")
    with (RESULTS/"projects.csv").open() as f:
        rows = list(csv.DictReader(f))
    require(tuple(r["project"] for r in rows)==PIDS, "roster")
    for row in rows:
        p = row["project"]
        require(F(origin[p],SCALE)==F(row["panel_delta_exact"]) and
                F(3*adjustments[p],SCALE)==F(row["rnj_delta_exact"]), "baseline "+p)
    return dict(origin),dict(adjustments),changes


def ranking(changes,kind,sign):
    """One best move per UID. A budget is an upper bound, never a quota."""
    require(sign in (-1,1), "direction")
    chosen = []
    for r in changes:
        candidates = [(sign*gain,action) for action,gain in r.shifts(kind).items()]
        size,action = max(candidates)
        if size>0:
            chosen.append((size,r.pid,r.uid,action))
    return sorted(chosen,key=lambda t:(-t[0],t[1],t[2]))


def dynamic(changes,kind,sign):
    """Optimal gain for every total cap, considering all states at each UID."""
    best = [0]
    for r in changes:
        prev = best
        best = prev+[prev[-1]]
        for gain in r.shifts(kind).values():
            for k,v in enumerate(prev,1):
                best[k] = max(best[k],v+sign*gain)
    return best


def envelope(changes,kind,sign):
    ranked = ranking(changes,kind,sign)
    steps = list(accumulate((x[0] for x in ranked),initial=0))
    steps.extend([steps[-1]]*(len(changes)-len(ranked)))
    require(steps==dynamic(changes,kind,sign), "dynamic program and marginal gains")
    return [sign*v for v in steps],ranked


def unrestricted(client,kind):
    """Closed nonparametric bounds for the hypothetical complete single profile."""
    d = F(sum(client.mask),8)
    best = d/2 if client.ambiguous else d/10
    if kind=="valid":
        return (best-d/2,d/2-best)
    return (d/2-1,1-best)


def draws():
    rng = random.Random(20261222)
    return [bytes(rng.randrange(30) for _ in range(30)) for _ in range(10000)]


def intervals(vec, samples):
    require(len(vec)==30 and len(samples)==10000, "bootstrap frame")
    values = sorted(sum(map(vec.__getitem__,draw)) for draw in samples)
    return values[249],values[9749]


def pp(units):
    return round(100*units/TOTAL,10)


def check_vector(vec, steps, cap, base, kind, sign):
    """Realize the bound by actually applying a set of distinct row operations."""
    for i,p in enumerate(PIDS):
        v = base[p]
        used = set()
        table = {x.uid:x for x in steps[p]}
        for size,_,uid,action in ranking(steps[p],kind,sign)[:cap]:
            require(uid not in used, "reused UID")
            change = table[uid]
            new = change.switched if action=="flip" else change.invalid
            require(sign*size==change.weight*(new-change.original), "move weight")
            v += change.weight*(new-change.original)
            used.add(uid)
        require(v==vec[i], "nonattaining response set")


def global_curve(base,changes,kind):
    """Report total-cap mean crossings, with a certificate and its predecessor."""
    all_rows = [item for group in changes.values() for item in group]
    low,_ = envelope(all_rows,kind,-1)
    high,moves = envelope(all_rows,kind,1)
    origin = sum(base.values())
    limits,certificates = [],[]
    for goal,units in (("nonnegative_mean",0),("positive_mean",1),("benchmark_mean",BENCHMARK)):
        k = next((i for i,delta in enumerate(high) if origin+delta>=units),None)
        first = prior = ""
        if k is not None:
            first = pp(origin+high[k])
            if k:
                require(origin+high[k-1]<units, "premature threshold")
                prior = pp(origin+high[k-1])
            selected = {item.uid:item for item in all_rows}
            total = origin
            for j,(size,p,uid,action) in enumerate(moves[:k],1):
                c = selected.pop(uid)
                require(c.pid==p and c.shifts(kind)[action]==size, "global certificate")
                total += size
                certificates.append(dict(states=kind,threshold=goal,rank=j,project=p,uid=uid,
                                         operation=action,gain_units=size,cumulative_units=total))
            require(total==origin+high[k],"global attainment")
        limits.append(dict(states=kind,threshold=goal,cap="" if k is None else k,
                           predecessor_pp=prior,attained_pp=first))
    return origin+low[-1],origin+high[-1],limits,certificates


def local_curve(base,adjustments,changes,kind,panel,samples):
    """A single vector simultaneously maximizes every nonnegative bootstrap sum."""
    vectors = {}
    maximum = max(map(len,changes.values()))
    for sign in (-1,1):
        parts = {}
        for p,items in changes.items():
            steps,_ = envelope(items,kind,sign)
            limit = unrestricted(panel[p],kind)[int(sign>0)]
            require(F((adjustments[p]+steps[-1])*3,SCALE)==limit, "unrestricted bound "+p)
            parts[p] = steps+[steps[-1]]*(maximum-len(items))
        for cap in range(maximum+1):
            vector = tuple(base[p]+parts[p][cap] for p in PIDS)
            check_vector(vector,changes,cap,base,kind,sign)
            if cap:
                require(all(sign*(x-y)>=0 for x,y in zip(vector,vectors[cap-1,sign],strict=True)),
                        "non-nested reachable sets")
            vectors[cap,sign] = vector
    computed = {}
    curve = []
    for cap in range(maximum+1):
        line = dict(states=kind,cap=cap)
        for label,sign in (("min",-1),("max",1)):
            vec = vectors[cap,sign]
            if vec not in computed:
                computed[vec] = intervals(vec,samples)
            lo,hi = computed[vec]
            for summary,value in (("mean",sum(vec)),("lower",lo),("upper",hi)):
                line[label+"_"+summary+"_units"] = value
                line[label+"_"+summary+"_pp"] = pp(value)
        curve.append(line)
    # Use the independent reanalysis at the output boundary only to cross-check
    # the exact interval of every attaining project vector at each first crossing.
    from estimands import bootstrap
    checked = {}
    targets = {"upper_nonnegative":("max_upper_units",0),
               "lower_positive":("max_lower_units",1),
               "lower_benchmark":("max_lower_units",BENCHMARK)}
    crossings = {}
    indices = {0,maximum}
    for key,(field,threshold) in targets.items():
        cap = next((row["cap"] for row in curve if row[field]>=threshold),None)
        crossings[key] = cap
        if cap is not None:
            require(cap==0 or curve[cap-1][field]<threshold, "attained too soon")
            indices.update((max(0,cap-1),cap))
    for i in sorted(indices):
        for sign in (-1,1):
            vec = vectors[i,sign]
            if vec not in checked:
                other = bootstrap([F(x,SCALE) for x in vec])
                require(other==tuple(F(x,TOTAL) for x in computed[vec]), "percentile verification")
                checked[vec] = other
    return curve,crossings,len(checked)


def analyze():
    with Source() as source:
        panel = clients(source)
        bank = read_all(source,panel)[0]
        base,adjustments,changes = inputs(source,panel,bank)
    require(len(PIDS)==30 and TOTAL%20==0 and sum(base.values())==F(-3,400)*TOTAL, "implemented mean")
    strict = sum(base.values())-sum(adjustments.values())
    bounds = [strict+sign*TOTAL//3 for sign in (-1,1)]
    with (RESULTS/"bounds.csv").open() as f:
        stored, = [r for r in csv.DictReader(f) if r["scope"]=="unadapted_loader"]
    require([pp(v) for v in bounds]==[float(stored[k]) for k in ("low_pp","high_pp")],
            "strict missing outcomes")
    moves = [r for p in PIDS for r in sorted(changes[p],key=lambda r:r.uid)]
    require(len({r.uid for r in moves})==len(moves), "duplicate inference ID")
    require(all(r.original==r.switched for r in moves if r.arm=="hidden" or panel[r.pid].ambiguous),
            "valid hidden or ambiguous switch")
    tables = {"loader_moves":[vars(r) for r in moves],
              "loader_caps":[],"loader_crossings":[],"loader_witnesses":[]}
    report = dict(plan_sha256=file_hash(HERE/"LOADER_PLAN.md"),contrast_units=TOTAL,
                  rows=len(moves),arms=Counter(r.arm for r in moves),
                  strict_pp=list(map(pp,bounds)),sets={})
    samples = draws()
    previous = None
    for kind in SETS:
        lo,hi,limits,certs = global_curve(base,changes,kind)
        curve,crossings,checks = local_curve(base,adjustments,changes,kind,panel,samples)
        for side in ("max","min"):
            require([curve[0][side+"_"+key+"_units"] for key in ("mean","lower","upper")]==
                    [TOTAL*F(-3,400),TOTAL*F(-21,1600),TOTAL*F(-7,3600)], "baseline percentiles")
        require(bounds[0]<=lo==curve[-1]["min_mean_units"] and
                curve[-1]["max_mean_units"]==hi<=bounds[1],"scope of conditional bounds")
        if previous:
            require(all(y["min_"+k+"_units"]<=x["min_"+k+"_units"]<=x["max_"+k+"_units"]<=y["max_"+k+"_units"]
                        for x,y in zip(previous,curve,strict=True) for k in ("mean","lower","upper")),
                    "nested state sets")
        previous = curve
        tables["loader_caps"].extend(curve)
        tables["loader_crossings"].extend(limits)
        tables["loader_witnesses"].extend(certs)
        report["sets"][kind] = dict(low=str(F(lo,TOTAL)),high=str(F(hi,TOTAL)),
                                    low_pp=pp(lo),high_pp=pp(hi),
                                    per_project=crossings,checked_vectors=checks)
    return report,tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    require(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,11), "CPython 3.11")
    report,tables = analyze()
    for name,data in tables.items():
        render(RESULTS/(name+".csv"),tabulate(data),args.write)
    render(RESULTS/"loader.json",pretty(report),args.write)
    print("Conditional complete-response sets only. Original Rnj remains unknown.")
    print(pretty(report).decode())


if __name__=="__main__":
    main()
