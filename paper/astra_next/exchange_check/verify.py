"""Build pairing sensitivities from authenticated prompts and independent grading."""
from collections import Counter
from itertools import combinations, product

from ..recount_other import archive, decode, design, tally
from ..recount_other.archive import require
from .assignment import Graph

KEYS = "qgt"
WAVES = tuple("cycle_" + k for k in KEYS)


def construction():
    """Derive adjacency by correcting pairs of opposite mismatches in the low logs."""
    requested = decode.CY_REQUEST
    words = design.cycle_words()
    require(len(set(words)) == len(words) == 40 and all(Counter(w) == Counter(A=5, B=5) for w in words),
            "unexpected set of cycle words")
    def agreements(w):
        return sum(c == r for c, r in zip(w, requested, strict=True))
    low, high = (sorted(w for w in words if agreements(w) == n) for n in (4, 6))
    require(len(low) == len(high) == 20, "unbalanced rates")
    lookup = {w: j for j, w in enumerate(high)}
    neighbors = []
    edits = {}
    for i, w in enumerate(low):
        row = []
        wrong = [p for p, r in enumerate(requested) if w[p] != r]
        for a, b in combinations(wrong, 2):
            if w[a] == w[b]:
                continue
            x = list(w)
            x[a], x[b] = x[b], x[a]
            j = lookup.get("".join(x))
            if j is not None:
                row.append(j)
                edits[i, j] = (a, b)
        neighbors.append(row)
    graph = Graph(neighbors)
    require(len(edits) == 70 and graph.count == 16829, "edge or matching count")
    for p, r in enumerate(requested):
        require((sum(w[p] == r for w in low), sum(w[p] == r for w in high)) == (8, 12),
                "column margins")
        bounds = graph.interval({e: int(p in changed) for e, changed in edits.items()})
        require(bounds == [4, 4, 4*graph.count], "column exchange count")
    return low, high, graph


def event(x, y):
    """x and y tell whether each endpoint chose its optimal action, or None if invalid."""
    if x is None or y is None:
        return "missing"
    if x != y:
        return "same"
    return "gain" if x else "loss"


def profile(graph, low, high):
    """Rows denote words and columns denote contexts in a common order."""
    require(len(low) == len(high) == graph.n and len(low[0]) and
            all(len(row) == len(low[0]) and all(type(x) is bool or x is None for x in row)
                for row in low + high), "invalid action grid")
    n = graph.n * len(low[0])
    counts = {e: Counter(event(x, y) for x, y in zip(low[e[0]], high[e[1]], strict=True))
              for e in graph.multiplicity}
    weights = {name: {e: counter[name] for e, counter in counts.items()}
               for name in ("gain", "loss", "same", "missing")}
    weights["net"] = {e: row["gain"]-row["loss"] for e, row in counts.items()}
    results = {name: graph.interval(w) for name, w in weights.items()}
    require(sum(results[name][2] for name in ("gain", "loss", "same", "missing")) == n*graph.count,
            "pair denominator")
    # With complete actions the contribution of a pair is the number of correct
    # endpoints minus one. Each missing endpoint can add zero or one correct.
    primary = sum(row.count(True) for row in low + high)
    invalid = sum(row.count(None) for row in low + high)
    bounds = [primary-n, primary+invalid-n]
    a, b, _ = results["net"]
    require(bounds[0] <= a <= b <= bounds[1], "inconsistent net")
    results.update(n=n, primary=primary, net_bounds=bounds)
    return results, weights["gain"]


def observations(grid, ends, low, high):
    """The 128 exact repeats never enter the action grid."""
    by_word = {}
    for x, end in zip(grid.problems, ends, strict=True):
        if x.view != "balanced":
            continue
        r = tally.choice(x, end)
        require(x.active.requested == decode.CY_REQUEST and x.n in (4, 6)
                and x.target == (x.producer if x.n == 6 else 1-x.producer), "wrong target or request")
        key = (x.active.executed, x.context)
        require(key not in by_word, "duplicate cell")
        by_word[key] = r.match if r.value is not None else None
    require(set(by_word) == set(product(low + high, design.CONTEXTS)), "missing cycle cells")
    return tuple([[by_word[w, c] for c in design.CONTEXTS] for w in side] for side in (low, high))


def contrasts(graph, gains):
    return {i+"-"+j: graph.interval({e: gains[i][e]-gains[j][e] for e in graph.multiplicity})
            for i, j in combinations(KEYS, 2)}


def compare(result, data):
    # Canonical bytes distinguish integers, booleans and floating point values.
    require(archive.encode(result) == archive.encode(archive.loads(data)), "pairing product differs")


def verify(root=archive.ROOT, *, sealed=False):
    if sealed:
        archive.check_closed(root, WAVES)
    low, high, graph = construction()
    product = dict(words=len(low + high), edges=len(graph.multiplicity), matchings=graph.count, per_column=4)
    cases = decode.fixtures(root)
    plans, grids = {}, {}
    for k, wave in zip(KEYS, WAVES, strict=True):
        plans[k] = archive.plan(root, wave)
        old = archive.plan(root, "panel_" + k)
        grids[k] = design.balanced(root, plans[k], old, cases)
    require(len({p.summary()["input_multiset_sha256"] for p in plans.values()}) == 1,
            "profiles differ in their prompt sets")
    if not sealed:
        return product
    profiles, gains = {}, {}
    for k in KEYS:
        ends, receipt = archive.events(root, plans[k])
        require(receipt["starts_before_window"] == receipt["starts_at_or_after_cutoff"] == 0,
                "dispatch outside window")
        profiles[k], gains[k] = profile(graph, *observations(grids[k], ends, low, high))
    product.update(profiles=profiles, contrasts=contrasts(graph, gains))
    compare(product, (root / "balanced_history/pairing.json").read_bytes())
    return product
