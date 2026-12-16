"""Integer contrasts on ticket keys. Missing replies remain unknown."""

from collections import Counter
from itertools import combinations, product

from .plans import CELLS, EDGES, PROJECTS, WAVES, check

FACTORS = ("target", "response", "parameters")
STRATA = {"ordinary": PROJECTS[3:], "recursive": PROJECTS[2:3], "versions": PROJECTS[:2]}
GROUPS = {"all": PROJECTS, **STRATA, **{u: (u,) for u in PROJECTS},
          **{f"without_{u}": tuple(v for v in PROJECTS if v != u) for u in PROJECTS}}
KINDS = ("invalid", "rejected", "prohibited_keep", "keep", "same",
         "changed_installed", "changed_other", "changed_neither")


def ticket_keys(projects, change):
    return [(u, s, 1 - s if change else s) for u in projects for s in (0, 1)]


def cells_for(rows, keys):
    counts = {}
    for cell in CELLS:
        observed = [rows[k + (cell,)] for k in keys if k + (cell,) in rows]
        missing = len(keys) - len(observed)
        kinds = Counter(r["category"] for r in observed)
        check(set(kinds) <= set(KINDS), "unknown response category")
        counts[cell] = dict(n=len(keys), observed=len(observed), missing=missing,
                            kinds={k: kinds[k] for k in KINDS},
                            limited=sum(r["finish"] == "length" for r in observed))
        for policy in ("guarded", "strict"):
            successes = sum(r[policy + "_success"] for r in observed)
            counts[cell][policy] = dict(successes=successes, bounds=[successes, successes + missing])
    return counts


def paired(rows, keys, edges, policy):
    observed = Counter()
    lower = upper = 0
    for k, (a, b) in product(keys, edges):
        x, y = (rows.get(k + (c,), {}).get(policy + "_success") for c in (a, b))
        if x is not None and y is not None:
            observed[x, y] += 1
        # Keep known halves of incomplete pairs in the sharp marginal bounds.
        lower += (0 if y is None else y) - (1 if x is None else x)
        upper += (1 if y is None else y) - (0 if x is None else x)
    n = len(keys) * len(edges)
    complete = observed.total()
    result = dict(n=n, observed=complete, missing=n - complete, gain=observed[False, True],
                  loss=observed[True, False], both=observed[True, True], neither=observed[False, False],
                  bounds=[lower, upper])
    check(lower <= upper and (complete < n or lower == upper == result["gain"] - result["loss"]),
          "paired identity")
    return result


def interaction(cells, policy, dimensions, fixed, complete):
    """Signed sum of success counts, with the all-high corner positive."""
    lo = hi = 0
    for cell, counts in cells.items():
        if any(int(cell[i]) != value for i, value in fixed.items()):
            continue
        a, b = counts[policy]["bounds"]
        if sum(cell[i] == "0" for i in dimensions) % 2:
            a, b = -b, -a
        lo += a
        hi += b
    if complete:
        check(lo == hi, "missing complete interaction")
    return dict(n=cells["000"]["n"], bounds=[lo, hi], difference=lo if complete else None)


def comparisons(rows, keys, cells, policy, complete):
    edges = {a + "-" + b: paired(rows, keys, [(a, b)], policy)
             for a, b in sorted(EDGES | {("000", "111")})}
    main = {}
    interactions = {}
    for i, label in enumerate(FACTORS):
        pairs = sorted((a, b) for a, b in EDGES if a[i] != b[i])
        main[label] = paired(rows, keys, pairs, policy)
        check(len(pairs) == 4, "main effect settings")
        for name in ("gain", "loss", "both", "neither", "missing"):
            check(main[label][name] == sum(edges[a + "-" + b][name] for a, b in pairs),
                  f"{label} paired total")
    for i, j in combinations(range(3), 2):
        k = 3 - i - j
        for bit in (0, 1):
            key = f"{FACTORS[i]}*{FACTORS[j]}|{FACTORS[k]}={bit}"
            interactions[key] = interaction(cells, policy, (i, j), {k: bit}, complete)
    third = interaction(cells, policy, (0, 1, 2), {}, complete)
    if complete:
        for k in range(3):
            values = [r["difference"] for key, r in interactions.items() if f"|{FACTORS[k]}=" in key]
            check(values[1] - values[0] == third["difference"], "third difference")
    interactions["*".join(FACTORS)] = third
    return dict(pairs=edges, factors=main, interactions=interactions)


def summarize(profiles):
    check(profiles.keys() == WAVES.keys(), "profile roster")
    intended = set(product(PROJECTS, (0, 1), (0, 1), CELLS))
    check(all(set(rows) <= intended for rows in profiles.values()), "unplanned outcome")
    complete = all(set(rows) == intended for rows in profiles.values())
    groups = {}
    for wave, rows in profiles.items():
        tables = {}
        for group, projects in GROUPS.items():
            tables[group] = {}
            for start, change in (("change", True), ("working", False)):
                keys = ticket_keys(projects, change)
                cells = cells_for(rows, keys)
                tables[group][start] = {"cells": cells, **{
                    policy: comparisons(rows, keys, cells, policy, complete)
                    for policy in ("guarded", "strict")}}
        groups[wave] = tables
    primary = {}
    for wave, tables in groups.items():
        primary[wave] = {}
        for start in ("change", "working"):
            data = tables["all"][start]
            primary[wave][start] = {}
            for policy in ("guarded", "strict"):
                focus = {"paired": data[policy]["pairs"]["000-111"]}
                for cell in ("000", "111"):
                    counts = data["cells"][cell]
                    focus[cell] = dict(counts[policy], n=counts["n"], observed=counts["observed"],
                                       missing=counts["missing"])
                primary[wave][start][policy] = focus
    return dict(complete=complete, absent=not any(profiles.values()), primary=primary, groups=groups)
