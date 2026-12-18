"""Paired sensitivity to project weights. Each metric is in fortieths per project."""
from collections import defaultdict
from math import lcm
from random import Random

from .archive import COMPLETE, check, read
from .diagnostics import NAMES, weighted

SEED = 20261215
DRAWS = 10000
BASE = ("all_four", "reversal", "gain")
FIRST = {"accuracy_gain": "gain", "p_gain": "preserve_change", "r_gain": "switch_change",
         "both": "direct_pairs", "collision": "direct_equal", "both_labels": "all_four",
         "keep": "keep", "change": "switch", "reversal": "reversal"}


def endpoints(rows, block, secondary=False):
    d, e = rows["direct"], rows["evidence"]
    v = weighted(block, secondary)
    preserve = 2*(v["raw_preserve"] - v["masked_preserve"])
    modify = 2*(v["raw_repair"] - v["masked_repair"])
    delta = (preserve + modify)//2
    check(delta == e["valid"] + 8*e["hits"] - 10*e["mask_valid"], "mass total")
    return dict(all_four=40*d["passed"], reversal=40*e["passed"], gain=delta,
                preserve_change=preserve, switch_change=modify,
                keep=20*d["first"], switch=20*d["second"],
                direct_pairs=20*d["both"], evidence_pairs=20*e["both"],
                direct_equal=20*d["exact"], evidence_equal=20*e["exact"],
                direct_hits=10*d["hits"], evidence_hits=10*e["hits"],
                direct_max=40*d["no_collision"], evidence_max=40*e["no_collision"],
                accuracy=e["valid"]+8*e["hits"], best=36-8*e["exact"])


class Resampling:
    """Reproduce the actual index law. Use one set of draws for all paired rows."""

    def __init__(self, groups, draws=DRAWS, seed=SEED):
        check(draws > 0 and 1 < len(groups) <= 256 and all(groups), "resampling frame")
        check(len({uid for g in groups for uid in g}) == sum(map(len, groups)), "overlap")
        self.groups = groups
        self.sizes = list(map(len, groups))
        self.count = len(groups)
        rand = Random(seed)
        self.indices = [bytes(rand.randrange(self.count) for _ in groups) for _ in range(draws)]
        self.n = self.resample_sum(self.sizes)
        self.cache = {}

    def resample_sum(self, values):
        lookup = values.__getitem__
        return [sum(map(lookup, idx)) for idx in self.indices]

    def limits(self, scores, equal=False):
        """Exact integer numerator and denominator until taking each percentage."""
        sums = [sum(scores[uid] for uid in g) for g in self.groups]
        if equal:
            scale = lcm(*self.sizes)
            sums = [value*(scale//size) for value, size in zip(sums, self.sizes)]
            denominators = [self.count*scale]*len(self.indices)
            sizes = [scale]*self.count
        else:
            denominators = self.n
            sizes = self.sizes
        key = (equal, tuple(sums))
        if key in self.cache:
            return self.cache[key]
        total, n = sum(sums), sum(sizes)
        center = round(2.5*total/n, 4)
        if all(z*n == total*k for z, k in zip(sums, sizes)):
            percentiles = deleted = [center, center]
        else:
            mass = self.resample_sum(sums)
            values = sorted(2.5*z/k for z, k in zip(mass, denominators))
            # Inverse empirical CDF at .025 and .975. No interpolation.
            percentiles = [round(values[(i*len(values)-1)//40], 4) for i in (1, 39)]
            loo = [2.5*(total-z)/(n-k) for z, k in zip(sums, sizes)]
            deleted = [round(min(loo), 4), round(max(loo), 4)]
        result = dict(estimate=center, percentiles=percentiles, leave_one_out=deleted)
        self.cache[key] = result
        return result


def draws(frame, ids):
    """Clusters in first-appearance order. Preserve project order in the received plan."""
    buckets = defaultdict(list)
    for uid in ids:
        buckets[frame[uid]["owner"]].append(uid)
    check(len(ids) == 60 and len(buckets) == 54, "cluster inventory")
    project = Resampling([[uid] for uid in ids])
    namespace = Resampling(list(buckets.values()))
    def calculate(values):
        return dict(project=project.limits(values), namespace=namespace.limits(values),
                    equal_namespace=namespace.limits(values, True))
    return calculate


def estimate(frame, waves, tables):
    reference = read("binding_sensitivity/results.json")
    original = read("binding/results.json")
    check(reference["seed"] == SEED and reference["draws"] == DRAWS, "resampling settings")
    ids = list(waves["release_m"])
    check(ids == [r["case"] for r in original["release_m"]["rows"]], "resampling order")
    compute = draws(frame, ids)
    values = {}
    for key, name in NAMES.items():
        blocks = waves[key.removesuffix("_read")]
        check(list(blocks) == ids, "unpaired roster")
        values[name] = {uid: endpoints(tables[key]["rows"][uid], blocks[uid], key.endswith("_read"))
                        for uid in ids}
    comparisons = []
    for model in ("m", "t"):
        a, b, c = [label + "_" + model for label in ("structured", "strict", "recovered")]
        comparisons.extend([(a, b), (a, c), (c, b)])
    for a, b in comparisons:
        paired = a + "-minus-" + b
        values[paired] = {i: {k: values[a][i][k] - values[b][i][k] for k in BASE} for i in ids}
    result = {}
    for k, score in values.items():
        cells = {key: compute({uid: score[uid][key] for uid in ids}) for key in score[ids[0]]}
        check({m: cells[m] for m in BASE} == reference["uncertainty"][k], "paired sensitivity " + k)
        result[k] = cells
    for key in COMPLETE:
        view = {m: result[NAMES[key]][metric]["project"] for m, metric in FIRST.items()}
        check(view == original[key]["uncertainty"], "original uncertainty " + key)
    return result
