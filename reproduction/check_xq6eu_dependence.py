"""Second calculation for xq6eu_dependence.py --json. No imports from that script.

The archive reader is reused only for raw journal verification and typed calls.
One arm suffices by the rate reversal identity on these complete client records.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
import json
from math import comb, factorial, prod
from pathlib import Path
import re
import sys
from zipfile import ZipFile

ARTICLE = Path(__file__).resolve().parents[1]/"paper/xq6eu_tse"
FAMILIES = ((3,4,5,6,7,8,11,20,22,29), (2,15,23,24,25,26), (9,10,13,28),
            (14,16,17,18,27,30), (1,12,19,21))
NAMES = tuple(f"P{i:02}" for i in range(1,31))
FAMILY = {f"P{i:02}": j for j, group in enumerate(FAMILIES) for i in group}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def read():
    sys.path.insert(0, str(ARTICLE))
    try:
        from check_mechanism import evidence, S8
    finally:
        sys.path.pop(0)
    decisions, calls = evidence()
    scores = {}
    for p in NAMES:
        distinct = sum(a != b for a,b in calls[p][2:])
        changes = 0
        if calls[p][0][0] != calls[p][0][1]:
            for model, seen, flip, order in product(("olmo", "rnj", "gemma"), range(2),
                                                     range(2), range(2)):
                low, high = (decisions[model,p,"stated",seen,r,flip,order,-1][1] for r in (1,9))
                changes += int(high == seen)-int(low == seen)
        scores[p] = distinct*changes   # ratio scaled by 480
    with ZipFile(S8) as z:
        packages = json.loads(z.read("paper/caller_study/revision/intent/packages.json"))
    # On these 36 fixed entries all markers are earlier Python or Windows only.
    # Parse the dependency graph separately from the S8 reuse table.
    check(len(packages) == 36, "package count")
    graph = {}
    for entry in packages:
        name = entry["package"].lower()
        graph[name] = {name}
        for rule in entry["dependencies"]:
            head, sep, condition = rule.partition(";")
            if sep:
                check('sys_platform == "win32"' in condition or
                      re.fullmatch(r'python_version\s*(?:==|<)\s*"(2\.7|3\.[2458])"',
                                   condition.strip()), "new marker")
                continue
            dep = re.split(r"[ (<>=!\[]", head)[0].lower().replace("_","-")
            graph[name].add(dep)
    while True:
        closed = {p:set.union(*(graph[v] for v in nodes)) for p,nodes in graph.items()}
        if closed == graph:
            break
        graph = closed
    footprints = {p:graph[info["package"].lower()] for p,info in zip(NAMES,packages)}
    edges = {(i,j) for i,j in combinations(NAMES,2) if footprints[i]&footprints[j]}
    return scores, edges


def tail_frequency(scores, *, strict=False):
    """Integer coefficients of G(x)^m via G H' = m G' H."""
    n = len(scores)
    top = max(scores)
    if top < 0:
        return 0
    terms = Counter(top-x for x in scores)
    constant = terms.pop(0)
    other = sorted((d, w, (n+1)*d) for d,w in terms.items())
    coefficients = [constant**n]
    for k in range(1, top*n+1):
        numerator = 0
        for d, count, multiplier in other:
            if d > k:
                break
            numerator += count*(multiplier-k)*coefficients[k-d]
        c, remainder = divmod(numerator, k*constant)
        check(not remainder and c>=0, "nonintegral power coefficient")
        coefficients.append(c)
    return sum(coefficients) - (coefficients[-1] if strict else 0)


def histories(weights, steps):
    """Merge two existing groups, count orders, then divide by histories per partition.

    The second coordinate counts original components, not projects.
    """
    n = len(weights)
    states = {tuple(sorted((v,1) for v in weights)): 1}
    for _ in range(steps):
        next_states = defaultdict(int)
        for groups, ways in states.items():
            counts = Counter(groups)
            for x,y in combinations_with_replacement(counts,2):
                mult = comb(counts[x],2) if x == y else counts[x]*counts[y]
                if mult:
                    merged = list(groups)
                    merged.remove(x)
                    merged.remove(y)
                    merged.append((x[0]+y[0], x[1]+y[1]))
                    next_states[tuple(sorted(merged))] += mult*ways
        states = next_states
    check(sum(states.values()) == prod(comb(n-i, 2) for i in range(steps)), "merge paths")
    parts = defaultdict(Counter)
    for groups, ways in states.items():
        shape = tuple(sorted(size for _,size in groups if size>1))
        denom = factorial(steps)*prod(factorial(s) for s in shape)
        count, rem = divmod(ways*2**steps, denom)
        check(rem==0 and count, "nonintegral partitions")
        parts[tuple(a for a,b in groups)][shape] += count
    return parts


def connectivity(nodes, edges):
    available = set(nodes)
    result = []
    while available:
        current = {min(available)}
        while True:
            expanded = current | {x for e in edges if current.intersection(e) for x in e}
            if current == expanded:
                break
            current = expanded
        available.difference_update(current)
        result.append(tuple(sorted(current)))
    return tuple(result)


def operations_only(blocks, scores, positive):
    """Enumerate only components connected through at least one shared category."""
    n = len(blocks)
    labels = [{FAMILY[p] for p in b} for b in blocks]

    def connected(group):
        active = set(labels[group[0]])
        rest = set(group[1:])
        while rest:
            hit = {i for i in rest if labels[i]&active}
            if not hit:
                return False
            for i in hit:
                active.update(labels[i])
            rest -= hit
        return True

    options = {q:[frozenset(g) for g in combinations(range(n), q) if connected(g)]
               for q in range(2, 5)}
    summary = {}
    for shape, seq in [("4", ((a,) for a in options[4])),
                       ("2+3", product(options[2], options[3])),
                       ("2+2+2", combinations(options[2], 3))]:
        total = hit = 0
        for grouping in seq:
            used = frozenset.union(*grouping)
            if len(used) != sum(map(len, grouping)):
                continue
            terms = [scores[j] for j in range(n) if j not in used]
            terms += [sum(scores[k] for k in g) for g in grouping]
            hit += tuple(sorted(terms)) in positive
            total += 1
        summary[shape] = (hit,total)
    return summary


def distribution(pairs):
    """Separate ordered draws of isolates and multinomial counts of other groups."""
    m = len(pairs)
    singles = [x for x,n in pairs if n==1]
    larger = [(x,n) for x,n in pairs if n>1]
    by_length = [Counter({0: 1})]
    for _ in range(m):
        row = Counter()
        for score, mult in by_length[-1].items():
            for x in singles:
                row[score+x] += mult
        by_length.append(row)

    dist = Counter()

    def multinomial(index, left, total, count, ways):
        if index == len(larger):
            for score, mult in by_length[left].items():
                dist[F(score+total, (left+count)*480)] += ways*mult
            return
        x, n = larger[index]
        for k in range(left+1):
            multinomial(index+1, left-k, total+k*x, count+k*n, ways*comb(left,k))

    multinomial(0, m, 0, 0, 1)
    check(sum(dist.values()) == m**m, "ordered mass")
    return dist


def witness(scores, groups, expected):
    check(sorted(p for b in groups for p in b) == list(NAMES), "witness membership")
    links = sorted(" ".join(b) for b in groups if len(b)>1)
    check(links == expected["linked"], "witness groups")
    atoms = [(sum(scores[i] for i in b), len(b)) for b in groups]
    dist = distribution(atoms)
    m = len(atoms)
    count = sum(c for x,c in dist.items() if x>=0)
    check(len(dist) == expected["distinct"] and expected["blocks"] == m
          and expected["draws"] == m**m and count == expected["nonnegative"]
          and dist[0] == expected["zero"] and count-dist[0] == expected["positive"],
          "witness summary")
    for name, alpha in (("low",1), ("high",39)):
        point = F(expected[name])
        left = sum(c for x,c in dist.items() if x<point)
        check(40*left < alpha*m**m <= 40*(left+dist[point]), "witness rank")
    return F(count,m**m)


def from_links(groups):
    parsed = [tuple(s.split()) for s in groups]
    seen = set(p for block in parsed for p in block)
    return tuple(sorted(parsed+[(p,) for p in NAMES if p not in seen]))


def check_sweep(hist, scores, block, base=None, *, weak=None):
    totals, reached, positive = Counter(), Counter(), Counter()
    tails = {}
    wanted = set()
    for signature, counts in hist.items():
        n = len(signature)
        t, den = tail_frequency(signature), n**n
        tails[signature] = F(t, den)
        totals.update(counts)
        if t*40>den:
            wanted.add(signature)
            reached.update(counts)
            if tail_frequency(signature, strict=True)*40>den:
                positive.update(counts)
    check(len(hist)==block["multisets"] and sum(totals.values())==block["partitions"]
          and sum(reached.values())==block["reaching"]
          and sum(positive.values())==block["above"], "partition totals")
    check(min(tails.values())==F(block["minimum"]) and max(tails.values())==F(block["maximum"]),
          "frequency range")
    low = from_links(block["minimum_links"])
    example = block["maximizing_example"]
    high = from_links(example["linked"])
    for parts in (low,high):
        check(sorted(p for b in parts for p in b)==list(NAMES), "partition")
        if base is not None:
            check(len(parts) == len(next(iter(hist))), "wrong merger depth")
            check(all(any(set(x)<=set(b) for b in parts) for x in base), "lost link")
        else:
            check(parts in weak, "not a subgraph")
    check(tails[tuple(sorted(sum(scores[p] for p in b) for b in low))]==min(tails.values())
          and witness(scores, high, example)==max(tails.values()), "extreme witnesses")
    return {"+".join(map(str,k)) or "none": (reached[k],totals[k]) for k in totals}, wanted


def verify(data):
    scores, edges = read()
    check(data["scores"]==scores and F(data["mean"])==F(-3,400)
          and F(data["score_unit"])==F(1,480) and data["links"]==sorted(map(list,edges)),
          "archive and scale")
    families = {(i,j) for i,j in combinations(NAMES,2) if FAMILY[i]==FAMILY[j]}
    for name, links in (("project",set()), ("operation", families),
                        ("operation_and_support", families|edges)):
        witness(scores, connectivity(NAMES,links), data[name])
    base = connectivity(NAMES, edges)
    weights = tuple(sum(scores[p] for p in b) for b in base)
    weak_set = {connectivity(NAMES, e) for n in range(9) for e in combinations(edges,n)}
    hist = defaultdict(Counter)
    for parts in weak_set:
        sig = tuple(sorted(sum(scores[p] for p in b) for b in parts))
        hist[sig][()] += 1
    check_sweep(hist,scores,data["edge_subsets"],weak=weak_set)
    print("Verified reversal scores, all weaker components and both operation stress cases.",
          flush=True)
    check(len(data["additional_joins"]) == 4, "join rows")
    for depth, row in enumerate(data["additional_joins"]):
        hist = histories(weights, depth)
        counts, matches = check_sweep(hist,scores,row,base)
        print(depth, "joins, at or above zero / total partitions by shape", counts, flush=True)
        print("of which strictly above zero", row["above"], flush=True)
    allowed = operations_only(base,weights,matches)
    count = sum(1 for a,b in combinations(base,2)
                if {FAMILY[k] for k in a} & {FAMILY[k] for k in b})
    check(data["connected_within_operations"] ==
          dict(edges=count, shapes={k:list(v) for k,v in allowed.items()}), "allowed coarsenings")
    print("Connected by shared operation", allowed, flush=True)
    print("Exact coefficient and rank checks passed. Post hoc scenarios only.")


if __name__ == "__main__":
    verify(json.load(sys.stdin))
