"""Offline post hoc sensitivity of the descriptive upper endpoint to a total Rnj budget.

No model or replacement responses. Project scores in units of 1/3840. All
integer resamples use one common hypothetical response vector per scenario.
See LOADER_ENDPOINT_PLAN.md. CPython 3.11, standard library only.
"""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from io import StringIO
from itertools import combinations_with_replacement, product
import json
from math import comb, gcd
from pathlib import Path
from random import Random
import sys
from zipfile import ZipFile

PAPER = Path(__file__).resolve().parent
sys.path.insert(0, str(PAPER))
import check_display as reader
from records import pretty, render
sys.path.pop(0)

PROJECTS = tuple(f"P{i:02}" for i in range(1, 31))
ARMS = ("hidden", "stated")
UNIT = 3840
REPS = 10000


def need(ok, why):
    if not ok:
        raise ValueError(why)


@dataclass(frozen=True)
class Option:
    project: int
    operation: str
    gain: int
    uids: tuple


def operation(key, file, distance):
    """Use the symmetric channel and verified reference equality on all eight calls."""
    _, arm, _, _, seen, rate, _, _ = key
    shared = seen == 2
    if arm == "hidden" or shared:
        units = (5*distance,)*2
    else:
        units = tuple(distance*(10-rate if x == seen else rate) for x in (0, 1))
    weight = (2 if shared else 1)*(2 if arm == "hidden" else -1)
    return units[file], units[1-file], weight


def table(name):
    with (PAPER/"results"/(name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def inputs():
    calls, lanes = reader.evidence()
    current = lanes["main", "rnj"]
    repeat = lanes["repeat", "rnj"]
    # The independent S8 parser checks the journal -> coordinate -> file.
    # Compare request digests for the repeat and original separately.
    with ZipFile(reader.ARCHIVE) as z:
        def digests(mode):
            raw = z.read("Statistics/Prospective/"+mode+"_ledger.csv").decode()
            return [r["request"] for r in csv.DictReader(StringIO(raw)) if r["profile"] == "rnj"]
        first, second = digests("main"), digests("repeat")
    need(len(current) == len(first) == 2076 and len(second) == len(repeat), "lane size")
    changed, compared = Counter(), Counter()
    for key, (other, j) in repeat.items():
        chosen, i = current[key]
        need(first[i-1] == second[j-1], "repeat request mismatch")
        compared[key[1]] += 1
        changed[key[1]] += int(other != chosen)
    recorded = table("loader_moves")
    by_uid = {r["uid"]: r for r in recorded}
    need(len(by_uid) == len(recorded) == 684, "missing/duplicate UID")
    scores, new, capacities = [0]*30, [0]*30, [0]*30
    actions = defaultdict(list)
    for model in ("olmo", "gemma", "rnj"):
        for key, (choice, seq) in lanes["main", model].items():
            pid, arm = key[:2]
            if arm not in ARMS:
                continue
            i = PROJECTS.index(pid)
            distance = sum(a != b for a, b in calls[pid][2:])
            cost, alt, weight = operation(key, choice, distance)
            scores[i] += weight*cost
            replaced = repeat[key][0] if model == "rnj" and key in repeat else choice
            new[i] += weight*(cost if replaced == choice else alt)
            if model != "rnj":
                continue
            uid = ".".join(map(str, key))
            r = by_uid.pop(uid)
            need((r["pid"], r["arm"]) == (pid, arm) and
                 tuple(int(r[k]) for k in ("index", "choice", "original", "switched", "invalid", "weight"))
                 == (seq, choice, cost, alt, 80, weight), "alternative cost "+uid)
            capacities[i] += 1
            improving = [(op, weight*(v-cost)) for op, v in (("flip", alt), ("invalidate", 80))
                         if weight*(v-cost) > 0]
            need(len(improving) <= 1, "overlapping positive edit classes")
            for op, size in improving:
                actions[i, op, size].append(uid)
    need(not by_uid and sum(capacities) == 684 and sum(scores) == -864, "contrast")
    for pid, value, row in zip(PROJECTS, scores, table("projects"), strict=True):
        need(pid == row["project"] and Fraction(value, UNIT) == Fraction(row["panel_delta_exact"]),
             "project score")
    checks = [r for r in table("repeat_effects") if r["profile"] == "rnj"]
    need(len(checks) == 5 and sum(compared.values()) == len(second)
         and all((compared[r["arm"]], changed[r["arm"]]) ==
                 (int(r["pairs"]), int(r["switched"])) for r in checks), "repeat counts")
    report = dict(matched=compared, changed=changed, h1=sum(compared[a] for a in ARMS),
                  primary_delta_units=sum(new)-sum(scores), replacement=tuple(new))
    options = tuple(Option(i, op, amount, tuple(sorted(keys))) for (i, op, amount), keys
                    in sorted(actions.items()))
    return tuple(scores), options, tuple(capacities), report


def draws(n):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 11), "CPython 3.11")
    rng = Random(20261222)
    return tuple(bytes(rng.randrange(n) for _ in range(n)) for _ in range(REPS))


