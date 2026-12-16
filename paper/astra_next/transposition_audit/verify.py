"""Reconstruct the two-letter graph and its optima from pinned assignment text."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, product
import json
from math import prod
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "transpositions"
NAMES = ("swap", "boundary", "adjacent", "run", "disjoint")


def require(ok, what):
    if not ok:
        raise ValueError(what)


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


def readers():
    """Use the separately written panel decoder, with its original local imports."""
    folder = ROOT / "recount_panel"
    sys.path.insert(0, str(folder))
    try:
        import design
        import receipts
    finally:
        sys.path.pop(0)
    require(all(Path(m.__file__).resolve().parent == folder for m in (design, receipts)),
            "unexpected reader import root")
    return design, receipts


def bitword(s):
    require(re.fullmatch(r"[AB]( [AB]){9}", s), "invalid execution row")
    return int(s.replace(" ", "").replace("A", "1").replace("B", "0"), 2)


def contexts(trials, kind):
    """Index by the displayed execution word. Row IDs break ties only."""
    grouped = defaultdict(dict)
    fixed = {}
    for t in trials:
        if t.slot[:2] != (kind, "raw"):
            continue
        s = t.row["prompt"]
        name, = re.findall(r"^Today (\w+) executed one mode\.", s, re.M)
        req, = re.findall(r"^" + name + r" requested: ([AB ]+)$", s, re.M)
        start, sep, tail = s.partition("\n" + name + " executed:  ")
        require(sep and tail.count(sep) == 0, "missing or duplicated execution line")
        done, end = tail.split("\n", 1)
        x, y = bitword(req), bitword(done)
        k = t.context.identity
        constant = (start, end, x)
        require(fixed.setdefault(k, constant) == constant, "nonexecution text changed")
        require(x.bit_count() == 5 and 10 - (x ^ y).bit_count() == t.count,
                "active count changed")
        require(y not in grouped[k], "duplicate main prompt")
        grouped[k][y] = t.slot[2]
    require(len(grouped) == 16 and all(len(g) == 60 and len(set(g.values())) == 60
                                       for g in grouped.values()), "missing prompts")
    return {k: (fixed[k][2], g) for k, g in grouped.items()}


def transitions(y):
    """Adjacent changes. Along with both ends and the histogram this fixes all bigrams."""
    return ((y ^ (y >> 1)) & 511).bit_count()


def stretches(y):
    return sorted(re.findall(r"0+|1+", format(y, "010b")))


def generate(req, words):
    """Repair two disagreements, then look up the candidate by its binary word."""
    low = [v for v in words if (v ^ req).bit_count() == 6]
    require(len(low) == 30, "wrong low count")
    sets = {tag: [] for tag in NAMES[:-1]}
    flips = Counter()
    for v in low:
        mismatch = [1 << j for j in range(10) if (req ^ v) >> j & 1]
        for i, j in combinations(mismatch, 2):
            w = v ^ i ^ j
            if w not in words:
                continue
            flips[i | j] += 1
            if (req & (i | j)) in (0, i | j):
                continue
            require(v.bit_count() == w.bit_count(), "unbalanced swap")
            pair = words[v], words[w]
            sets["swap"].append(pair)
            if (i | j) & 513:
                continue
            sets["boundary"].append(pair)
            if transitions(v) != transitions(w):
                continue
            sets["adjacent"].append(pair)
            if stretches(v) == stretches(w):
                sets["run"].append(pair)
    require(len(flips) == 45 and set(flips.values()) == {2} and len(sets["swap"]) == 50,
            "unexpected position multiplicity")
    return {k: sorted(v) for k, v in sets.items()}


def largest(edges):
    """Enumerate *all* maximum matchings without using augmenting paths."""
    neighbors = defaultdict(set)
    for u, v in edges:
        neighbors[u].add(v)
    left = sorted(neighbors)
    winners, record = [], -1

    def search(i, chosen, used):
        nonlocal winners, record
        if len(chosen) + len(left) - i < record:
            return
        if i == len(left):
            if len(chosen) > record:
                winners, record = [], len(chosen)
            winners.append(tuple(chosen))
            return
        u = left[i]
        for v in sorted(neighbors[u] - used):
            search(i + 1, chosen + [(u, v)], used | {v})
        search(i + 1, chosen, used)

    search(0, [], set())
    return winners


def bind(edges):
    """All observed components are stars. Sorted choice takes the first leaf."""
    degree = Counter(v for pair in edges["adjacent"] for v in pair)
    require(all(min(degree[u], degree[v]) == 1 for u, v in edges["adjacent"]),
            "adjacent graph is not a star forest")
    winners = largest(edges["adjacent"])
    return dict(edges, disjoint=min(winners)), winners


@lru_cache(maxsize=64)
def best(arcs, histogram, size=10, budget=4):
    """Minimize errors on the multiset of 2|E| arc ends using bottom-up projections."""
    require(0 <= budget <= size, "query budget")
    # Predict invert on low ends (0) and follow on high ends (1).
    occurrences = Counter((word, side) for arc in arcs for side, word in enumerate(arc))
    by_depth = [[] for _ in range(budget + 1)]
    for mask in range(1 << size):
        if mask.bit_count() <= budget:
            by_depth[mask.bit_count()].append(mask)
    masks = sum(by_depth, [])
    leaves = {}
    for m in masks:
        bins = defaultdict(lambda: [0, 0])
        for (word, side), n in occurrences.items():
            extra = word.bit_count() << size if histogram else 0
            bins[(word & m) | extra][side] += n
        leaves[m] = {label: min(counts) for label, counts in bins.items()}
    fixed = [len(arcs) - min(sum(leaves[m].values()) for m in depth) for depth in by_depth]
    adaptive = [fixed[0]]
    prev = leaves
    for remaining in range(1, budget + 1):
        level = {}
        for m in sum(by_depth[:budget + 1 - remaining], []):
            # Select the next split separately at each observation, including any free count.
            options = [(bit, prev[m | bit]) for bit in (1 << j for j in range(size))
                       if not m & bit]
            level[m] = {k: min(branch.get(k, 0) + branch.get(k | bit, 0)
                               for bit, branch in options) for k in leaves[m]}
        adaptive.append(len(arcs) - sum(level[0].values()))
        prev = level
    return dict(fixed=fixed, adaptive=adaptive)


def name(ctx):
    return "{}-{}-{}".format(*ctx)


def net_range(matchings):
    """Sharp possible change from replacing one maximum matching on fully valid choices."""
    ends = [{v for pair in m for v in pair} for m in matchings]
    return max(len(a - b) for a, b in combinations(ends, 2)) if len(ends) > 1 else 0


def verify_design(plans, target):
    data = None
    for header, trials in plans.values():
        for kind in ("both", "map"):
            g = contexts(trials, kind)
            require(data is None or g == data, "profile or layout mismatch")
            data = g
    rows, selected, options = {}, {}, {}
    total = Counter()
    for ctx, (request, words) in data.items():
        graph, choices = bind(generate(request, words))
        selected[ctx], options[ctx] = graph, choices
        inverse = {id_: y for y, id_ in words.items()}
        arcs = tuple(sorted((inverse[u], inverse[v]) for u, v in graph["swap"]))
        counts = {k: len(v) for k, v in graph.items()}
        total.update(counts)
        rows[name(ctx)] = dict(counts=counts, contrast_digest=sha256(canonical(graph)).hexdigest(),
                               positions=best(arcs, False), histogram=best(arcs, True))
    ceilings = {form: {kind: [sum(r[form][kind][k] for r in rows.values()) for k in range(5)]
                       for kind in ("fixed", "adaptive")} for form in ("positions", "histogram")}
    computed = dict(contexts=rows, counts=dict(total), ceilings=ceilings)
    require(canonical(computed) == canonical(target), "mismatch in graph, counts or policy optima")
    spectrum = Counter(map(len, options.values()))
    return selected, options, dict(
        counts=dict(total), ceilings=ceilings,
        matching_counts_by_context={str(k): v for k, v in sorted(spectrum.items())},
        all_joint_matchings=prod(map(len, options.values())),
        largest_valid_net_difference=sum(map(net_range, options.values())))


def summary(edges, values):
    """Complete-pair table and sharp bounds computed from reused endpoint weights."""
    table = Counter((values[u], values[v]) for u, v in edges)
    good = {(i, j): table[i, j] for i, j in product((0, 1), repeat=2)}
    weight = Counter()
    for u, v in edges:
        weight[u] -= 1
        weight[v] += 1
    known = sum(w for k, w in weight.items() if values[k] == 1)
    missing = [w for k, w in weight.items() if values[k] is None]
    return dict(n=len(edges), unique_endpoints=len(weight),
                gain=good[0, 1], loss=good[1, 0], follow_twice=good[1, 1],
                invert_twice=good[0, 0], incomplete=len(edges) - sum(good.values()),
                net=good[0, 1] - good[1, 0],
                lower=known + sum(min(0, w) for w in missing),
                upper=known + sum(max(0, w) for w in missing))


def combined(cells, include=lambda ctx: True):
    chosen = [m for k, m in cells.items() if include(k)]
    require(chosen, "empty subgroup")
    return {measure: sum(c[measure] for c in chosen) for measure in chosen[0]}


def verify_scores(selected, options, answers, target):
    out, alternatives = {}, {}
    for series, responses in answers.items():
        model = series.removeprefix("panel_")
        out[model], alternatives[model] = {}, {}
        for view in ("both", "map"):
            lookup = defaultdict(dict)
            for answer in responses:
                t = answer.trial
                if t.slot[:2] != (view, "raw"):
                    continue
                k = t.context.identity
                label = t.context.labels[t.context.producer]
                require(t.slot[2] not in lookup[k], "duplicate raw answer")
                lookup[k][t.slot[2]] = (None if answer.choice is None
                                        else int(answer.choice == label))
            require(set(lookup) == set(selected) and all(len(v) == 60 for v in lookup.values()),
                    "missing panel choices")
            views = out[model][view] = {}
            for tag in NAMES:
                cells = {k: summary(v[tag], lookup[k]) for k, v in selected.items()}
                result = dict(all=combined(cells), contexts={name(k): m for k, m in cells.items()})
                if tag == "swap":
                    result["by_task"] = {task: combined(cells, lambda k: k[0] == task)
                                         for task in {c[0] for c in selected}}
                    result["by_action"] = dict(retain=combined(cells, lambda k: k[1] == k[2]),
                                               edit=combined(cells, lambda k: k[1] != k[2]))
                views[tag] = result
            possible = [[summary(m, lookup[k])["net"] for m in options[k]] for k in lookup]
            value = views["disjoint"]["all"]
            alternatives[model][view] = dict(selected=value["net"], denominator=value["n"],
                                             minimum=sum(map(min, possible)),
                                             maximum=sum(map(max, possible)))
    require(canonical(out) == canonical(target), "independent transposition score mismatch")
    return alternatives


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed", action="store_true",
                   help="Also require the three sealed series and compare all reported choices")
    args = p.parse_args()
    design, receipts = readers()
    plans = design.load_plans()
    target = design.strict_json((REPORTS / "design.json").read_bytes())
    selected, options, result = verify_design(plans, target)
    if args.sealed:
        answers, _ = receipts.read_sealed(plans, ROOT / "runs")
        scores = design.strict_json((REPORTS / "results.json").read_bytes())
        result["net_across_maximum_matchings"] = verify_scores(selected, options, answers, scores)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
