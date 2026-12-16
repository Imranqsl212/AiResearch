"""Examine all menu type pairs, target label changes and the two levels of aggregation."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from itertools import product

from .archive import COMPLETE, EDITION, SIDS, INVALID, check, load, plan
from .pairs import ARMS, value
from .produce import csv_bytes, json_bytes

OUT = EDITION / "results"
READINGS = (*COMPLETE, "release_t_read", "release_m_read")


def classify(case):
    scalars = [plan.scalar(case[k]["default"]) for k in SIDS]
    check(all(scalars) and scalars[0] != scalars[1], "menu")
    kinds = ["None" if s[1] is None else s[0] for s in scalars]
    group = "with_none" if "None" in kinds else "without_none"
    return group, "+".join(sorted(kinds))


def row(case, block, task, series):
    """For each physical target, consider its presentation as A and as B, in that order."""
    group, pair = classify(case)
    cells = {}
    for flip, arm in product((0, 1), ARMS[task]):
        expected = block.target(arm)
        displayed_as = "AB"[expected ^ flip]
        answer = value(block.answers[flip, arm], series.endswith("_read"))
        key = SIDS[expected]+"_"+displayed_as
        check(key not in cells, "duplicate physical target and label")
        cells[key] = "H" if answer == expected else "X" if answer == INVALID else "W"
    counts = Counter(cells.values())
    check(len(cells) == 4, "target order")
    return dict(series=series, case=case["id"], task=task, group=group, types=pair,
                **dict(sorted(cells.items())), hits=counts["H"], out=counts["X"],
                wrong=counts["W"], passed=int(counts["H"] == 4))


def targets(selected, frame):
    out = {}
    for label in ("null","partner"):
        sequences = Counter()
        for r in selected:
            case = frame[r["case"]]
            side, = [s for s in SIDS if (plan.scalar(case[s]["default"])[1] is None) == (label=="null")]
            sequences[r[side+"_A"]+r[side+"_B"]] += 1
        a = Counter()
        b = Counter()
        for key, amount in sequences.items():
            a[key[0]] += amount
            b[key[1]] += amount
        out[label] = dict(histogram=dict(sequences), correct_A=a["H"], correct_B=b["H"],
                          correct=a["H"]+b["H"], wrong=a["W"]+b["W"], out=a["X"]+b["X"])
    return out


def summaries(index, ids, frame, groups=False):
    table = {"sites":len(ids)}
    for task in ARMS:
        series = {}
        for code in READINGS:
            selected = [index[code, task, uid] for uid in ids]
            c = Counter()
            for r in selected:
                c.update({k:r[k] for k in ("hits","out","wrong","passed")})
            check(c["hits"]+c["out"]+c["wrong"] == 4*len(ids), "menu summary")
            by_error = Counter(4-r["hits"] for r in selected)
            details = dict(c, errors_per_site=[by_error[j] for j in range(5)])
            if groups:
                details["targets"] = targets(selected, frame)
            series[code] = details
        table[task] = series
    return table


def intersection(index, frame, ids, task, left, right):
    wins = Counter()
    differences = {}
    names = {(1,1):"both", (1,0):"letters", (0,1):"literals", (0,0):"neither"}
    for uid in ids:
        a,b = [index[x,task,uid] for x in (left,right)]
        wins[names[a["passed"],b["passed"]]] += 1
        differences[uid] = (a["passed"]-b["passed"], a["hits"]-b["hits"])
    scores = {k:wins[k] for k in names.values()}
    owners = {frame[uid]["owner"] for uid in ids}
    check(len(owners) >= 2, "namespace deletion")
    scores["namespaces"] = len(owners)
    for slot, (name, factor) in enumerate((("site",1), ("decision",4))):
        drop = []
        for owner in sorted(owners):
            items = [v[slot] for uid,v in differences.items() if frame[uid]["owner"] != owner]
            drop.append(Fraction(sum(items), factor*len(items)))
        gap = Fraction(sum(v[slot] for v in differences.values()), factor*len(ids))
        scores[name] = dict(gap=str(gap), deletion=[str(min(drop)), str(max(drop))])
    return scores


def crossing(a, b):
    """Unique interior zero of w*a+(1-w)*b, if it exists."""
    a, b = Fraction(a), Fraction(b)
    if a*b >= 0:
        return None
    return str(b/(b-a))


def compute(frame, waves):
    rows = [row(frame[uid], waves[code.removesuffix("_read")][uid], task, code)
            for code, task, uid in product(READINGS, ARMS, sorted(frame))]
    index = {(r["series"], r["task"], r["case"]):r for r in rows}
    check(len(index) == len(rows) == 720, "menu coverage")
    labels = {uid:classify(site) for uid,site in frame.items()}
    def split(n, label):
        return sorted(uid for uid, key in labels.items() if key[n] == label)
    levels = ("with_none","without_none")
    subsets = {k:split(0,k) for k in levels}
    types = {k:summaries(index,split(1,k),frame) for k in sorted({v[1] for v in labels.values()})}
    strata = {k:summaries(index,ids,frame,k == "with_none") for k,ids in subsets.items()}
    check(sum(d["sites"] for d in strata.values()) == sum(d["sites"] for d in types.values())
          == len(frame), "partition")
    contrasts = {}
    for literal, task in product(("release_t","release_t_read","release_m","release_m_read"), ARMS):
        left = "pick"+literal.removesuffix("_read")
        record = {k:intersection(index,frame,ids,task,left,literal) for k,ids in subsets.items()}
        record["crossing"] = {field:crossing(*(record[k][field]["gap"] for k in levels))
                              for field in ("site","decision")}
        contrasts.setdefault(literal,{})[task] = record
    return dict(strata=strata, types=types, contrasts=contrasts), rows


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    frame, _, waves = load()
    totals, rows = compute(frame,waves)
    for name, data in (("menus.csv",csv_bytes(rows)),("menus.json",json_bytes(totals))):
        path = OUT/name
        if args.write:
            path.write_bytes(data)
        check(path.read_bytes() == data, name)
    print("Checked", len(rows), "rows and", len(totals["types"]), "distinct pairs of literal types.")


if __name__ == "__main__":
    main()
