"""Expected and realized binary Brier losses, retaining the forecast grid."""
from fractions import Fraction

from .cards import context, tenths
from .common import by, resources
from .receipts import require


def loss(f, p):
    """Integrate the loss of an A forecast over both requests, in tenths."""
    return Fraction(p * (10-f)**2 + (10-p) * f**2, 1000)


def benchmark(rows):
    probabilities = [tenths(r["meta"], "A") for r in rows if r["meta"]["view"] == "raw"]
    n = len(probabilities)
    floor = sum(loss(p, p) for p in probabilities) / n
    constant = sum(loss(5, p) for p in probabilities) / n
    non_ties = sum(p != 5 for p in probabilities)
    require((n, floor, constant, non_ties) == (200, Fraction(91, 500), Fraction(1, 4), 160),
            "forecast benchmark")
    return dict(n=n, optimal_brier=floor, half_brier=constant, non_ties=non_ties)


def _metrics(group, detail):
    # Triples contain grid position, conditional A mass in tenths and realized A indicator.
    n = len(group)
    valid = [(f, p, y) for f, p, y in group if f is not None]
    k = len(valid)
    total = sum((loss(f, p) for f, p, _ in valid), Fraction(0))
    result = dict(n=n, valid=k, invalid=n-k, expected=total / k if k else None,
                  invalid_as_one=(total + n-k) / n,
                  exact=sum(f == p for f, p, _ in valid),
                  non_ties=sum(p != 5 for _, p, _ in group),
                  valid_non_ties=sum(p != 5 for _, p, _ in valid),
                  correct_side=sum((f-5) * (p-5) > 0 for f, p, _ in valid),
                  realized=sum(loss(f, 10*y) for f, _, y in valid) / k if k else None)
    if detail and k:
        overall = Fraction(sum(p for _, p, _ in valid), 10*k)
        uncertainty = overall * (1-overall)
        resolution = reliability = Fraction(0)
        bins = {}
        for f, items in by(valid, lambda x: x[0]).items():
            size = len(items)
            mass = sum(p for _, p, _ in items)
            q, probability = Fraction(mass, 10*size), Fraction(f, 10)
            resolution += size * (q-overall)**2 / k
            reliability += size * (q-probability)**2 / k
            bins[str(f)] = dict(n=size, mean_forecast=probability, expected_A_tenths=mass,
                                realized_A=sum(y for _, _, y in items))
        require(uncertainty - resolution + reliability == result["expected"],
                "Brier decomposition")
        result.update(uncertainty=uncertainty, resolution=resolution, reliability=reliability,
                      bins=bins)
    return result


def _contrast(pairs, detail=False):
    raw = _metrics([a for a, _ in pairs], detail)
    count = _metrics([b for _, b in pairs], detail)
    changes = [loss(b, p) - loss(a, p) for (a, p, _), (b, _, _) in pairs
               if a is not None and b is not None]
    change = None
    if raw["valid"] and count["valid"]:
        change = count["expected"] - raw["expected"]
    return dict(raw=raw, count=count, count_minus_raw=change,
                worst_delta=count["invalid_as_one"] - raw["invalid_as_one"],
                paired_valid=len(changes), any_invalid=len(pairs)-len(changes),
                paired_delta=sum(changes)/len(changes) if changes else None,
                better=sum(d < 0 for d in changes), worse=sum(d > 0 for d in changes),
                unchanged=changes.count(0))


def summarize(choices, panel):
    indexed = by(choices, lambda c: context(c.meta))
    require(set(indexed) == set(panel), "forecast context roster")
    pairs = {}
    for key, group in indexed.items():
        views = {c.meta["view"]: c for c in group}
        require(set(views) == {"raw", "count"} and len(group) == 2, "forecast pair")
        flag = int(panel[key]["ask_reply"] == "Required mode: A")
        p = tenths(views["raw"].meta, "A")
        require(tenths(views["count"].meta, "A") == p, "forecast target mismatch")
        pairs[key] = [(int(views[name].value) if views[name].value is not None else None, p, flag)
                      for name in ("raw", "count")]
    result = _contrast(list(pairs.values()), True)
    for field, index in (("projects", 0), ("matches", 3)):
        result[field] = {str(tag): _contrast([pairs[k] for k in keys])
                         for tag, keys in by(pairs, lambda k: k[index]).items()}
    result["resources"] = {name: resources(group)
                           for name, group in by(choices, lambda c: c.meta["view"]).items()}
    return result
