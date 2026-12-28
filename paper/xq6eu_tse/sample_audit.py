"""Recompute the distinct B, C and D questions in historical S9.

Read the per-repository fact files as data. Never import archived scoring code or
execute a repository. New input weights applied to old choices are not new replies.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
from itertools import product
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from history import checked_archive, rows, expect
from records import HERE, decode, pin, render, require, tabulate

FRAMES = "RET"
SUBSETS = ("all", "tests", "other")


def mean(seq):
    vals = list(seq)
    return F(sum(vals),len(vals)) if vals else None


def pct(v):
    return None if v is None else round(float(v*100),8)


def inputs(arc, frame):
    bodies, choices = [], {}
    sensitive, settings = {}, defaultdict(Counter)
    for row in rows(arc,"results/inventory.csv"):
        if row["frame"] != frame or row["status"] != "ok":
            continue
        repo = row["repo"]
        record = decode(gzip.decompress(arc.read("inputs/facts/"+row["repo_id"]+".json.gz")))
        require(record["status"] == "ok" and record["row"]["repo"] == repo and
                record["facts_sha256"] == row["facts_sha256"] and record["commit"] == row["commit"],
                "input facts")
        facts = record["facts"]
        registered = Counter()
        ckeys = set()
        for doc in facts["files"]:
            subset = doc["subset"]
            require(subset in SUBSETS[1:], "source subset")
            for kind,_,_,name,h in doc["sites"]:
                if kind == "B":
                    registered[h] += 1
                elif kind == "C":
                    op = facts["C"][h]
                    require(op["api"] == name and op["diff"] in (0,1), "operation")
                    for s in (subset, "all"):
                        k = s, name, repo, h
                        require(sensitive.setdefault(k,op["diff"]) == op["diff"], "unstable input")
                    ckeys.add(h)
                elif kind == "D":
                    require(h in ("True","False","omitted") and name == "json.dumps", "setting site")
                    settings[repo,subset,doc["path"]][h] += 1
        require(set(facts["C"]) == ckeys and registered.keys() == facts["B"].keys(), "input coverage")
        for i,h in enumerate(sorted(registered),1):
            r = facts["B"][h]
            require(r["byte_diff"] == int(r["space_diff"] or r["escape_diff"]), "wire factors")
            bodies.append((i,repo,h,dict(r,occurrences=registered[h])))
    for n,(rank,repo,h,r) in enumerate(sorted(bodies),1):
        choices[repo,h] = dict(r, rotation=n, within=rank, selected=int(n <= 200))
    return choices, sensitive, settings


def literal_requests(arc, frame, bank, reference):
    observed = {k:dict(v) for k,v in bank.items()}
    for row in rows(arc,"results/B_fixtures.csv"):
        if row["frame"] != frame:
            continue
        item = observed.pop((row["repo"],row["fixture"]))
        label = ("neither","spaces","escape","both")[item["space_diff"]+2*item["escape_diff"]]
        expect(row, factor=label, **item)
    require(not observed, "request coverage")
    for arm in ("rotation","all"):
        use = [(repo,x) for (repo,_),x in bank.items() if arm == "all" or x["selected"]]
        count = Counter(repo for repo,_ in use)
        changes = Counter(repo for repo,x in use if x["byte_diff"])
        result = dict(n=len(use), projects=len(count), byte_diff=changes.total(),
                      decoded_diff=sum(x["decoded_diff"] for _,x in use),
                      space_diff=sum(x["space_diff"] for _,x in use),
                      escape_diff=sum(x["escape_diff"] for _,x in use),
                      largest=max(count.values(), default=0))
        require(all(reference[arm][key] == v for key,v in result.items()), "B totals")
        equal = pct(mean(F(changes[repo], n) for repo,n in count.items()))
        require(reference[arm]["project_byte_diff_pct"] == equal, "B equal project")
        yield dict(frame=frame,scope=arm,**result,project_byte_pct=equal)


def choices(arc):
    """Reconstruct the old menu choices without importing either set of scoring routines."""
    bank = {}
    for rec in rows(arc,"inputs/choices/ledgers.csv"):
        profile = rec["profile"]
        name = f"inputs/choices/{profile}.csv"
        pin(arc.read(name),rec["choices"],"older selection table")
        unique, factors, screen, ops = set(), set(), Counter(), defaultdict(Counter)
        for x in rows(arc,name):
            require(x["profile"] == profile and x["uid"] not in unique, "decision identity")
            unique.add(x["uid"])
            t = tuple(int(x[k]) for k in ("shown","flip","order"))
            supplied = x["choice"]
            arm, rate, api = x["arm"], int(x["rate"]), x["api"]
            factors.add((arm,rate,api,*t))
            target_setting = 1-t[0] if rate == 1 else t[0]
            truth = "BA"[target_setting] if t[1] else "AB"[target_setting]
            require(supplied in ("A","B","unusable") and truth == x["target"], "earlier label")
            hit = supplied == truth
            if arm == "order":
                screen[t[0]] += int(hit)
            else:
                ops[api][arm,"lost"] += int(supplied == "unusable")
                ops[api][arm,"right"] += int(hit)
        expected = {(a,r,api,*signs) for api in ops
                    for a,r in [("order",0),("raw",1),("raw",9),("provided",1),("provided",9)]
                    for signs in product(range(2),repeat=3)}
        require(len(ops) == 24 and len(unique) == 960 and factors == expected, "old grid")
        require(profile not in bank, "duplicate profile")
        bank[profile] = (min(screen[i] for i in range(2)) >= 72,ops)
    require(len(bank) == 15, "older roster")
    return bank


def operation_loss(c, arm, sensitivity):
    invalid = c[arm,"lost"]
    low = c[arm,"right"]
    high = 16 - invalid - low
    require(min(invalid,low,high)>=0, "invalid count")
    return (invalid + sensitivity*(F(low,10) + F(9*high,10)))/16


def transport(frame, subset, flags, archive_choices, reference, records):
    cells = defaultdict(lambda:defaultdict(list))
    unique = {}
    for (s,api,repo,h),v in flags.items():
        if s == subset:
            cells[api][repo].append(v)
            require(unique.setdefault((api,h),v) == v, "typed consistency")
    operations = []
    for api,group in sorted(cells.items()):
        projects = [F(sum(v),len(v)) for v in group.values()]
        n = sum(map(len,group.values()))
        hits = sum(sum(v) for v in group.values())
        operations.append(dict(frame=frame,subset=subset,api=api,projects=len(group), n=n,
                               sensitive=hits, pooled_pct=pct(F(hits,n)), project_pct=pct(mean(projects))))
    total = sum(v["n"] for v in operations)
    diffs = sum(v["sensitive"] for v in operations)
    weights = {op:mean(F(sum(x),len(x)) for x in g.values()) for op,g in cells.items()}
    rates = {}
    for key,(passed,decisions) in archive_choices.items():
        scores = [mean(operation_loss(decisions[op],arm,w) for op,w in weights.items())
                  for arm in ("raw","provided")]
        benefit = scores[0]-scores[1] if weights else None
        r = records.pop((frame,subset,key))
        expect(r,screen=passed,operations=len(cells))
        require(all(r[k]=="" if val is None else F(r[k])==F(str(pct(val)))
                    for k,val in zip(("raw_pct","provided_pct","benefit_pp"),[*scores,benefit])),
                "C transfer " + key)
        if weights:
            rates[key] = benefit
    counts = dict(projects=len({p for g in cells.values() for p in g}),
                  operations=len(cells), inputs=total, sensitive=diffs, unique=len(unique),
                  project_pct=pct(mean(weights.values())), micro_pct=pct(F(diffs,total)) if total else None)
    require(all(reference[k]==v for k,v in counts.items()),"C operation tally")
    directions = dict(better=sum(k>0 for k in rates.values()), worse=sum(k<0 for k in rates.values()),
                      equal=sum(k==0 for k in rates.values()))
    require(all(reference["all"][k]==v for k,v in directions.items()),"C benefit signs")
    return dict(frame=frame,subset=subset,**counts,**directions),operations


def file_fold(items):
    """Per held-out file, predict the majority of all remaining calls (True in a tie)."""
    require(len(items) >= 2 and all(t+f > 0 and min(t,f) >= 0 for t,f in items), "file split")
    pos, neg = (sum(x[i] for x in items) for i in range(2))
    misses = ties = 0
    for t,f in items:
        choose_true = pos-t >= neg-f
        misses += f if choose_true else t
        ties += int(pos-t == neg-f)
    return pos,neg,misses,ties


def settings(frame, subset, sites, summary):
    for analysis in ("explicit","including_omitted"):
        by_repo = defaultdict(list)
        for (repo,group,path), counts in sites.items():
            if subset not in ("all",group):
                continue
            t, f = counts["True"], counts["False"]
            if analysis != "explicit":
                t += counts["omitted"]
            if t+f:
                by_repo[repo].append((t,f))
        tests = [file_fold(x) for x in by_repo.values() if len(x)>1]
        n = sum(a+b for a,b,_,_ in tests)
        result = dict(with_any=len(by_repo),calls_before=sum(a+b for v in by_repo.values() for a,b in v),
                      projects=len(tests),n=n,true=sum(x[0] for x in tests),
                      false=sum(x[1] for x in tests), training_ties=sum(x[3] for x in tests),
                      local_pct=pct(mean(F(m,a+b) for a,b,m,_ in tests)),
                      false_pct=pct(mean(F(a,a+b) for a,b,m,_ in tests)),
                      true_pct=pct(mean(F(b,a+b) for a,b,m,_ in tests)),
                      false_minus_local_pp=pct(mean(F(a-m,a+b) for a,b,m,_ in tests)))
        require(all(summary[analysis][k] == v for k,v in result.items()), "D settings " + frame)
        yield dict(frame=frame,subset=subset,analysis=analysis,**result)


def recount(arc):
    ref = decode(arc.read("results/summary.json"))["frames"]
    scores = {(x["frame"],x["subset"],x["profile"]):x for x in rows(arc,"results/C_profiles.csv")}
    profiles = choices(arc)
    require(len(scores)==len(profiles)*len(FRAMES)*len(SUBSETS),"profile scores")
    b,c,ops,d = [],[],[],[]
    for frame in FRAMES:
        original = ref[frame]
        bodies, flags, sites = inputs(arc,frame)
        b.extend(literal_requests(arc,frame,bodies,original["B"]))
        for subset in SUBSETS:
            totals,details = transport(frame,subset,flags,profiles,original["C"][subset],scores)
            c.append(totals)
            ops.extend(details)
            d.extend(settings(frame,subset,sites,original["D"][subset]))
    require(not scores, "unexpected scores")
    seen = {(x["frame"],x["subset"],x["api"]):x for x in ops}
    for row in rows(arc,"results/C_operations.csv"):
        if int(row["n"]):
            x = seen.pop((row["frame"],row["subset"],row["api"]))
            expect(row,**x)
        else:
            expect(row,projects=0,sensitive=0)
    require(not seen,"omitted operations")
    return dict(sample_b=b,sample_c=c,sample_operations=ops,sample_d=d)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opt = parser.parse_args()
    with checked_archive(9) as s9:
        for name, table in recount(s9).items():
            render(HERE/"results"/(name+".csv"),tabulate(table),opt.write)
            print(name,len(table),"checked rows")
