"""Verify the post hoc upper endpoint frontier independently of loader_endpoint.

Input is the original project and per-UID loss tables. The adjacent primary
calculation separately verifies them against S8. This check directly enumerates
improving UID subsets, adds multiplicities in each seeded draw and counts the
entire empirical upper tail with two independent halves of equal sample size.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
import json
from math import prod
from pathlib import Path
import random
import sys

DATA = Path(__file__).resolve().parent/"results"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (DATA/name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def sums(values, size):
    """Convolve size empirical draws by ordinary dictionary addition."""
    mass = Counter(values)
    counts = {0: 1}
    for _ in range(size):
        nxt = defaultdict(int)
        for value, multiplicity in mass.items():
            for x, w in counts.items():
                nxt[x+value] += multiplicity*w
        counts = nxt
    return counts


@lru_cache(maxsize=8192)
def nonnegative(values):
    n = len(values)
    need(n > 0 and n % 2 == 0, "need an even panel")
    half = sums(values, n//2)
    points = sorted(half)
    running = [0]
    for y in points:
        running.append(running[-1]+half[y])
    need(running[-1] == n**(n//2), "lost paths")
    # For each total from draws 1..15, count all compatible totals from 16..30.
    return sum(half[y]*(running[-1]-running[bisect_left(points, -y)]) for y in points)


def inputs():
    records = read("projects.csv")
    keys = [r["project"] for r in records]
    need(keys == [f"P{x:02}" for x in range(1, 31)], "roster")
    values = [3840*Fraction(r["panel_delta_exact"]) for r in records]
    need(sum(values) == -864 and all(v.denominator == 1 for v in values), "baseline")
    operations = {}
    for row in read("loader_moves.csv"):
        pair = {}
        for k, field in (("flip", "switched"), ("invalidate", "invalid")):
            count = int(row["weight"])*(int(row[field])-int(row["original"]))
            pair[k] = (keys.index(row["pid"]), count)
        uid = row["uid"]
        need(uid not in operations and uid.startswith(row["pid"]+"."+row["arm"]+".")
             and min(pair["flip"][1], pair["invalidate"][1]) <= 0, "UID or overlapping alternatives")
        operations[uid] = pair
    need(len(operations) == 684, "Rnj contrast size")
    return tuple(map(int, values)), operations


def resample(base, operations):
    gen = random.Random(20261222)
    samples = [tuple(gen.randint(0, 29) for _ in base) for _ in range(10000)]
    original = tuple(sum(base[i] for i in seq) for seq in samples)
    effects = {v for pair in operations.values() for v in pair.values() if v[1] > 0}
    columns = {v: tuple(s.count(v[0])*v[1] for s in samples) for v in effects}
    return sha256(b"".join(map(bytes, samples))).hexdigest(), original, columns


def combine(draws, changes):
    # Scalar comparisons, no packed integer arithmetic.
    if len(changes) == 1:
        return sum(x+y >= 0 for x,y in zip(draws, changes[0], strict=True))
    if len(changes) == 2:
        return sum(x+y+z >= 0 for x,y,z in zip(draws, *changes, strict=True))
    if len(changes) == 3:
        return sum(x+y+z+w >= 0 for x,y,z,w in zip(draws, *changes, strict=True))
    raise ValueError("unexpected frontier")


def counts(base, operations, draws, columns, allow, k):
    kinds = ["flip", "invalidate"] if allow else ["flip"]
    positive = sorted(pair[t] for pair in operations.values() for t in kinds if pair[t][1] > 0)
    # There is at most one strictly improving operation per UID. Enumerate
    # individual labels first, then cache equivalent project-score vectors.
    multiset = Counter(combinations(positive, k))
    for adjustments, n in multiset.items():
        vector = list(base)
        for i, move in adjustments:
            vector[i] += move
        high = combine(draws, [columns[v] for v in adjustments])
        exact = nonnegative(tuple(sorted(vector)))
        p, q = high >= 251, exact > 30**30//40
        group = {(True, True):"both", (False, False):"neither",
                 (True, False):"only_seeded", (False, True):"only_exact"}[p,q]
        yield adjustments, n, group, high, exact


def intervals(base, draws, effect, columns):
    scores = list(base)
    for i, gain in effect:
        scores[i] += gain
    sample = sorted(sum(row) for row in zip(draws, *(columns[v] for v in effect), strict=True))
    mass = sums(scores, len(base))
    rank, lo, hi = 0, None, None
    for total in sorted(mass):
        rank += mass[total]
        if rank >= 30**30//40 and lo is None:
            lo = total
        if rank >= 39*30**30//40 and hi is None:
            hi = total
    need(rank == 30**30, "interval support")
    return dict(sum=sum(scores), seeded=[sample[249], sample[9749]], empirical=[lo, hi],
                nonnegative=[len(sample)-bisect_left(sample, 0),
                             sum(n for t, n in mass.items() if t >= 0)])


def amend(operations, items, distinct, allow):
    need(len({uid for op,uid in items}) == len(items) and
         all(uid in operations and op in operations[uid] and
             (op == "flip" or (op == "invalidate" and allow)) for op,uid in items), "unknown or reused UID or edit")
    effects = tuple(sorted(operations[uid][op] for op,uid in items))
    need(all(delta > 0 for _,delta in effects) and
         (not distinct or len({i for i,_ in effects}) == len(items)), "witness outside scope")
    return effects


def verify(data):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 11), "CPython 3.11")
    need(data["status"].startswith("POST HOC.") and data["projects"] == 30 and
         data["total_scale"] == 30*3840 and data["ordered_draws"] == 30**30 and
         data["registered_draws"] == 10000 and
         data["plan_sha256"] == sha256((DATA.parent/"LOADER_ENDPOINT_PLAN.md").read_bytes()).hexdigest(),
         "analysis scope or scale")
    base, ops = inputs()
    for allow, key in ((False,"valid"), (True,"including_invalid")):
        best = sorted((max(m["flip"][1], m["invalidate"][1] if allow else 0)
                       for m in ops.values()), reverse=True)
        for metric, target in (("nonnegative_mean",0),("positive_mean",1),("benchmark_mean",5760)):
            k = data["mean_crossings"][key][metric]
            need(1 <= k <= len(best) and sum(base)+sum(best[:k-1]) < target <= sum(base)+sum(best[:k]),
                 "incorrect mean threshold")
    signature, draws, columns = resample(base, ops)
    need(signature == data["indices_sha256"] and dict(intervals(base, draws, (), columns), operations=[]) ==
         data["original"], "original draw order or intervals")
    groups = {(r["allow_invalid"], r["distinct_projects"]): r for r in data["comparisons"]}
    need(set(groups) == {(False,False),(False,True),(True,False),(True,True)} and
         len(data["comparisons"]) == 4 and
         list(groups) == sorted(groups), "design scope or comparison order")
    sizes = list(Counter(e["flip"][0] for e in ops.values()).values())
    total = 0
    for allow, end in ((False, 3), (True, 1)):
        for k in range(1, end+1):
            outputs = list(counts(base, ops, draws, columns, allow, k))
            total += sum(r[1] for r in outputs)
            for distinct in (False, True):
                entry = groups[allow, distinct]
                need(len(entry["levels"]) == end, "frontier length")
                recorded = entry["levels"][k-1]
                uid, allocations, cache = Counter(), Counter(), {}
                for effects, n, label, high, law in outputs:
                    if distinct and len({i for i,_ in effects}) < k:
                        continue
                    uid[label] += n
                    allocations[label] += 1
                    cache[effects] = label, high, law
                choices = sum(prod(p) for p in combinations(sizes,k)) if distinct else (
                    prod(range(684-k+1,685))//(1,1,2,6)[k])
                need(recorded["changes"] == k and recorded["all_sets"] == choices*(1+int(allow))**k and
                     recorded["positive_sets"] == sum(uid.values()) and
                     recorded["seeded_sets"] == uid["both"]+uid["only_seeded"] and
                     recorded["empirical_sets"] == uid["both"]+uid["only_exact"] and
                     uid == Counter(recorded["hits"]) and allocations == Counter(recorded["allocations"]),
                     "edit set counts")
                need(set(recorded["first"]) == set(uid), "examples")
                for label, example in recorded["first"].items():
                    need(cache[amend(ops, example, distinct, allow)][0] == label, "wrong example class")
                for index, method in enumerate(("seeded","empirical"), 1):
                    peak = max(r[index] for r in cache.values())
                    hit = (peak >= 251) if index == 1 else (peak > 30**30//40)
                    need(peak == recorded["peak"][method] and hit == (k == end), "earliest endpoint")
                    if hit:
                        target = entry["crossings"][method]
                        witness = target["witness"].copy()
                        changes = amend(ops, witness.pop("operations"), distinct, allow)
                        need(target["k"] == len(changes) == k and cache[changes][index] == peak and
                             intervals(base, draws, changes, columns) == witness, "witness mismatch")
    return total


if __name__ == "__main__":
    data = json.loads((DATA/"loader_endpoint.json").read_bytes())
    print(verify(data), "positive-subset evaluations across both edit policies, including shared singles.")
    print("Two-half exact tails and ordinary seeded sums agree with the stored counts.")
