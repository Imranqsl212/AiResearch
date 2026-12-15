"""Post hoc sensitivity to the relative weight of damage and missed changes."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path

from ..record import RUNS, check, dump, finished, create
from .study import PROJECTS, menu, available

HERE = Path(__file__).resolve().parent
OUT = HERE/"prices.json"


def better(n, collisions, broken, missed):
    """Open interval of constant damage / miss weights where the tool beats a text decoder."""
    a, b, c = map(F, (broken, missed, collisions))
    check(all(0 <= m <= n for m in (a, b, c)) and n > 0, "range")
    if c <= a+b:
        return None
    return [str(b/(c-a)), str((c-b)/a) if a else "infinity"]


def margin(x, damage, miss):
    """Oracle text-decoding loss minus actual One + tool loss on one context."""
    same, broken, missed = x
    return same*min(damage, miss)-broken*damage-missed*miss


def heterogeneity(data):
    """Optimize every combination of context-specific action losses on [1,k]^2."""
    def worst(x, k):
        return min(margin(x, a, b) for a, b in product((1,k), repeat=2))
    # The loss difference is concave and each of the four corners is affine in k.
    # For each item the four lines meet at k = 1, so the lowest slope is fixed for all k >= 1.
    intercept = sum(worst(x, 1) for x in data)
    slope = sum(worst(x, 2) for x in data)-intercept
    threshold = (F(1)-F(intercept, slope)) if slope < 0 else None
    if threshold is not None and threshold > 1:
        check(not sum(worst(x, threshold) for x in data), "box boundary")
    return dict(gap_at_one=intercept, slope=slope,
                tie_at=str(threshold) if threshold is not None and threshold > 1 else None)


def records(k, controls):
    """Rebuild receipt pairs without importing any transfer grade or analytical summary."""
    data = {}
    for r, e in finished(RUNS/("transfer_"+k))[1]:
        m = r["meta"]
        if m["view"] != "confirmed":
            continue
        key = m["uid"], m["start"], m["producer"]
        a = data.setdefault(key, {})
        item = (int(m["start"]!=m["confirmation"]), m["mode"])
        check(item not in a and e["finish"] == "stop", "duplicated or incomplete order")
        a[item] = (e["response"], m["labels"])
    check(set(data) == set(product(PROJECTS, (0,1), (0,1))), "contexts")
    rows = []
    for context, cells in sorted(data.items()):
        u, s, _ = context
        check(len(cells)==6, "missing pair")
        contrast = {mode: cells[0,mode][0] != cells[1,mode][0] for mode in ("edit","one","pair")}
        for mode in ("one", "pair"):
            check(cells[0,mode][1] == cells[1,mode][1], "order-dependent menu")
            contrast[mode+"_action"] = menu(*cells[0,mode]) != menu(*cells[1,mode])
            check(not contrast[mode+"_action"] or contrast[mode], "changed label with fixed text")
        offered = available(controls, context, "unique")
        change = [offered and menu(*cells[i,"one"]) != s for i in (0,1)]
        rows.append(dict(context=list(context), distinct=contrast, offered=offered,
                         outcomes=[int(not contrast["edit"]), int(change[0]), int(not change[1])]))
    return rows


def group(rows, weights):
    n = sum(weights[r["context"][0]] for r in rows)
    a = [sum(weights[r["context"][0]]*r["outcomes"][i] for r in rows) for i in range(3)]
    return dict(total=str(n), collisions=str(a[0]), damage=str(a[1]), missed=str(a[2]),
                wins=better(n,*a))


def deletions(rows, owners):
    """All nonempty subsets of the nine owners at unit cost."""
    contributions = Counter()
    for row in rows:
        c,a,b = row["outcomes"]
        contributions[owners[row["context"][0]]] += c-a-b
    totals = []
    for j in range(len(contributions)):
        margins = Counter(sum(contributions[o] for o in kept)
                          for kept in combinations(sorted(contributions),len(contributions)-j))
        totals.append(dict(removed=j, subsets=sum(margins.values()),
                           behind=sum(v for k,v in margins.items() if k<0),
                           tie=margins[0], worst=min(margins), best=max(margins)))
    return dict(contributions=dict(contributions), by_size=totals)


def summarize(rows, owners):
    groups = Counter(owners.values())
    check(len(groups) == 9 and len(rows) == 40, "design")
    unit = {u:1 for u in PROJECTS}
    owner = {u:F(1,groups[owners[u]]) for u in PROJECTS}
    partitions = {"all": unit, "equal_owner": owner}
    for omit in groups:
        partitions["omit_"+omit] = {u: int(owners[u] != omit) for u in PROJECTS}
    cells = {label:group(rows,w) for label,w in partitions.items()}
    intervals = [x["wins"] for x in cells.values()]
    robust = None
    if all(intervals):
        upper = [F(v[1]) for v in intervals if v[1] != "infinity"]
        robust = [str(max(F(v[0]) for v in intervals)), str(min(upper)) if upper else "infinity"]
    detail = {}
    for a,b in product(("edit","one","pair","one_action","pair_action"), repeat=2):
        if a == b:
            continue
        # Two inputs per context. Mapping observed replies of a to those of b
        # is possible exactly unless a is constant where b varies.
        misses = [r["context"] for r in rows if not r["distinct"][a] and r["distinct"][b]]
        detail[a+"_cannot_reproduce_"+b] = misses
    box = heterogeneity([r["outcomes"] for r in rows])
    return dict(costs=cells, common_interval=robust, heterogeneity=box, exceptions=detail,
                deletions=deletions(rows,owners), rows=rows)


def compute():
    controls = json.loads((HERE.parent/"mechanical/controls.json").read_bytes())
    available_rows = {(a["uid"],a["start"]):a for a in controls["rows"]}
    ref = json.loads((HERE/"results.json").read_bytes())
    out = {}
    for k in "tg":
        src = ref[k]["confirmed"]
        owners = {k:r["owner"] for k,r in src["projects"].items()}
        rows = records(k,available_rows)
        out[k] = summarize(rows, owners)
        for group_id,a in src["sensitivity"].items():
            z = out[k]["costs"][group_id]
            n = a["pairs"]
            t = a["one"]["unique"]
            check([int(z[x]) for x in ("total","collisions","damage","missed")] ==
                  [n,2*n-a["successes_at_most"],n-t["preserve"],n-t["repair"]], "price inputs")
        check(out[k]["heterogeneity"]["gap_at_one"] == src["sensitivity"]["all"]["one"]["unique"]["success_gap"],
              "balanced cost gap")
    return out


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    result = compute()
    text = dump(result)+"\n"
    if parser.parse_args().write:
        create(OUT,text)
    check(OUT.read_text()==text, "changed price analysis")
    for name,z in result.items():
        print(name,z["costs"]["all"],z["costs"]["equal_owner"],z["common_interval"],z["heterogeneity"])
        print({q:len(v) for q,v in z["exceptions"].items()})
