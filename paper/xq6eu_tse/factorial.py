"""Exact descriptive factorial decomposition on complete, binary response grids.

The input is the physical file, not the correctness of the answer. The analysis
is retrospective. It cannot identify internal strategies or estimate a causal
effect free of generation drift. Run after recount.py. No original scorer.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import combinations, product
from math import prod
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import ARMS, PROFILES, REPEAT, clients
from records import HERE, PIDS, Source, require, render, tabulate
from streams import VALID, read_all

PRESENTATION = frozenset("LMP")
EVIDENCE = frozenset("OR")
SIGNS = (-1, 1)


def mean(xs):
    values = list(xs)
    return F(sum(values), len(values))


def signed(t, mode):
    # File 1 is positive. Letter A denotes t.flip. The menu starts with
    # letter t.menu (A=0), so its leading physical file is t.flip XOR t.menu.
    factors = {}
    if mode != "value":
        factors["L"] = 2*t.flip-1
    factors["M"] = 2*(t.flip ^ t.menu)-1
    if t.first >= 0:
        factors["P"] = 2*t.first-1
    if t.obs != 2:
        factors["O"] = 2*t.obs-1
    if t.rate in (1,9):
        factors["R"] = 1 if t.rate == 9 else -1
    return "".join(factors), tuple(factors.values())


def terms(names):
    for i in range(len(names)+1):
        yield from ("".join(ts) for ts in combinations(names, i))


def code(names, point, term):
    return prod(point[names.index(c)] for c in term)


def project(names, values):
    """All signed cross-products, retaining a separate constant per block."""
    require(len(names) == len(set(names)) and set(names) <= PRESENTATION | EVIDENCE, "factor names")
    require(set(values) == set(product(SIGNS, repeat=len(names))) and
            all(type(y) is int and y in SIGNS for y in values.values()), "incomplete binary grid")
    beta = {term: mean(y * code(names, x, term) for x,y in values.items()) for term in terms(names)}
    require(sum(b*b for b in beta.values()) == 1, "mean square")
    for x,y in values.items():
        require(sum(b * code(names, x, term) for term,b in beta.items()) == y, "inverse failed")
    return beta


def switch(names, values, beta, axes):
    """A joint flip changes precisely those products containing an odd number of flipped axes."""
    mask = set(axes)
    require(mask and mask <= set(names), "unknown axis")
    predicted = sum((v*v for term,v in beta.items() if len(mask & set(term)) % 2), F(0))
    observed = mean(v != values[tuple(-d if k in mask else d for k,d in zip(names, p, strict=True))]
                    for p,v in values.items())
    require(observed == predicted, "paired fraction " + axes)
    return predicted


def redraw(names, values, vary=PRESENTATION):
    """Enumerate two independent uniform layouts (including draws of the same one)."""
    groups = defaultdict(list)
    for point,y in values.items():
        evidence = tuple(v for k,v in zip(names, point, strict=True) if k not in vary)
        groups[evidence].append(y)
    return mean(mean(a != b for a,b in product(g, repeat=2)) for g in groups.values())


def decompose(block, client, mode):
    values, losses = {}, []
    keys, = {signed(t,mode)[0] for t,_ in block}
    d = F(sum(client.mask), 8)
    for task,dec in block:
        require(dec.state == VALID and dec.choice in (0,1), "requires a physical file at every point")
        x = signed(task,mode)[1]
        require(x not in values, "factor alias")
        values[x] = 2*dec.choice-1
        # Direct expected risk by the requested reference, visiting all eight inputs.
        weights = (task.p0(), 10-task.p0())
        losses.append(F(sum(w * (test[requested] != test[dec.choice])
                            for requested,w in enumerate(weights) for test in client.tests), 80))
    b = project(keys, values)
    for factor in keys:
        switch(keys, values, b, factor)
    if "L" in keys:
        switch(keys, values, b, "LM")
    b_or = b.get("OR", F(0))
    gain = F(2,5)*d*b_or
    require(gain == d/2-mean(losses), "posterior algebra")
    def power(predicate):
        return sum((v*v for term,v in b.items() if predicate(set(term))), F(0))
    pure = power(lambda s: s and s <= PRESENTATION)
    mixed = power(lambda s: s & PRESENTATION and s & EVIDENCE)
    single = [b.get(k, F(0))**2 for k in "LMPOR"]
    checks = dict(constant=b[""]**2, letter=single[0], menu=single[1], probability=single[2],
                  layout_products=pure-sum(single[:3]), observation=single[3],
                  rate=single[4], observation_rate=b_or**2, layout_evidence=mixed)
    require(sum(checks.values()) == 1 and min(checks.values()) >= 0, "groups")
    prob = redraw(keys, values)
    require(2*prob == pure+mixed, "redraw decomposition")
    # For comparability with the smaller layout set, keep posterior row order fixed.
    fixed_order = redraw(keys, values, set("LM"))
    require(2*fixed_order == power(lambda s: s & set("LM")), "common layout axes")
    return dict(**checks, interface=pure+mixed, redraw=prob, redraw_outputs=d*prob,
                redraw_both_pass=prob*int(client.both and d>0), match_signed=b_or,
                letters_menu=fixed_order, letters_menu_outputs=d*fixed_order,
                gain=gain, loss=mean(losses)), b, len(values)


def blocks(panel, bank):
    # The reasoning profile had invalid terminal records. No binary surrogate is imputed.
    for mode in ("main","table","repeat","value"):
        for name in PROFILES:
            by_cell = defaultdict(list)
            for task,dec in bank[mode, name].items():
                if task.arm in ARMS:
                    by_cell[task.pid,task.arm].append((task,dec))
            roster = REPEAT if mode in ("repeat","value") else PIDS
            require(set(by_cell) == set(product(roster, ARMS)), "factorial roster")
            for pid,arm in product(roster, ARMS):
                c = panel[pid]
                stats, beta, count = decompose(by_cell[pid,arm], c, mode)
                yield dict(mode=mode, profile=name, project=pid, arm=arm, observations=count,
                           shared=int(c.ambiguous), distance=sum(c.mask), both=int(c.both)), stats, beta


def compact(rows):
    for identity,stats,beta in rows:
        # Include signs and all zeroes. A blank would be ambiguous between zero and absent.
        coefficients = " ".join((k or "1")+"="+str(b) for k,b in beta.items())
        yield dict(**identity, **{k:str(v) for k,v in stats.items()}, signed_coefficients=coefficients)


def summarize(rows):
    scopes = {"main":("main", PIDS), "common":("main", REPEAT),
              "table":("table", PIDS), "repeat":("repeat", REPEAT), "value":("value", REPEAT)}
    for scope,(mode,roster) in scopes.items():
        for name in ("panel", *PROFILES):
            for arm in ARMS:
                group = [(r,s) for r,s,_ in rows if r["mode"]==mode and r["project"] in roster and
                         r["arm"]==arm and (name=="panel" or name==r["profile"])]
                expected = len(roster) * (len(PROFILES) if name=="panel" else 1)
                require(len(group)==expected, "scope incomplete")
                inputs = sum(r["observations"] for r,_ in group)
                nums = {k:mean(s[k] for _,s in group) for k in group[0][1]}
                yield dict(scope=scope, profile=name, arm=arm, blocks=len(group), projects=len(roster),
                           choices=inputs, **{k+"_pct":round(float(v*100),10) for k,v in nums.items()},
                           exact_gain=str(nums["gain"]), exact_loss=str(nums["loss"]),
                           exact_interface=str(nums["interface"]), exact_redraw=str(nums["redraw"]))


def compare(rows, root):
    with (root/"projects.csv").open(newline="") as f:
        saved = {r["project"]:r for r in csv.DictReader(f)}
    with (root/"pairs.csv").open(newline="") as f:
        paired = list(csv.DictReader(f))
    for r,s,_ in rows:
        if r["mode"] != "main":
            continue
        old = saved[r["project"]]
        if r["arm"] == "stated":
            require(s["gain"] == F(old[r["profile"]+"_delta_exact"]), "direct project contrast")
        require(abs(100*s["loss"] - F(old[r["profile"]+"_"+r["arm"]+"_pct"])) < F(1,10**8), "arm")
    for q in paired:
        factor = dict(flip="LM",label_only="L",menu="M",first="P",observation="O",rate="R")[q["axis"]]
        n = count = changed = 0
        for r,_,beta in rows:
            if r["mode"]!="main" or r["arm"]!=q["arm"] or q["profile"] not in (r["profile"],"panel"):
                continue
            if factor not in beta:
                continue
            support = r["observations"]//2
            p = sum(b*b for term,b in beta.items() if len(set(term)&set(factor)) % 2)
            n += support
            count += support*p
            changed += support*p*r["distance"]
        require([n,count,changed] == [int(q[k]) for k in ("valid","changed","outputs")],
                "independent switch totals " + q["axis"])


def intervals(rows):
    """Describe project-composition sensitivity. Separate from registered H1."""
    from estimands import bootstrap
    for arm in ARMS:
        for outcome in ("redraw","redraw_outputs","redraw_both_pass","letters_menu","letters_menu_outputs"):
            effects = []
            for pid in PIDS:
                items = [s[outcome] for r,s,_ in rows if r["mode"]=="main" and
                         r["project"]==pid and r["arm"]==arm]
                require(len(items)==len(PROFILES), "missing profile")
                effects.append(mean(items))
            lo,hi = bootstrap(effects)
            yield dict(arm=arm, quantity=outcome, projects=len(effects), exact=str(mean(effects)),
                       estimate_pct=round(float(100*mean(effects)), 10), low_pct=round(float(100*lo), 10),
                       high_pct=round(float(100*hi), 10))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--results", type=Path, default=HERE/"results")
    a = parser.parse_args()
    with Source() as src:
        panel = clients(src)
        bank,_,_ = read_all(src, panel)
        rows = list(blocks(panel, bank))
    compare(rows, a.results)
    render(a.results/"factorial_cells.csv", tabulate(compact(rows)), a.write)
    totals = list(summarize(rows))
    render(a.results/"factorial.csv", tabulate(totals), a.write)
    render(a.results/"redraw.csv", tabulate(intervals(rows)), a.write)
    print("All", len(rows), "binary grids reconstructed. Direct loss and matched switches agree.")
    for t in totals[:3]:
        print(t["arm"], "redraw", t["exact_redraw"], "gain", t["exact_gain"])


if __name__ == "__main__":
    main()
