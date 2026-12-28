"""Retrospective component resampling on the fixed XQ6EU panel. Offline, stdout only."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/"paper"
S8 = BASE/"caller_study/output/Intent/S8_File.zip"
RAW = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
RESULTS = BASE/"xq6eu_tse/results"
UNIT = 480


def need(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def table(name):
    with (RESULTS/(name+".csv")).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def groups(keys, links):
    """Return a canonical partition, including every isolate."""
    current = {p: frozenset((p,)) for p in keys}
    for a, b in links:
        need(a in current and b in current and a != b, "invalid link")
        joined = current[a] | current[b]
        for member in joined:
            current[member] = joined
    return tuple(sorted(tuple(sorted(block)) for block in set(current.values())))


def source():
    sys.path.insert(0, str(HERE))
    try:
        import xq6eu_mix as reader
    finally:
        sys.path.pop(0)
    need(sha256(S8.read_bytes()).hexdigest() == RAW, "wrong archive")
    with ZipFile(S8) as z:
        roster = list(csv.DictReader(StringIO(z.read("Statistics/Panel/reuse.csv").decode())))
    cells, _ = reader.archive()   # explicit executions and response journals
    ids = reader.PROJECTS
    need([r["project"] for r in roster] == list(ids), "S8 roster order")
    results = table("projects")
    support, owners, values = {}, {}, {}
    for meta, row, risks in zip(roster, results, cells, strict=True):
        pid = meta["project"]
        x = F(sum(risks), 4*reader.UNIT)
        need(row["project"] == pid and row["package"] == meta["target"] and
             x == F(row["panel_delta_exact"]) and (UNIT*x).denominator == 1, "contrast")
        values[pid] = int(UNIT*x)
        support[pid] = {meta["target"], *meta["support"].split()}
        owners[pid] = meta["owner"].casefold()
    need(len(values) == 30 and sum(values.values()) == -108, "implemented mean")
    links = tuple((i, j) for i, j in combinations(ids, 2)
                  if owners[i] == owners[j] or support[i] & support[j])
    recorded = groups(ids, links)
    for row in roster:
        pid = row["project"]
        cluster, = [b for b in recorded if pid in b]
        need(set(cluster) == {pid, *row["linked_to"].split()}, "recorded components")
    ops = [r for r in table("theoretical_headroom") if r["profile"] == "panel"
           and r["project"] in ids]
    need([r["project"] for r in ops] == list(ids), "operation roster")
    labels = {r["project"]: r["operation"] for r in ops}
    need(len(set(labels.values())) == 5 and "" not in labels.values(), "operation labels")
    families = tuple((i,j) for i,j in combinations(ids,2) if labels[i] == labels[j])
    return values, links, families


def atom(values, partition):
    need(all(partition) and sorted(k for block in partition for k in block) == sorted(values),
         "missing or duplicate project")
    return tuple((sum(values[p] for p in block), len(block)) for block in partition)


def tail(sums, *, strict=False):
    """Count ordered draws with total >= 0 (or > 0 if strict). Integer inputs.

    Encode coefficients as digits in a base exceeding the entire path count.
    The degree is the shortfall from the best possible draw. Retain only
    powers through n*max, then sum their digits modulo base-1.
    """
    need(1 <= len(sums) <= 30 and all(type(v) is int for v in sums), "block sums")
    best = max(sums)
    n = len(sums)
    stop = n*best-int(strict)
    if stop < 0:
        return 0
    if min(sums) >= int(strict):
        return n**n
    bits = (n**n).bit_length()+1
    need((stop+1)*bits < 4_000_000, "fixture outside finite limits")
    poly = sum(1 << (bits*(best-x)) for x in sums if best-x <= stop)
    mask = (1 << (bits*(stop+1)))-1
    power = 1
    for bit in bin(n)[2:]:
        power = (power * power) & mask
        if bit == "1":
            power = (power * poly) & mask
    return power % ((1 << bits)-1)


def law(atoms):
    """Independent resample enumeration including the positive variable denominator."""
    need(atoms and all(type(x) is int and type(y) is int and y > 0 for x,y in atoms),
         "bad resampling block")
    counts = Counter(atoms)
    paths = {(0,0): 1}
    for _ in atoms:
        out = defaultdict(int)
        for (x, n), freq in counts.items():
            for (y, d), weight in paths.items():
                out[x+y, d+n] += freq*weight
        paths = out
    dist = Counter()
    for (num, den), mult in paths.items():
        dist[F(num, den*UNIT)] += mult
    return dist


def interval(atoms):
    dist = law(atoms)
    draws = len(atoms)**len(atoms)
    tail_count = sum(c for x,c in dist.items() if x >= 0)
    need(sum(dist.values()) == draws and tail_count == tail([v for v,_ in atoms]), "sign law")
    low = high = None
    cumulative = 0
    for x, count in sorted(dist.items()):
        cumulative += 40*count
        if low is None and cumulative >= draws:
            low = x
        if cumulative >= 39*draws:
            high = x
            break
    need((high >= 0) == (40*tail_count > draws), "tail criterion")
    return dict(draws=draws, distinct=len(dist), low=low, high=high, nonnegative=tail_count,
                zero=dist[0], positive=tail_count-dist[0])


def weak_panels(ids, links):
    """Different support edge sets producing the same partition count once."""
    need(len(links) <= 12, "too many footprint edges")
    return sorted({groups(ids, [e for e,b in zip(links, mask, strict=True) if b])
                   for mask in product((0,1), repeat=len(links))})


def stirling(n, k):
    row = [1]+[0]*n
    for _ in range(n):
        row = [0]+[row[i-1]+i*row[i] for i in range(1, n+1)]
    return row[k]


def joins(blocks, depth):
    """All partitions with depth fewer blocks, once per unordered partition.

    Non-singletons come in canonical order by the first base component used.
    Leave all lower indices in the remaining set as permanent singletons.
    """
    need(type(depth) is int and 0 <= depth < len(blocks) and depth <= 3, "join depth")

    def visit(chosen, unused, lower, left):
        if not left:
            yield chosen + tuple(blocks[x] for x in unused)
            return
        pool = [x for x in unused if x >= lower]
        for cost in range(1, left+1):
            for part in combinations(pool, cost+1):
                merged = tuple(member for i in part for member in blocks[i])
                rest = tuple(x for x in unused if x not in part)
                yield from visit(chosen+(merged,), rest, part[0]+1, left-cost)

    yield from visit((), tuple(range(len(blocks))), 0, depth)


def collapse(part):
    """All pairs of distinct blocks, ignoring repeated sums after the first pair."""
    n = len(part)
    for i,j in combinations(range(n), 2):
        if i and part[i] == part[i-1] or j>i+1 and part[j] == part[j-1]:
            continue
        new = part[:i] + part[i+1:j] + part[j+1:] + (part[i]+part[j],)
        yield tuple(sorted(new))


def reachable(sums, depth):
    """Separate enumeration of possible block-sum multisets by successive joins."""
    signatures = {tuple(sorted(sums))}
    for _ in range(depth):
        signatures = {q for p in signatures for q in collapse(p)}
    return signatures


def names(partition):
    return sorted(" ".join(map(str, sorted(b))) for b in partition if len(b) > 1)


def describe(values, partition):
    a = atom(values, partition)
    return dict(blocks=len(partition), linked=names(partition), **interval(a))


def sweep(values, partitions, *, base=None, depth=None):
    # Store only the possible multisets and their exact signed counts. Two
    # partitions with the same score multiset may have different ratio laws.
    cache = {}
    totals = {}
    lo, hi, reached, positive, count = F(2), F(-1), 0, 0, 0
    for blocks in partitions:
        for b in blocks:
            if b not in totals:
                totals[b] = sum(values[p] for p in b)
        sig = tuple(sorted(totals[b] for b in blocks))
        if sig not in cache:
            cache[sig] = (tail(sig), len(sig)**len(sig))
        top, den = cache[sig]
        if top*lo.denominator < den*lo.numerator:
            lo, least = F(top, den), blocks
        if top*hi.denominator > den*hi.numerator:
            hi, most = F(top, den), blocks
        if 40*top > den:
            reached += 1
            positive += (40*tail(sig, strict=True) > den)
        count += 1
    need(count, "empty set")
    if base is not None:
        need(count == stirling(len(base), len(base)-depth), "partition count")
        x = tuple(v for v, _ in atom(values, base))
        need(cache.keys() == reachable(x, depth), "block sums disagree")
    distinct = len(cache)
    cache.clear()
    result = dict(partitions=count, multisets=distinct, reaching=reached, above=positive,
                  minimum=lo, maximum=hi, minimum_links=names(least),
                  maximizing_example=describe(values, most))
    w = result["maximizing_example"]
    need(F(w["nonnegative"], w["draws"]) == hi, "maximum witness")
    return result


def same_operation(base, scores, families):
    """Follow-up. Three distinct between-component links from operation labels.

    Discard cycles that create fewer than three mergers. Store only the new
    non-singleton groups so equivalent spanning trees count once.
    """
    nodes = tuple(range(len(base)))
    weight = [sum(scores[p] for p in b) for b in base]
    locate = {p: i for i,b in enumerate(base) for p in b}
    edges = sorted({tuple(sorted((locate[i],locate[j]))) for i,j in families if locate[i]!=locate[j]})
    seen, saved, counts, reached = set(), {}, Counter(), Counter()
    m = len(nodes)-3
    for trio in combinations(edges,3):
        sub = tuple(sorted({k for pair in trio for k in pair}))
        joined = groups(sub, trio)
        if len(sub)-len(joined)!=3 or joined in seen:
            continue
        seen.add(joined)
        shape = "+".join(map(str, sorted(map(len,joined))))
        values = [weight[i] for i in nodes if i not in sub]
        values += [sum(weight[i] for i in g) for g in joined]
        key = tuple(sorted(values))
        if key not in saved:
            saved[key] = 40*tail(key) > m**m
        counts[shape] += 1
        reached[shape] += saved[key]
    return dict(edges=len(edges), shapes={s:[reached[s],counts[s]] for s in counts})


def audit():
    values, edges, family = source()
    base = groups(values, edges)
    singles = groups(values, ())
    weak = weak_panels(values, edges)
    need(len(base)==25 and len(edges)==8 and base in weak and singles in weak, "support links")
    original = describe(values, singles)
    partial = sweep(values, weak)
    more = []
    for d in range(4):
        if d == 3 and any(r["reaching"] for r in more):
            break
        more.append(sweep(values, joins(base, d), base=base, depth=d))
    reports = dict(project=original, dependency=more[0]["maximizing_example"])
    for row in table("exact_bootstrap"):
        reported = reports.pop(row["unit"])
        for k in ("blocks", "distinct", "low", "high"):
            need(str(reported[k]) == row[k], row["unit"]+" "+k)
        need(reported["draws"] == int(row["samples"]), "ordered draws")
    need(not reports, "missing exact target")
    return dict(scope="post hoc, implemented profiles only", score_unit=F(1, UNIT),
                scores=values, mean=F(sum(values.values()), UNIT*len(values)),
                links=edges, project=original, edge_subsets=partial, additional_joins=more,
                operation=describe(values, groups(values, family)),
                connected_within_operations=same_operation(base, values, family),
                operation_and_support=describe(values, groups(values, edges+family)))


def plain(report):
    print("Post hoc only. Fixed project mean", report["mean"], "in loss units.")
    print("Probability of nonnegative resamples (%), exact percentile intervals (pp).")
    for key in ("project", "operation", "operation_and_support"):
        row = report[key]
        print(key, row["blocks"], 100*row["nonnegative"]/row["draws"],
              float(row["low"]*100), float(row["high"]*100))
    for key, row in [("weaker", report["edge_subsets"]), *enumerate(report["additional_joins"])]:
        ex = row["maximizing_example"]
        print("Additional joins", key, "partitions", row["partitions"], "upper >= 0",
              row["reaching"], "upper > 0", row["above"], "range",
              *[float(row[k]*100) for k in ("minimum", "maximum")])
        print("  Example at maximum", ex["linked"], "interval",
              float(ex["low"]*100), float(ex["high"]*100))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = audit()
    if args.json:
        print(json.dumps(result, default=str, sort_keys=True, indent=2))
    else:
        plain(result)
