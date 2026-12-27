"""Post hoc screen of recorded posterior selections at matched referral capacity.

The policy receives only a passed decision's selected request probability
or (for the paired comparator) an order-disagreement indicator. All costs
and residual discrepancies are expectations, never ratings by a reviewer.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import BITS, PROFILES, clients, grid
from display_order import collect
from estimands import mean, percent, ratio
from records import HERE, PIDS, Source, render, require, tabulate
from streams import compare_ledgers, read_all

OUT = HERE / "results"
CAPS = ("matched", "0", "1/8", "1/4", "1/2", "1")
ORDERS = ("disagree", "uniform", "probability")
FIELDS = ("passed", "second", "referred", "accepted", "silent", "mismatch")
COMPARISONS = tuple((cap, rule) for cap in CAPS for rule in ORDERS) + (
    ("threshold", "below_half"), ("replace", "modal"))


@dataclass(frozen=True)
class Group:
    chosen: int         # displayed probability numerator, denominator 10
    disagree: bool      # only the two-answer comparison may rank on this bit


@dataclass(frozen=True)
class Outcome:
    shown: Group
    passed: bool
    calls: int          # how many of the eight disagree with the requested setting
    mass: F


def priority(group, rule):
    if rule == "probability":
        return 10-group.chosen
    if rule == "disagree":
        return int(group.disagree)
    require(rule == "uniform", "unknown ranking")
    return 0


def allocate(groups, rule, volume):
    """Fraction referred in each visible group. Ties use the same probability."""
    require(groups and all(x > 0 for x in groups.values()), "positive pass masses")
    require(0 <= volume <= sum(groups.values()), "infeasible capacity")
    tiers = Counter()
    for g, mass in groups.items():
        tiers[priority(g,rule)] += mass
    flags = {}
    for k in sorted(tiers, reverse=True):
        take = min(tiers[k],volume)
        flags[k] = F(take,tiers[k])
        volume -= take
    require(volume == 0, "unallocated volume")
    return {g:flags[priority(g,rule)] for g in groups}


def outcomes(c, pairs, replace=False):
    """Preserve both initial orders, matched truth weights and typed call comparisons."""
    expected = {t for t in grid(c.pid,c.ambiguous) if t.arm == "stated"}
    require(len(pairs) == len(expected) and {x.task for x in pairs} == expected, "order roster")
    require(len(c.tests) == 8 and len(c.checks) == 2, "check and eight calls")
    for x in pairs:
        p = x.p0, 10-x.p0
        require(x.p0 == x.task.p0() and len(x.shown) == 2 and
                all(type(a) is int and a in BITS for a in x.shown), "invalid pair")
        for choice in x.shown:
            a = int(p[0] < p[1]) if replace else choice
            visible = Group(p[a],not replace and x.shown[0] != x.shown[1])
            for t in BITS:
                yield Outcome(visible, c.checks[t] == c.checks[a],
                              sum(row[t] != row[a] for row in c.tests),
                              F(p[t],20*len(pairs)))


def evaluate(items):
    require(items and sum(i.mass for i in items) == 1 and
            all(i.mass > 0 and 0 <= i.calls <= 8 and i.shown.chosen in (1,5,9)
                for i in items), "invalid distribution")
    survivors = Counter()
    for i in items:
        if i.passed:
            survivors[i.shown] += i.mass
    passed = sum(survivors.values(), F(0))
    disagree = sum((v for g,v in survivors.items() if g.disagree), F(0))
    estimates = {}
    for cap, rule in COMPARISONS:
        if cap == "replace":
            continue
        if cap == "threshold":
            flags = {g:F(g.chosen < 5) for g in survivors}
        else:
            volume = disagree if cap == "matched" else F(cap)*passed
            flags = allocate(survivors,rule,volume) if survivors else {}
            if cap == "matched" and rule == "disagree":
                require(all(flags[g] == int(g.disagree) for g in survivors), "paired baseline")
        extra = rule == "disagree" and cap not in ("0","1")
        estimates[cap,rule] = measure(items,flags,extra)
    return estimates


def measure(items, flags, extra):
    result = {k:F(0) for k in FIELDS}
    for i in items:
        if not i.passed:
            continue
        kept = i.mass*(1-flags[i.shown])
        result["passed"] += i.mass
        result["second"] += extra*i.mass
        result["referred"] += i.mass-kept
        result["accepted"] += kept
        result["silent"] += (i.calls > 0)*kept
        result["mismatch"] += F(i.calls,8)*kept
    require(0 <= result["mismatch"] <= result["silent"] <= result["accepted"] and
            result["accepted"]+result["referred"] == result["passed"] <= 1, "mass accounting")
    return result


def stratum(client,pairs):
    original = list(outcomes(client,pairs))
    scores = evaluate(original)
    substitute = list(outcomes(client,pairs,replace=True))
    scores["replace","modal"] = measure(substitute,defaultdict(F),False)
    for cap in CAPS:
        rows = [scores[cap,rule] for rule in ORDERS]
        require(len({r["accepted"] for r in rows}) == 1, "unequal acceptance")
        for field in ("silent","mismatch"):
            require(rows[-1][field] == min(r[field] for r in rows), "probability ranking")
    return scores


def margins(scores, profiles, ids):
    return {key:{k:mean(scores[p,j][key][k] for p in profiles for j in ids) for k in FIELDS}
            for key in COMPARISONS}


def assemble(scores):
    require(set(scores) == {(p,j) for p in PROFILES for j in PIDS}, "incomplete review strata")
    summary, cells = [], []
    for profile in (*PROFILES,"panel"):
        members = (profile,) if profile != "panel" else PROFILES
        pooled = margins(scores,members,PIDS)
        projects = {j:margins(scores,members,(j,)) for j in PIDS}
        for (cap,rule),v in pooled.items():
            raw = dict(profile=profile,capacity=cap,rule=rule,**v)
            # A separating check accepts only the true file under this law.
            # Every posterior assigns positive mass to both requests.
            resolved = mean(row[cap,rule]["referred"] if row[cap,rule]["passed"]<1 else F(0)
                            for row in projects.values())
            delta = ([row[cap,"disagree"]["mismatch"]-row[cap,rule]["mismatch"]
                      for row in projects.values()] if cap in CAPS else None)
            summary.append(dict(raw,**{k+"_pct":percent(v[k]) for k in FIELDS},
                                silent_given_accept_pct=percent(ratio(v["silent"],v["accepted"])),
                                mismatch_given_accept_pct=percent(ratio(v["mismatch"],v["accepted"])),
                                resolved_referred_pct=percent(resolved),
                                lower=sum(x>0 for x in delta) if delta else None,
                                equal=sum(x==0 for x in delta) if delta else None,
                                higher=sum(x<0 for x in delta) if delta else None))
        for j in PIDS:
            estimates = projects[j]
            base = estimates["0","uniform"]
            matched = {r:estimates["matched",r] for r in ORDERS}
            cells.append(dict(profile=profile,project=j,passed=base["passed"],
                              referred=matched["disagree"]["referred"],
                              accepted=matched["disagree"]["accepted"],
                              **{r+"_"+k:v[k] for r,v in dict(base=base,**matched).items()
                                 for k in ("silent","mismatch")}))
    return {"review_budget":summary, "review_strata":cells}


def compare_rotation(scores):
    """Check only after computing results, including the different event denominator."""
    with (OUT/"triage_cells.csv").open(encoding="utf8",newline="") as f:
        old = [r for r in csv.DictReader(f) if r["arm"] == "posterior" and r["rule"] in ("check","order")]
    require(len(old) == len({(r["profile"],r["project"],r["rule"]) for r in old}) == 180,
            "rotation coverage")
    for r in old:
        mode = ("matched","disagree") if r["rule"] == "order" else ("0","uniform")
        v = scores[r["profile"],r["project"]][mode]
        for before,now in zip(("pass","second_order","flag","accept","mismatch"),
                              ("passed","second","referred","accepted","mismatch"),strict=True):
            require(F(r[before]) == v[now], "rotation "+before)
        # A uniformly omitted input removes the sole discrepancy in one rotation out of eight.
        omitted = v["mismatch"] if v["silent"] == 8*v["mismatch"] else F(0)
        require(F(r["silent"]) == v["silent"]-omitted, "rotation event")


def compute(panel,bank):
    blocks = defaultdict(list)
    for profile,x,_ in collect(panel,bank,"main"):
        blocks[profile,x.task.pid].append(x)
    scores = {(p,j):stratum(panel[j],pairs) for (p,j),pairs in blocks.items()}
    tables = assemble(scores)
    compare_rotation(scores)
    return tables


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--write",action="store_true")
    args = arg.parse_args()
    with Source() as src:
        panel = clients(src)
        bank,_,_ = read_all(src,panel)
        compare_ledgers(src,bank)
        tables = compute(panel,bank)
    for name,rows in tables.items():
        render(OUT/(name+".csv"),tabulate(rows),args.write)
    print("90 posterior strata, 180 comparisons to rotating checks. No human ratings or new inference.")


if __name__ == "__main__":
    main()
