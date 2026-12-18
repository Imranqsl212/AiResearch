"""Reweight cards, separate attempted and returning callers and score fixed baselines."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb

from .archive import COMPLETE, EDITION, check, load
from . import callers, pairs
from .produce import csv_bytes, json_bytes

OUT = EDITION / "results"
DENOM = dict(direct=1, evidence=1, exact=2, delta=40, one=1, two=1)


def entry(block,frame):
    exp = pairs.counts(block,"direct")
    obs = pairs.counts(block,"evidence")
    return dict(series=block.code,case=block.case,project=frame[block.case]["project"],
                high=block.cards["high"],low=block.cards["low"],
                direct=exp["passed"],evidence=obs["passed"],exact=obs["exact"],
                delta=obs["valid"]+8*obs["hits"]-10*obs["mask_valid"],
                one=obs["no_collision"],two=1-obs["two_collisions"])


def weights(items):
    by_string = defaultdict(list)
    for r in items:
        by_string[r["high"],r["low"]].append(r)
    check(items and len({r["case"] for r in items}) == len(items), "site units")
    counts = dict(Counter(str(len(v)) for v in by_string.values()))
    def report(groups):
        return {key:str(sum(Fraction(sum(x[key] for x in g),len(g)*denom)
                           for g in groups)/len(groups)) for key,denom in DENOM.items()}
    full = {k:sum(r[k] for r in items) for k in DENOM}
    deletions = {r["case"]:{k:v-r[k] for k,v in full.items()} for r in items}
    return dict(sites=len(items),keys=len(by_string),multiplicity=counts,
                per_key=report(by_string.values()),per_site=report([items]),
                totals=full,delete=deletions)


def attempted(table,sample,successful):
    check(successful < sample and all(sample < set(t) for t in table.values()), "attendance")
    groups = dict(all=sorted(next(iter(table.values()))),attempted=sorted(sample),
                  returning=sorted(successful),excluded=sorted(sample-successful))
    marks = {}
    for label,group in groups.items():
        counts = {code:sum(values[p] for p in group) for code,values in table.items()}
        marks[label] = dict(n=len(group),counts=counts)
    possible = {}
    for code in table:
        if code.startswith("pick"):
            continue
        advantage = {p:table["pick"+code][p]-table[code][p] for p in sample}
        ways = Counter(sum(advantage[p] for p in subset)
                       for subset in combinations(sorted(sample),len(successful)))
        check(sum(ways.values()) == comb(len(sample),len(successful)), "subsets")
        possible[code] = dict(advantage=advantage, counts={str(k):v for k,v in ways.items()})
    return dict(marks=marks,subsets=possible,missing=groups["excluded"])


def comparison(data):
    scores = defaultdict(dict)
    reference = {}
    for code in COMPLETE:
        for r in data[code]["rows"]:
            if r["status"] not in callers.RETURNING:
                continue
            item = r["project"],r["probe"]
            label = r["release_test"]
            check(item not in scores[code] and reference.setdefault(item,label)==label, "caller match")
            scores[code][item] = r["both_match"],r["intended_match"]
    check(all(records.keys()==reference.keys() for records in scores.values()), "coverage changed")
    for item,label in reference.items():
        scores["keep"][item] = (label in ("keep_only","both"),False)
        transfer = label in ("switch_only","both")
        scores["switch"][item] = transfer,transfer
    names = sorted({p for p,i in reference})
    def panel(drop=None):
        selected = sorted(p for p in names if p!=drop)
        result = {}
        for policy,items in scores.items():
            stats = {}
            for column,key in enumerate(("matched","intended")):
                passes = Counter(p for (p,i),pair in items.items() if p!=drop and pair[column])
                sizes = Counter(p for p,i in items if p!=drop)
                complete = sum(passes[p]==sizes[p] for p in selected)
                stats[key] = dict(inputs=sum(passes.values()),suites=complete)
            result[policy] = stats
        return dict(inputs=sum(p!=drop for p,i in reference),suites=len(selected),results=result)
    return dict(full=panel(),delete={p:panel(p) for p in names})


def compute(frame,waves):
    rows,summary,record = [],{},{}
    for code in COMPLETE:
        items = [entry(b,frame) for cid,b in sorted(waves[code].items())]
        rows.extend(items)
        summary[code] = weights(items)
        record[code] = {r["project"]:r["direct"] for r in items}
    source = callers.analyze(waves)["selected"]
    proxy = comparison(source)
    active = set(proxy["delete"])
    accuracy = attempted(record,set(callers.PANEL),active)
    check(len(active)==7 and len(rows)==240, "selection coverage")
    return dict(deck=summary,control=accuracy,proxy=proxy),rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    frame,_,waves = load()
    summary,rows = compute(frame,waves)
    for file,data in (("selection.csv",csv_bytes(rows)),("selection.json",json_bytes(summary))):
        path = OUT/file
        if args.write:
            path.write_bytes(data)
        check(path.read_bytes()==data,file)
    print("Checked",len(rows),"site deletions, deck weights, caller coverage and six policies.")


if __name__=="__main__":
    main()