def sampled(values, samples):
    return [sum(values[i] for i in sample) for sample in samples]


class Grid:
    """Packed exact sign comparisons of one placement across all registered draws."""
    # Three bytes per total, biased by 2**23. No cross-column carries are possible.
    BIAS = 1 << 23

    def __init__(self, original, samples):
        n = self.n = len(original)
        need(n and samples and all(len(s) == n and min(s) >= 0 and max(s) < n
                                   for s in samples), "draw roster")
        self.size = len(samples)
        self.maximum = max(map(abs, original))
        need(n*self.maximum < self.BIAS, "initial total outside grid")
        self.mask = int.from_bytes(b"\x00\x00\x80"*len(samples), "little")
        self.initial = int.from_bytes(b"".join((x+self.BIAS).to_bytes(3, "little")
                                                for x in sampled(original, samples)), "little")
        self.columns = [int.from_bytes(b"".join(s.count(i).to_bytes(3,"little") for s in samples),
                                      "little") for i in range(n)]

    def count(self, deltas):
        need(len(deltas) == self.n and all(type(d) is int and d >= 0 for d in deltas)
             and self.n*(self.maximum+max(deltas)) < self.BIAS, "invalid positive increments")
        result = self.initial + sum(d*x for d, x in zip(deltas, self.columns, strict=True) if d)
        return (result & self.mask).bit_count()


