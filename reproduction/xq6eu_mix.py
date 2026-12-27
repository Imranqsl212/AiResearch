"""Retrospective reweighting of XQ6EU outcome cells. No new requests.

All four coordinates are conditional contrasts in units of 1/960, ordered
by requested file, then by runner reliability. The allocation optimizer uses
integers. Its second certificate bounds even fractional assignments.
"""
import argparse
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import sys

ARTICLE = Path(__file__).resolve().parents[1]/"paper/xq6eu_tse"
PROJECTS = tuple(f"P{i:02}" for i in range(1, 31))
PROFILES = ("olmo", "rnj", "gemma")
CELLS = tuple(product((0, 1), (1, 9)))
UNIT = 3*4*10*8  # Fixed profiles, layouts, runner tickets and withheld calls
OPTIONS = {"rate": ((0, 2), (1, 3)), "association": ((0, 3), (1, 2)),
           "free": tuple(combinations(range(4), 2))}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def conditional(pid, calls, decisions):
    """Count mismatches for each latent request and rate, using the same runner."""
    check(len(calls) == 10 and all(len(pair) == 2 for pair in calls), "bad trace")
    check(set(decisions) == set(PROFILES), "profile roster")
    answers = []
    shared = calls[0][0] == calls[0][1]
    for target, rate in CELLS:
        hidden = stated = 0
        for model, flip, menu, ticket in product(PROFILES, range(2), range(2), range(10)):
            produced = target if ticket < rate else 1-target
            obs = 2 if shared else produced
            for arm, level in (("hidden", -1), ("stated", rate)):
                key = (pid, arm, flip, menu, obs, level, -1, -1)
                check(key in decisions[model], "missing archived choice")
                file, _ = decisions[model][key]
                check(type(file) is int and file in (0, 1), "nonterminal or invalid")
                errors = sum(call[file] != call[target] for call in calls[2:])
                if arm == "hidden":
                    hidden += errors
                else:
                    stated += errors
        answers.append(hidden-stated)
    informative = 0 if shared else sum(a != b for a, b in calls[2:])
    return tuple(answers), informative


def archive():
    sys.path.insert(0, str(ARTICLE))
    try:
        from check_display import evidence
    finally:
        sys.path.pop(0)
    calls, decisions = evidence()
    main = {m: decisions["main",m] for m in PROFILES}
    check(set(calls) == set(PROJECTS), "project roster")
    rows, info = zip(*(conditional(p, calls[p], main) for p in PROJECTS), strict=True)
    return rows, F(sum(info), 8*len(PROJECTS))


def validate(rows):
    check(rows and len(rows) % 2 == 0, "need a positive even panel")
    check(all(len(row) == 4 and all(type(x) is int and abs(x) <= UNIT for x in row)
              for row in rows), "cell count or contrast outside bounds")


def high_pairs(rows, options):
    """Choose two increased cells per project, exactly n/2 uses of each cell."""
    n = len(rows)
    cap = n//2
    zeros = (0,)*4
    dp = {zeros: (0, ())}
    for count, row in enumerate(rows, 1):
        following = {}
        for (a,b), (used, (score, path)) in product(options, dp.items()):
            counts = list(used)
            counts[a] += 1
            counts[b] += 1
            if max(counts) > cap or min(counts)+n-count < cap:
                continue
            candidate = score + row[a] + row[b]
            key = tuple(counts)
            if key not in following or candidate > following[key][0]:
                following[key] = candidate, path+((a,b),)
        dp = following
    return dp[(cap,)*4][1]


