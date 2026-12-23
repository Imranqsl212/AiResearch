"""Post-measurement decomposition of how much mismatch a file choice can remove.

For each input separately, an imaginary selector knows the entire output table.
It is allowed to optimize on this test input, so its minimum is a lower bound on
error, never a valid out-of-sample score. Read the recorded calls directly and
recheck all three actual policies by aggregating requests by displayed outcome.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from statistics import mean

from .audit.check import plan
from .design import cases
from .guard import check


POLICIES = ("fixed", "informed", "reversed")
BOUNDS = ("blind_min", "signal_min", "request_min")


def minima(reference, files, display):
    """Return 40-world loss counts for three information sets, with exact ties."""
    blind = [0, 0]
    after = defaultdict(lambda: [0, 0])
    request = [[0, 0], [0, 0]]
    for rate, z, card in product((1, 9), (0, 1), range(10)):
        visible = display[z if card < rate else 1-z]
        for action, output in enumerate(files):
            wrong = int(output != reference[z])
            blind[action] += wrong
            after[rate, visible][action] += wrong
            request[z][action] += wrong
    costs = min(blind), sum(map(min, after.values())), sum(map(min, request))
    check(40 >= costs[0] >= costs[1] >= costs[2] >= 0, "inconsistent information bounds")
    return dict(zip(BOUNDS, costs, strict=True))


def group(reference, files):
    r, d = reference[0] != reference[1], files[0] != files[1]
    if reference == files:
        return "aligned" if r else "same"
    if not d and r and files[0] in reference:
        return "reference_only"
    if not r and d and reference[0] in files:
        return "destination_only"
    # Other configurations can occur in general. Do not silently count these as aligned.
    return "other"


def recount(panel, calls, units):
    source = {}
    for row in calls:
        address = row["project"], int(row["probe"]), row["variant"], row["setting"]
        check(address not in source and int(row["entries"]) > 0, "non-unique or unreached call")
        source[address] = row["result"]
    frame = list(cases().values())
    worlds = plan(frame)
    first = {(r["package"], r["key"].split("-")[-1]):
             next((pair for pair in r["results"] if pair[0] != pair[1]), r["results"][0])
             for r in frame}
    rows, seen = [], set()
    for unit in units:
        p, i, d = unit["package"], unit["probe"], unit["destination"]
        check((p, i, d) not in seen, "duplicate sensitivity row")
        seen.add((p, i, d))
        ref = {"new":"old", "old":"new"}[d]
        target = tuple(source[p, i, ref, z] for z in (d, ref))
        files = tuple(source[p, i, name, "omit"] for name in (d, d+"_patch"))
        scores = {label:sum(target[z] != files[a[j]] for z, a in worlds[p, d])
                  for j, label in enumerate(POLICIES)}
        limits = minima(target, files, first[p, d])
        check(all(40*unit[k] == v for k, v in scores.items()), "policy recount")
        check(scores["fixed"] >= limits["blind_min"] and
              min(scores["informed"], scores["reversed"]) >= limits["signal_min"],
              "lower bound exceeded")
        rows.append(dict(panel=panel, package=p, destination=d, probe=i,
                         occurrences=unit.get("occurrences", 1), pattern=group(target, files),
                         **limits, **scores))
    check(len(rows)*6 == len(source), "unmatched calls")
    return rows


def summarize(rows):
    """Weights are equal per package, then equal per input-direction within package."""
    by_package = defaultdict(list)
    for r in rows:
        by_package[r["package"]].append(r)
    def weighted(label, occurrences):
        def weight(r):
            return r["occurrences"] if occurrences else 1
        return mean(F(sum(r[label]*weight(r) for r in group), 40*sum(map(weight, group)))
                    for group in by_package.values())
    return dict(units=len(rows), packages=sorted(by_package),
                patterns=dict(Counter(r["pattern"] for r in rows)),
                counts={k:sum(r[k] for r in rows) for k in (*BOUNDS, *POLICIES)},
                **{name:{k:weighted(k, use_weights) for k in (*BOUNDS, *POLICIES)}
                   for name, use_weights in (("distinct", False), ("frequency", True))})


def decomposition(panels, tables, sensitivity=None):
    rows = []
    output = {}
    for label, calls in panels.items():
        units = [r for r in tables["caller_individual"] if r["panel"] == label]
        part = recount(label, calls, units)
        output[label] = summarize(part)
        rows.extend(part)
    if sensitivity is not None:
        part = recount("source", tables["source_calls"], tables["source_values"])
        output["source"] = summarize(part)
        packages = output["source"]["packages"]
        restricted = [r for r in rows if r["panel"] == "fresh" and r["package"] in packages]
        output["fresh_same_packages"] = summarize(restricted)
        for a, b in (("unique", "distinct"), ("frequency", "frequency")):
            check(all(sensitivity["equal_packages"][a][k] == output["source"][b][k]
                      for k in POLICIES), "source argument weighting")
        rows.extend(part)
    tables["attainable"] = rows
    return output