@lru_cache(maxsize=8192)
def exact(ordered):
    """Count all ordered draws with nonnegative sum (including exact ties).

    Store polynomial coefficients as integer digits, with radix > n**n.
    Exponents are shortfalls from the maximum. Truncation does not change
    lower coefficients. Summing digits modulo radix-1 recovers the tail mass.
    """
    n = len(ordered)
    need(1 <= n <= 30 and all(type(v) is int for v in ordered), "exact score vector")
    unit = gcd(*ordered) or 1
    top = max(ordered)
    if top < 0:
        return 0
    if min(ordered) >= 0:
        return n**n
    bits = (n**n).bit_length()+1
    terms = (n*top//unit)+1
    need(bits*terms < 4_000_000, "score range outside study")
    degree = [(top-v)//unit for v in ordered]
    poly = sum(1 << (bits*k) for k in degree if k < terms)
    # The modulus is a power of the radix, so this computes just the
    # coefficients at shortfalls 0 through n*top inclusive.
    mask = (1 << (bits*terms))-1
    result = 1
    for bit in bin(n)[2:]:
        result = (result*result) & mask
        if bit == "1":
            result = (result*poly) & mask
    return result % ((1 << bits)-1)


def cross(count, total):
    # A left-inverse 97.5% quantile >=0 iff strictly more than 1/40 are nonnegative.
    need(0 <= count <= total and total > 0, "tail count")
    return 40*count > total


def allocations(options, k, n, distinct):
    """All strictly improving project-action multisets and their UID multiplicities."""
    for indices in combinations_with_replacement(range(len(options)), k):
        if distinct and len({options[i].project for i in indices}) < k:
            continue
        deltas, multiplicity = [0]*n, 1
        for i, count in Counter(indices).items():
            option = options[i]
            multiplicity *= comb(len(option.uids), count)
            deltas[option.project] += option.gain*count
        if multiplicity:
            yield tuple(deltas), multiplicity, indices


def choices(capacities, k, distinct):
    if not distinct:
        return comb(sum(capacities), k)
    poly = [1]+[0]*k
    for count in capacities:
        for j in reversed(range(1, k+1)):
            poly[j] += poly[j-1]*count
    return poly[k]


def increment(base, delta):
    return tuple(x+y for x, y in zip(base, delta, strict=True))


def ids(options, indices):
    return [(options[i].operation, uid) for i, n in Counter(indices).items()
            for uid in options[i].uids[:n]]


def certificate(base, samples, options, indices, delta):
    """Re-score one fixed perturbation via plain sums and a full discrete convolution."""
    need(len(samples) == REPS, "the endpoint ranks require 10000 draws")
    scores = increment(base, delta)
    t = sorted(sampled(scores, samples))
    n = len(scores)
    hist = Counter({0: 1})
    types = Counter(scores)
    for _ in scores:
        following = defaultdict(int)
        for x, frequency in types.items():
            for prior, count in hist.items():
                following[prior+x] += count*frequency
        hist = following
    need(sum(hist.values()) == n**n, "resampling mass")
    tails = (sum(x >= 0 for x in t), sum(m for x, m in hist.items() if x >= 0))
    need(tails == (Grid(base, samples).count(delta), exact(tuple(sorted(scores)))), "tail disagreement")
    endpoints = []
    for m in (1, 39):
        count = 0
        for z, mass in sorted(hist.items()):
            count += mass*40
            if count >= m*n**n:
                endpoints.append(z)
                break
    ci = [t[249], t[9749]]
    need((ci[-1] >= 0) == cross(tails[0], REPS) and (endpoints[-1] >= 0) ==
         cross(tails[1], n**n), "percentile rank")
    return dict(operations=ids(options, indices), sum=sum(scores),
                seeded=ci, empirical=endpoints, nonnegative=tails)


def scan_level(base, options, capacities, grid, k, distinct, invalid):
    n = len(base)
    all_sets = choices(capacities, k, distinct)*(2 if invalid else 1)**k
    favorable = [sum(len(x.uids) for x in options if x.project == i) for i in range(n)]
    candidate_sets = choices(favorable, k, distinct)
    tally = Counter(dict(both=0, only_seeded=0, only_exact=0, neither=0))
    groups = Counter(tally)
    best = {}
    first = {}
    for delta, count, indices in allocations(options, k, n, distinct):
        seeded = grid.count(delta)
        law = exact(tuple(sorted(increment(base, delta))))
        grid_hit, law_hit = cross(seeded, grid.size), cross(law, n**n)
        which = ("both" if law_hit else "only_seeded") if grid_hit else (
                 "only_exact" if law_hit else "neither")
        tally[which] += count
        groups[which] += 1
        first.setdefault(which, ids(options, indices))
        for method, score in (("seeded", seeded), ("empirical", law)):
            if method not in best or score > best[method][0]:
                best[method] = score, indices, delta
    need(sum(tally.values()) == candidate_sets and 0 < candidate_sets <= all_sets, "set count")
    return dict(changes=k, all_sets=all_sets, positive_sets=candidate_sets, hits=dict(tally),
                seeded_sets=tally["both"]+tally["only_seeded"],
                empirical_sets=tally["both"]+tally["only_exact"],
                allocations=dict(groups), peak={k:v[0] for k, v in best.items()}, first=first), best


def first_budget(base, options, capacities, grid, samples, *, distinct, invalid):
    options = tuple(o for o in options if invalid or o.operation == "flip")
    evidence, levels = {}, []
    # Only positive steps can be necessary on the frontier. A zero/negative
    # step could be removed and no resampled sum would decrease.
    for k in range(1, 5):
        row, winners = scan_level(base, options, capacities, grid, k, distinct, invalid)
        levels.append(row)
        for method, (tail, indices, delta) in winners.items():
            if cross(tail, grid.size if method == "seeded" else len(base)**len(base)):
                if method not in evidence:
                    evidence[method] = dict(k=k, witness=certificate(base, samples, options, indices, delta))
        if len(evidence) == 2:
            break
    need(len(evidence) == 2, "budget not bracketed. Do not extrapolate")
    return dict(distinct_projects=distinct, allow_invalid=invalid, levels=levels, crossings=evidence)


def means(base, options):
    result = {}
    for key in ("valid", "including_invalid"):
        improvements = sorted([o.gain for o in options if key == "including_invalid"
                               or o.operation == "flip" for _ in o.uids], reverse=True)
        gains = [sum(base)]
        for y in improvements:
            gains.append(gains[-1]+y)
        cutoffs = {label: next(i for i, g in enumerate(gains) if g >= target) for label, target in
                   (("nonnegative_mean", 0), ("positive_mean", 1),
                    ("benchmark_mean", UNIT*len(base)//20))}
        saved = {r["threshold"]: int(r["cap"]) for r in table("loader_crossings")
                 if r["states"] == key and r["threshold"].endswith("_mean")}
        need(cutoffs == saved, "mean sensitivity disagreement")
        result[key] = cutoffs
    return result


def audit():
    pin = sha256((PAPER/"LOADER_ENDPOINT_PLAN.md").read_bytes()).hexdigest()
    need(pin == "a5a3eddc17ced0880da1d495eb6a32c5b7540e988f4533907f0b1e37584bc18b", "plan drift")
    base, options, capacities, repeat = inputs()
    samples = draws(len(base))
    grid = Grid(base, samples)
    original = certificate(base, samples, (), (), (0,)*len(base))
    need(original["seeded"] == [-1512, -224] and original["empirical"] == [-1528, -224],
         "original intervals")
    repeat_scores = repeat.pop("replacement")
    need(repeat_scores == base and not any(repeat["changed"].values()), "recorded repeat mismatch")
    comparisons = [first_budget(base, options, capacities, grid, samples,
                                distinct=distinct, invalid=invalid)
                   for invalid, distinct in product((False, True), repeat=2)]
    return dict(status="POST HOC. Fixed changes to Rnj H1 decisions only. No new replies.",
                plan_sha256=pin,
                projects=len(base), total_scale=UNIT*len(base), registered_draws=REPS,
                indices_sha256=sha256(b"".join(samples)).hexdigest(), ordered_draws=len(base)**len(base),
                original=original, repeat=repeat, mean_crossings=means(base, options),
                comparisons=comparisons)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = audit()
    render(PAPER/"results/loader_endpoint.json", pretty(data), args.write)
    print("Upper endpoint sensitivity only. Original-loader outcomes remain unknown.")
    for r in data["comparisons"]:
        print("Allow invalid", r["allow_invalid"], "distinct projects", r["distinct_projects"],
              "minimum counts", {k: v["k"] for k,v in r["crossings"].items()})


if __name__ == "__main__":
    main()
