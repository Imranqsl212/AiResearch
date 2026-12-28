"""Check the consequences of fixed service order using matched intervals.

See SEQUENCE_PLAN.md. No change to H1, model calls or sampling claims.
Gap j follows one-based request j in a main lane. A pair at a, b with a < b
straddles that gap exactly when a <= j < b. Count boundaries, not seconds.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from itertools import combinations
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import PROFILES, REPEAT, clients, schedule, text_hash
from records import HERE, PIDS, Source, instant, render, require, tabulate
from streams import read_all

SERIES = ("rows", "rate_distinct", "rate_shared")


def stab(intervals):
    """An attaining cut set and a disjoint witness of the same size."""
    ordered = sorted(intervals, key=lambda ab:(ab[1],ab[0]))
    gaps, lower = [], []
    for a,b in ordered:
        require(type(a) is int and type(b) is int and 0 < a < b, "pair positions")
        if not gaps or gaps[-1] < a:
            gaps.append(b-1)
            lower.append((a,b))
    require(all(any(a <= j < b for j in gaps) for a,b in ordered), "incomplete cover")
    require(len(lower) == len(gaps) and all(b <= c for (_,b),(c,_) in zip(lower,lower[1:])),
            "non-disjoint lower certificate")
    return gaps,lower


def cover(intervals, start, end):
    """Optimize 0, 1, 2 boundaries. Verify by enumerating every legal gap set."""
    gaps, lower = stab(intervals)
    require(all(start <= a < b <= end for a,b in intervals), "interval outside block")
    # Moving each cut right up to the first covered end loses no covered pair.
    endpoints = sorted({b-1 for a,b in intervals})
    masks = {j:sum(1<<k for k,(a,b) in enumerate(intervals) if a <= j < b)
             for j in range(start,end)}
    best = [(0,())]
    for k in (1,2):
        count,chosen = best[-1]
        for js in combinations(endpoints,k):
            n = sum(any(a<=j<b for j in js) for a,b in intervals)
            if n>count:
                count,chosen = n,js
        best.append((count,chosen))
    full = [0, max((v.bit_count() for v in masks.values()),default=0)]
    full.append(max(full[1],max(((u|v).bit_count() for u,v in combinations(masks.values(),2)),
                                default=0)))
    require(full == [n for n,_ in best] and
            all((n == len(intervals)) == (len(gaps) <= k) for k,(n,_) in enumerate(best)),
            "all-gap enumeration")
    return gaps,lower,best


def order(panel, bank, profile, texts):
    """Do not infer position from timestamps alone. Check recorded lane indices."""
    base = []
    size = 0
    for mode in ("main","repeat","table"):
        stream = sorted(bank[mode,profile].values(),key=lambda d:d.index)
        require(all(d.index == i and d.state=="valid" and d.choice in (0,1)
                    and instant(d.launched) <= instant(d.ended)
                    and d.prompt==text_hash(texts[mode][d.task])
                    for i,d in enumerate(stream,1)), "incomplete, reordered or invalid lane")
        require(all(instant(a.ended) <= instant(b.launched) for a,b in zip(stream,stream[1:])),
                "overlapping calls")
        keys = [d.task for d in stream]
        if mode=="main":
            base = keys
            size = len(stream)
        keep = set(REPEAT) if mode=="repeat" else set(panel)
        require(keys == [t for t in base if t.pid in keep] and len(keys)==len(set(keys)),
                "relative positions changed")
        if mode=="repeat":
            require(all(d.request == bank["main",profile][d.task].request for d in stream),
                    "non-identical repeat")
    require(size==len(texts["main"]) and set(base)==set(texts["main"]), "incomplete main sequence")
    blocks = defaultdict(list)
    for t in base:
        blocks[t.pid].append(bank["main",profile][t].index)
    require(set(blocks)==set(panel), "unobserved project")
    for pid,ids in blocks.items():
        require(ids == list(range(ids[0],ids[-1]+1)) and len(ids)==(44 if panel[pid].ambiguous else 72),
                "non-contiguous project")
    return blocks


def verify_text(a,b,rows):
    left,right = a.splitlines(), b.splitlines()
    require(len(left)==len(right), "line count")
    changes = [j for j,(x,y) in enumerate(zip(left,right)) if x!=y]
    if rows:
        require(len(changes)==2 and changes[1]==changes[0]+1 and
                [left[j] for j in changes]==[right[j] for j in reversed(changes)] and
                all(left[j].endswith("/10") for j in changes), "probability lines")
    else:
        require(len(changes)==1 and left[changes[0]]=="Its value is r = 1/10." and
                right[changes[0]]=="Its value is r = 9/10.", "rate lines")


def pair_rows(panel, decisions, texts, profile):
    seen = set()
    for t,d in sorted(decisions.items(),key=lambda kv:kv[1].index):
        c=panel[t.pid]
        if t.arm=="posterior" and t.first==0:
            series="rows"
            other=t._replace(first=1)
        elif t.arm=="stated" and t.rate==1:
            series="rate_shared" if c.ambiguous else "rate_distinct"
            other=t._replace(rate=9)
        else:
            continue
        require(not {t,other} & seen, "non-matching pair")
        seen.update((t,other))
        e=decisions[other]
        verify_text(texts[t],texts[other],series=="rows")
        a,b=sorted((d.index,e.index))
        earlier=(("file0","file1") if series=="rows" else ("low","high"))[d.index>e.index]
        change=d.choice!=e.choice
        if not change:
            kind="same"
        elif series=="rows":
            kind="first" if d.choice==0 else "second"
        elif c.ambiguous:
            kind="ambiguous"
        else:
            require(t.obs in (0,1) and t.p0()+other.p0()==10, "rate polarity")
            kind="optimal" if e.choice==t.obs else "reversed"
            require((kind=="optimal")==all(x.choice==int(x.task.p0()<5) for x in (d,e)),
                    "rate classification")
        different=sum(q[d.choice]!=q[e.choice] for q in c.tests)
        require(different==sum(c.mask)*change, "different output count")
        yield dict(series=series,profile=profile,project=t.pid,early=earlier,a=a,b=b,gap=b-a,
                   file_a=(d if d.index==a else e).choice,file_b=(e if d.index==a else d).choice,
                   kind=kind,switched=int(change),changed_calls=different,
                   both_pass=int(c.both and change))
    require(seen == {t for t in decisions if t.arm in ("stated","posterior")}, "incomplete pairs")


def encode(ids):
    return " ".join(map(str,ids))


def certificates(blocks, pairs, panel):
    grouped=defaultdict(list)
    for r in pairs:
        grouped[r["profile"],r["project"],r["series"]].append(r)
    records=[]
    for profile in PROFILES:
        for pid in PIDS:
            c=panel[pid]
            ids=blocks[profile][pid]
            for series in ("rows","rate_shared" if c.ambiguous else "rate_distinct"):
                lines=grouped.pop((profile,pid,series))
                require(len(lines)==(8 if series=="rows" else 4)*(1 if c.ambiguous else 2),
                        "number of matched pairs")
                spans=sorted((r["a"],r["b"]) for r in lines if r["switched"])
                gaps,lower,best=cover(spans,ids[0],ids[-1])
                rec=dict(series=series,profile=profile,project=pid,start=ids[0],end=ids[-1],
                         pairs=len(lines),switches=len(spans),different_per_switch=sum(c.mask),
                         minimum=len(gaps),after=encode(gaps),witness=encode(f"{a}-{b}" for a,b in lower))
                for k,(n,chosen) in enumerate(best):
                    remaining=len(spans)-n
                    rec.update({f"hits_{k}":n,f"cuts_{k}":encode(chosen),
                                f"uncovered_{k}":remaining,f"changed_calls_{k}":remaining*sum(c.mask)})
                records.append(rec)
    require(not grouped, "unexpected blocks")
    return records


def aggregate(pairs,certs):
    out=[]
    for series in SERIES:
        for profile in ("panel",*PROFILES):
            def selected(r):
                return r["series"]==series and profile in ("panel",r["profile"])
            pool=list(filter(selected,pairs))
            scope=list(filter(selected,certs))
            require(len(pool)==sum(r["pairs"] for r in scope) and
                    sum(r["switched"] for r in pool)==sum(r["switches"] for r in scope) and
                    sum(r["changed_calls"] for r in pool)==sum(r["changed_calls_0"] for r in scope),
                    "coverage totals")
            for early in ["all",*sorted({r["early"] for r in pool})]:
                cells=[r for r in pool if early in ("all",r["early"])]
                ordered=sorted(r["gap"] for r in cells)
                require(ordered,"empty stratum")
                n=len(ordered)
                counts=Counter(r["kind"] for r in cells)
                row=dict(series=series,profile=profile,early=early,pairs=n,switched=n-counts["same"],
                         **{k:counts[k] for k in ("first","second","optimal","reversed","ambiguous")},
                         both_pass=sum(r["both_pass"] for r in cells),
                         changed_calls=sum(r["changed_calls"] for r in cells),calls=8*n,
                         min_gap=ordered[0],median_gap=(ordered[n//2]+ordered[(n-1)//2])/2,
                         max_gap=ordered[-1])
                budget=dict(blocks=len(scope),minimum=sum(r["minimum"] for r in scope),
                            max_minimum=max(r["minimum"] for r in scope))
                for k in range(3):
                    budget[f"above_{k}"]=sum(r["minimum"]>k for r in scope)
                    for name in ("uncovered","changed_calls"):
                        col=f"{name}_{k}"
                        budget[col]=sum(r[col] for r in scope)
                # Split counts by chronology, but never refit the cover to a stratum.
                row.update({key:(v if early=="all" else None) for key,v in budget.items()})
                out.append(row)
    return out


def crosscheck(summary):
    def read(name):
        with (HERE/"results"/name).open(encoding="utf8",newline="") as f:
            return list(csv.DictReader(f))
    ref={r["profile"]:r for r in read("pairs.csv") if r["arm"]=="posterior" and r["axis"]=="first"}
    rates={(r["profile"],int(r["shared"])):r for r in read("reversals.csv")}
    for r in summary:
        if r["early"]!="all":
            continue
        name=r["profile"]
        if r["series"]=="rows":
            other=ref[name]
            check=dict(pairs="n",switched="changed",first="follows_first",second="follows_second",
                       changed_calls="outputs",both_pass="mask",calls="checked")
        else:
            shared=int(r["series"]=="rate_shared")
            other=rates[name,shared]
            check=dict(pairs="pairs")
            if shared:
                check["ambiguous"]="changes_ambiguous"
                require(other["correct"]==other["reversed"]=="" and not (r["optimal"] or r["reversed"]),
                        "no modal choice on a shared result")
            else:
                check.update(optimal="correct",reversed="reversed")
            require(r["switched"]==int(other["pairs"])-int(other["same"]),"rate totals")
        require(all(r[k]==int(other[c]) for k,c in check.items()),"matched comparison " + name)


def compute(panel,bank):
    texts={mode:dict(schedule(panel,mode)) for mode in ("main","repeat","table")}
    blocks={}
    pairs=[]
    for name in PROFILES:
        blocks[name]=order(panel,bank,name,texts)
        require(blocks[name]==blocks[PROFILES[0]],"profile order differs")
        pairs.extend(pair_rows(panel,bank["main",name],texts["main"],name))
    pairs.sort(key=lambda r:(r["series"],r["profile"],r["a"]))
    certs=certificates(blocks,pairs,panel)
    summary=aggregate(pairs,certs)
    crosscheck(summary)
    return {"sequence_pairs":pairs,"sequence_boundaries":certs,"sequence_summary":summary}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    with Source() as s:
        panel=clients(s)
        bank,_,_=read_all(s,panel)
    tables=compute(panel,bank)
    for name,data in tables.items():
        render(HERE/"results"/(name+".csv"),tabulate(data),args.write)
    for r in tables["sequence_summary"]:
        if r["profile"]=="panel" and r["early"]=="all":
            print(r["series"], r["pairs"], "pairs,", r["minimum"], "minimum cuts,",
                  [r["uncovered_"+str(i)] for i in range(3)],"uncovered at 0/1/2 cuts per block")
    print("Fixed recorded order. No inference about causes of individual switches.")


if __name__=="__main__":
    main()
