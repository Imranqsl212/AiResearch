"""Enumerate the empirical bootstrap law of paired contrasts on complete rosters.

Each group contributes a numerator and denominator. Summing these two integers
protects the pairing and lets the number of packages in a cluster resample vary.
Coefficient counts include the multiplicity of identical group contributions.
This is a retrospective sensitivity analysis of the observed panel.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from functools import lru_cache
import json
from math import lcm
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "results"
OUT = FOLDER / "finite.json"
PANELS = tuple(prefix+"release_"+model+suffix
               for model in ("t", "m") for prefix, suffix in (("pick", ""), ("", ""), ("", "_read")))
STATISTICS = {"prompt": ("hits", 4), "pair": ("both", 2), "installation": ("passed", 1)}
SCHEMES = ("project", "namespace", "equal_namespace")


def require(flag, why):
    if not flag:
        raise ValueError(f"Finite distribution failed for {why}")


def percentages(pair):
    return [float(round(y*100, 4)) for y in pair]


def coefficients(groups):
    """Histogram of ordered draws. No simulation or asymptotic approximation."""
    n = len(groups)
    require(n and all(b > 0 and abs(a) <= b for a, b in groups), "support")
    one = Counter(groups)
    steps = tuple((a, b, multiplicity) for (a, b), multiplicity in one.items())
    state = {(0, 0): 1}
    for _ in range(n):
        new = defaultdict(int)
        for (x, y), count in state.items():
            for a, b, times in steps:
                new[x+a, y+b] += times * count
        state = new
    require(sum(state.values()) == n**n, "number of draws")
    return state


@lru_cache(None)
def interval(groups):
    n = len(groups)
    total = n**n
    center = Fraction(sum(a for a, _ in groups), sum(b for _, b in groups))
    frequencies = Counter()
    for (a, b), freq in coefficients(groups).items():
        frequencies[Fraction(a, b)] += freq
    limits, bracket = [], []
    numerator = 0
    for point in sorted(frequencies):
        before = numerator
        numerator += frequencies[point]
        for rank in (1, 39):
            if before*40 < rank*total <= numerator*40:
                limits.append(point)
                bracket.append([str(before), str(numerator)])
    require(len(limits) == 2 and numerator == total, "probability coverage")
    return dict(groups=n, ordered_draws=str(total), support=len(frequencies),
                estimate=float(round(center*100, 4)), percentiles=percentages(limits),
                fractions=[str(center), *map(str, limits)], bracket_counts=bracket)


def observations():
    counts = defaultdict(dict)
    membership = {}
    with (FOLDER/"projects.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["series"] == "release_c":
                continue
            key, cid, family = row["series"], row["case"], row["task"]
            require(membership.setdefault(cid, row["namespace"]) == row["namespace"], "cluster")
            require(family not in counts[key].setdefault(cid, {}), "duplicate row")
            counts[key][cid][family] = row
    require(len(membership) == 60 and len(set(membership.values())) == 54, "frame")
    require(set(counts) == set(PANELS), "rosters")
    vectors = {}
    for key, values in counts.items():
        require(set(values) == set(membership) and all(set(cell) == {"direct", "evidence"}
                                                       for cell in values.values()), key)
        for label, (field, base) in STATISTICS.items():
            vect = {cid: int(x["direct"][field])-int(x["evidence"][field]) for cid, x in values.items()}
            vectors[key+"_"+label] = base, vect
    # Additional sensitivity checks for effects discussed in the text.
    main = counts["pickrelease_t"]
    evidence = {cid: x["evidence"] for cid, x in main.items()}
    vectors["pickrelease_t_identical"] = 2, {i: int(x["exact"]) for i, x in evidence.items()}
    vectors["pickrelease_t_gain"] = 40, {
        i: sum(int(x[f"raw_{k}"])-int(x[f"masked_{k}"]) for k in ("preserve", "repair"))
        for i, x in evidence.items()}
    for name, other in (("strict", "release_t"), ("recovered", "release_t_read")):
        vectors["letter_vs_"+name] = 1, {
            i: int(x["direct"]["passed"])-int(counts[other][i]["direct"]["passed"])
            for i, x in main.items()}
    return membership, vectors


def grouping(membership, scheme, scores, base):
    values = defaultdict(list)
    for cid, owner in membership.items():
        values[cid if scheme == "project" else owner].append(scores[cid])
    scale = lcm(*map(len, values.values()))
    combined = []
    for group in values.values():
        factor = scale//len(group) if scheme == "equal_namespace" else 1
        combined.append((sum(group)*factor, len(group)*base*factor))
    return tuple(sorted(combined))


def laws():
    members, vectors = observations()
    output = {}
    for name, (base, values) in sorted(vectors.items()):
        output[name] = {s: interval(grouping(members, s, values, base)) for s in SCHEMES}
    return output


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    result = laws()
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n").encode("utf-8")
    if opts.write:
        OUT.write_bytes(raw)
    require(OUT.read_bytes() == raw, "saved table")
    print(f"Verified {len(result)*len(SCHEMES)} exact empirical bootstrap distributions.")


if __name__ == "__main__":
    main()
