"""Independent audit of all resampled intervals, cluster deletions and point estimates.

Start with prompt-derived grades and the order of receipt. Reconstruct the
uniform draw indices by rejection sampling. Work in integer units and find
the empirical quantiles by accumulating a histogram of rational percentages.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
import json
from math import lcm
from operator import itemgetter
from random import Random

from . import units
from .recount import BASE
from .crosstab import HERE, RESULTS, must

SEED = 20261215
DRAWS = 10_000
REPORT = HERE/"review"/"resampling.json"


def select(count, generator):
    """The two group counts use six-bit rejection sampling."""
    if count not in (54, 60):
        raise ValueError("unexpected number of groups")
    while True:
        value = generator.getrandbits(6)
        if value < count:
            return value


def band(totals, denominators):
    recorded = Counter(zip(totals, denominators, strict=True))
    sums = Counter()
    for (t, d), count in recorded.items():
        sums[Fraction(5*t, 2*d)] += count
    n = sum(recorded.values())
    lower = upper = None
    cumulative = 0
    for value in sorted(sums):
        cumulative += sums[value]
        if lower is None and 40*cumulative >= n:
            lower = value
        if 40*cumulative >= 39*n:
            upper = value
            break
    must(n > 0 and lower <= upper, "quantile order")
    return [float(round(x, 4)) for x in (lower, upper)]


def estimate(groups, info):
    n = len(groups)
    random = Random(SEED)
    sample = [tuple(select(n, random) for _ in groups) for _ in range(DRAWS)]
    draws = [itemgetter(*idx) for idx in sample]
    sizes = tuple(len(group) for group in groups)
    common = lcm(*sizes)
    weights = tuple(sum(choose(sizes)) for choose in draws)
    digest = sha256(b"".join(bytes(idx) for idx in sample)).hexdigest()
    info[str(n)] = dict(uniform_integers=n*DRAWS, index_sha256=digest,
                        resample_size=[min(weights), max(weights)], groups_by_size=dict(Counter(sizes)))

    @lru_cache(None)
    def compute(totals, equal):
        bases = sizes if not equal else (common,)*n
        values = totals if not equal else tuple(t*common//d for t, d in zip(totals, sizes))
        num, den = sum(values), sum(bases)
        point = Fraction(5*num, 2*den)
        deletions = [Fraction(5*(num-x), 2*(den-y)) for x, y in zip(values, bases)]
        endpoints = [min(deletions), max(deletions)]
        if endpoints[0] == endpoints[1]:
            percentiles = [float(round(point, 4))]*2
        else:
            boot = (sum(choose(values)) for choose in draws)
            counts = weights if not equal else (den,)*DRAWS
            percentiles = band(boot, counts)
        return dict(estimate=float(round(point, 4)),
                    leave_one_out=[float(round(v, 4)) for v in endpoints], percentiles=percentiles)

    def evaluate(scores, metric, equal):
        totals = tuple(sum(scores[cid][metric] for cid in group) for group in groups)
        return compute(totals, equal)
    return evaluate


def audit(data=None):
    scores, order, clusters = units.collect(data)
    details = {}
    package = estimate([(cid,) for cid in order], details)
    namespace = estimate(clusters, details)
    result = {}
    for series, records in scores.items():
        result[series] = {}
        for metric in records[order[0]]:
            result[series][metric] = {
                "project": package(records, metric, False),
                "namespace": namespace(records, metric, False),
                "equal_namespace": namespace(records, metric, True)}
    expected = json.loads((RESULTS/"resampling.json").read_bytes())
    must(set(result) == set(expected), "series list")
    cells = 0
    for name, series in result.items():
        must(set(series) == set(expected[name]), name)
        for key, cell in series.items():
            compare = expected[name][key]
            if cell != compare:
                raise ValueError(f"Disagreement in {name} {key}. {cell!r} vs {compare!r}")
            cells += len(cell)
    original = json.loads((BASE / "binding_sensitivity"/"results.json").read_bytes())
    must(original["seed"] == SEED and original["draws"] == DRAWS, "seed and size")
    return dict(seed=SEED, resamples=DRAWS, draws=details, estimates=cells,
                values=5*cells, disagreements=0, intervals_sha256=sha256(
                    (RESULTS/"resampling.json").read_bytes()).hexdigest())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report = audit()
    data = (json.dumps(report, sort_keys=True, indent=2)+"\n").encode()
    if args.write:
        REPORT.write_bytes(data)
    must(REPORT.read_bytes() == data, "audit receipt")
    print(f"Verified {report['estimates']} estimates and {report['values']} values including both "
          "interval endpoints and both deletion extremes.")


if __name__ == "__main__":
    main()
