"""How dependent is the false-pass observation on the particular check?

This descriptive calculation uses only the previously verified choice and test
tables. No held-out result changes a choice. Run after recount and factorial.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import PROFILES, ARMS
from estimands import mean, percent, ratio
from records import HERE, PIDS, require, render, tabulate


@lru_cache(maxsize=400)
def rates(mask, k):
    """Enumerate exactly, including suites which exhaust the revealing calls."""
    n, m = len(mask), sum(mask)
    require(0 < k < n and set(mask) <= {1, 0}, "test allocation")
    missed = passed = 0
    for idx in combinations(range(n), k):
        if any(mask[i] for i in idx):
            continue
        passed += 1
        missed += any(mask[i] for i in range(n) if i not in idx)
    total = comb(n, k)
    require(passed == comb(n-m, k) and missed == passed*int(m > 0), "finite pool identity")
    return F(passed, total), F(missed, total), int(missed == total), int(bool(missed))


def allocate(mask, k, q):
    require(0 <= q <= 1, "request mismatch")
    passed, missed, lower, upper = rates(mask, k)
    return dict(passed=1-q+q*passed, joint=q*missed, min_joint=q*lower, max_joint=q*upper)


def summarize(rows):
    a = {k: mean(r[k] for r in rows) for k in ("passed", "joint", "min_joint", "max_joint")}
    require(0 <= a["min_joint"] <= a["joint"] <= a["max_joint"] <= 1
            and a["joint"] <= a["passed"] <= 1, "suite mass")
    return dict(pass_pct=percent(a["passed"]), joint_pct=percent(a["joint"]),
                conditional_pct=percent(ratio(a["joint"], a["passed"])),
                min_joint_pct=percent(a["min_joint"]), max_joint_pct=percent(a["max_joint"]),
                exact_joint=str(a["joint"]), exact_pass=str(a["passed"]))


def load(directory, name):
    with (directory/(name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def compute(directory):
    masks = {}
    for r in load(directory, "roster"):
        m = (1-int(r["check_both"]), *map(int, r["mask"]))
        require(len(m) == 9 and sum(m[1:]) == int(r["different"]), "program mask")
        masks[r["project"]] = m
    q = defaultdict(dict)
    for r in load(directory, "factorial_cells"):
        if r["mode"] != "main":
            continue
        a, p, model = r["arm"], r["project"], r["profile"]
        risk_weight = F(1, 2) - F(2, 5)*F(r["match_signed"])
        require(F(r["loss"]) == risk_weight*sum(masks[p][1:])/8, "loss identity")
        require(model not in q[a, p], "duplicate block")
        q[a, p][model] = risk_weight
    require(set(q) == set(product(ARMS, PIDS)) and all(set(v) == set(PROFILES) for v in q.values()),
            "arm and project balance")
    summaries, cells = [], []
    for arm in ARMS:
        actual = []
        for p in PIDS:
            w = mean(q[arm, p].values())
            m = masks[p]
            actual.append(dict(passed=1-m[0]*w, joint=w*int(not m[0] and any(m[1:]))))
        fixed, = (r for r in load(directory, "risks") if r["profile"] == "panel" and r["arm"] == arm)
        for measure, key in (("passed","check_pass_pct"), ("joint","false_pass_pct")):
            require(percent(mean(x[measure] for x in actual)) == float(fixed[key]), "fixed allocation")
        for k in range(1, 9):
            rows = []
            for p in PIDS:
                w = mean(q[arm, p].values())
                row = allocate(masks[p], k, w)
                rows.append(row)
                cells.append(dict(arm=arm, project=p, k=k, different=sum(masks[p]),
                                  originally_both=1-masks[p][0], wrong=str(w), **summarize([row])))
            summaries.append(dict(arm=arm, k=k, suites=comb(9,k), projects=len(rows), **summarize(rows)))
    return cells, summaries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    directory = HERE/"results"
    cells, summary = compute(directory)
    render(directory/"suite_cells.csv", tabulate(cells), args.write)
    render(directory/"suites.csv", tabulate(summary), args.write)
    print("OK: fixed checks reproduced and 510 alternative nonempty proper allocations per project")


if __name__ == "__main__":
    main()
