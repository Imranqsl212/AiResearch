"""Check exact order statistics by conditioning on the three repeated namespaces.

This verifier works from the independent per-prompt reader. In place of tracking
a bivariate distribution, condition on how many times the group of five and
each group of two appeared. The remaining draws are independent choices from
the 51 singletons. Package-only resampling uses 60 singletons without conditioning.
"""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import accumulate
import json
from math import comb, gcd

from . import units
from .crosstab import RESULTS, must


def make_vectors(complete, ids):
    vectors = {}
    contrasts = {"prompt": ("direct_hits", "evidence_hits"),
                 "pair": ("direct_pairs", "evidence_pairs"),
                 "installation": ("all_four", "reversal")}
    for model in ("t", "m"):
        for method, label in (("structured", "pickrelease_"), ("strict", "release_"),
                              ("recovered", "release_")):
            family = complete[method+"_"+model]
            wave = label+model+("_read" if method == "recovered" else "")
            for stat, (first, last) in contrasts.items():
                vectors[wave+"_"+stat] = {cid: family[cid][first]-family[cid][last] for cid in ids}
    main = complete["structured_t"]
    for name, signature in (("identical", "evidence_equal"), ("gain", "gain")):
        vectors["pickrelease_t_"+name] = {cid: main[cid][signature] for cid in ids}
    for second in ("strict", "recovered"):
        alt = complete[second+"_t"]
        vectors["letter_vs_"+second] = {cid: main[cid]["all_four"]-alt[cid]["all_four"] for cid in ids}
    return vectors


@lru_cache(None)
def singleton_counts(values, steps):
    """Cumulative histograms by number of singleton draws, for threshold queries."""
    points = Counter(values)
    coefficients = Counter({0: 1})
    result = []
    for k in range(steps+1):
        ordered = sorted(coefficients)
        result.append((ordered, list(accumulate(coefficients[t] for t in ordered))))
        if k < steps:
            upcoming = Counter()
            for score, count in points.items():
                for value, multiplicity in coefficients.items():
                    upcoming[value+score] += count*multiplicity
            coefficients = upcoming
    return result


def conditions(n, special):
    if not special:
        yield n, 0, 0, 1
        return
    # Each occurrence in a sequence specifies the identity of a non-singleton.
    # The binomial coefficients choose its positions, leaving other draws free.
    (a, x), (b, y), (c, z) = special
    for i in range(n+1):
        ways = comb(n, i)
        for j in range(n-i+1):
            left = n-i-j
            partial = ways * comb(n-i, j)
            for k in range(left+1):
                yield left-k, i*a+j*b+k*c, i*x+j*y+k*z, partial*comb(left, k)


@lru_cache(None)
def reachable(standalone, single_den, special):
    """Count distinct ratios independently by shifts and unions of possible scores."""
    unique = set((weight, single_den) for weight in standalone)
    unique.update(special)
    floor = min(k for k, _ in unique)
    step = gcd(*(v-floor for v, _ in unique)) or 1
    shifts = [((v-floor)//step, d) for v, d in unique]
    n = len(standalone)+len(special)
    possibilities = {0: 1}
    for _ in range(n):
        numerators = {}
        for den, mask in possibilities.items():
            for increment, growth in shifts:
                total = den+growth
                numerators[total] = numerators.get(total, 0) | mask << increment
        possibilities = numerators
    ratios = set()
    for d, mask in possibilities.items():
        while mask:
            bit = mask & -mask
            num = floor*n+(bit.bit_length()-1)*step
            common = gcd(num, d)
            ratios.add((num//common, d//common))
            mask ^= bit
    return len(ratios)


@lru_cache(None)
def ranks(standalone, single_den, special, cuts):
    n = len(standalone)+len(special)
    partial = singleton_counts(standalone, n)
    num = sum(standalone)+sum(v for v, _ in special)
    den = single_den*len(standalone)+sum(d for _, d in special)
    counts = [[0, 0] for _ in cuts]
    cardinality = 0
    for left, added_num, added_den, ways in conditions(n, special):
        coords, cumulative = partial[left]
        cardinality += ways*cumulative[-1]
        base = single_den*left + added_den
        for i, threshold in enumerate(cuts):
            cap = threshold.numerator*base - threshold.denominator*added_num
            for j in (0, 1):
                hi = (cap-1+j)//threshold.denominator
                loc = bisect_right(coords, hi)
                if loc:
                    counts[i][j] += ways*cumulative[loc-1]
    must(cardinality == n**n, "conditional count")
    return Fraction(num, den), counts


def verify(record, values, clusters, scheme):
    n = len(clusters)
    multi = sorted([g for g in clusters if len(g) > 1], key=len, reverse=True)
    singles = sorted(values[cid] for g in clusters if len(g) == 1 for cid in g)
    must((len(singles), list(map(len, multi))) in ((60, []), (51, [5, 2, 2])), "cluster shapes")
    if scheme == "equal_namespace":
        solo = tuple(10*m for m in singles)
        denominator = 400
        special = tuple((sum(values[c] for c in g)*(10//len(g)), 400) for g in multi)
    else:
        solo = tuple(singles)
        denominator = 40
        special = tuple((sum(values[c] for c in g), 40*len(g)) for g in multi)
    target, *cuts = map(Fraction, record["fractions"])
    estimate, bounds = ranks(solo, denominator, special, tuple(cuts))
    must(reachable(solo, denominator, special) == record["support"], "support size")
    must(target == estimate and round(float(estimate*100), 4) == record["estimate"], "point estimate")
    must(record["groups"] == n and int(record["ordered_draws"]) == n**n, "number of outcomes")
    must([list(map(int, row)) for row in record["bracket_counts"]] == bounds, "threshold masses")
    for i, rank in enumerate((1, 39)):
        below, through = bounds[i]
        must(40*below < rank*n**n <= 40*through, ("quantile rank", i))
        must(round(float(cuts[i]*100), 4) == record["percentiles"][i], "displayed percentile")


def run(data=None):
    complete, ids, clusters = units.collect(data)
    values = make_vectors(complete, ids)
    records = json.loads((RESULTS/"finite.json").read_bytes())
    must(set(values) == set(records), "list of contrasts")
    count = 0
    for key, items in records.items():
        must(set(items) == {"project", "namespace", "equal_namespace"}, (key, "schemes"))
        for scheme, row in items.items():
            grouping = [[uid] for uid in ids] if scheme == "project" else clusters
            verify(row, values[key], grouping, scheme)
            count += 1
    return count


if __name__ == "__main__":
    ArgumentParser(description=__doc__).parse_args()
    print("Verified exact estimates and both cumulative probability jumps for", run(), "distributions.")