def certificate(rows, case, pairs):
    """Column prices make each chosen pair locally optimal. No integrality premise."""
    validate(rows)
    n = len(rows)
    check(case in OPTIONS and len(pairs) == n and all(p in OPTIONS[case] for p in pairs),
          "invalid allocation")
    check(all(sum(k in p for p in pairs) == n//2 for k in range(4)), "unbalanced columns")
    if case == "free":
        # For a selected column i and unselected j, require
        # price[i] <= price[j] + row[i] - row[j]. Four nodes, at most 3 hops.
        prices = [0]*4
        for _ in range(3):
            for r,p in zip(rows, pairs, strict=True):
                for i,j in product(p, set(range(4))-set(p)):
                    prices[i] = min(prices[i], prices[j]+r[i]-r[j])
    else:
        left, right = OPTIONS[case]
        diffs = sorted(sum(r[k] for k in left) - sum(r[k] for k in right) for r in rows)
        prices = [0]*4
        prices[left[0]] = diffs[n//2]  # a median tie price
    total = raw = 0
    for r,p in zip(rows, pairs, strict=True):
        adjusted = [x-y for x,y in zip(r,prices,strict=True)]
        best = max(adjusted[i]+adjusted[j] for i,j in OPTIONS[case])
        check(sum(adjusted[k] for k in p) == best, "no dual certificate")
        total += best
        raw += sum(r[k] for k in p)
    check(total + n//2*sum(prices) == raw, "bound not attained")
    return tuple(prices)


@dataclass(frozen=True)
class Limit:
    center: F
    radius: F
    pairs: tuple
    prices: tuple

    def zero(self):
        if self.center == 0:
            return F()
        return abs(self.center)/self.radius if self.radius >= abs(self.center) else None

    def weights(self, e, direction=1):
        check(type(e) in (int,F) and 0 <= e <= 1 and type(direction) is int and
              direction in (-1,1), "mixing range")
        return tuple(tuple((F(1)+direction*e*(1 if k in p else -1))/4 for k in range(4))
                     for p in self.pairs)

    def zero_weights(self):
        e = self.zero()
        return None if e is None else self.weights(e, -1 if self.center > 0 else 1)


def limit(rows, case):
    validate(rows)
    check(case in OPTIONS, "unknown restriction")
    pairs = high_pairs(rows, OPTIONS[case])
    prices = certificate(rows, case, pairs)
    center = F(sum(map(sum, rows)), 4*UNIT*len(rows))
    high = F(sum(r[i]+r[j] for r,(i,j) in zip(rows,pairs,strict=True)), 2*UNIT*len(rows))
    check(high >= center, "negative radius")
    return Limit(center, high-center, pairs, prices)


def rate_mix(rows, info):
    """Mix only the fixed high/low strata. Do not predict responses to a different prompt."""
    validate(rows)
    check(type(info) is F and 0 <= info <= 1, "informative distance")
    low, high = [F(sum(r[k]+r[k+2] for r in rows), 2*UNIT*len(rows)) for k in (0,1)]
    check((low+high)/2 == F(sum(map(sum, rows)), 4*UNIT*len(rows)), "rate reconciliation")
    root = low/(low-high) if low != high else None
    slope = F(4,5)*info
    cutoff = F(1,20)/slope if slope >= F(1,10) else None
    return dict(low=low, high=high, all_zero=(low == high == 0),
                zero_at=root if root is not None and 0 <= root <= 1 else None,
                ideal_value_slope=slope, ideal_five_point_lower=cutoff)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--json", action="store_true", help="four-cell contrasts, bounds and witnesses")
    args = p.parse_args()
    rows, info = archive()
    mix = rate_mix(rows, info)
    bounds = {case: limit(rows, case) for case in OPTIONS}
    check(bounds["rate"].center == -F(3,400), "registered baseline")
    if args.json:
        report = dict(scope="post hoc fixed responses", projects=PROJECTS, cell_file_rate_tenths=CELLS,
                      units_per_loss=UNIT, conditional_contrast_counts=rows, rate_mix=mix, bounds={})
        for case,b in bounds.items():
            report["bounds"][case] = dict(center=b.center, radius=b.radius, zero=b.zero(),
                column_prices_counts=b.prices, high_pairs=b.pairs, high_weights=b.weights(1),
                zero_weights=b.zero_weights())
        print(json.dumps(report, default=str, separators=(",", ":")))
    else:
        print("Retrospective mixture of existing XQ6EU decisions. Units are loss fractions.")
        print("Common high-rate share:", *(f"{k}={val}" for k,val in mix.items()))
        for case,b in bounds.items():
            print(case, "center", b.center, "e=1 range", b.center-b.radius, b.center+b.radius,
                  "least e to zero", b.zero())


if __name__ == "__main__":
    main()
