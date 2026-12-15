"""Separate delivered behavior frequencies from their alignment with history rates."""
import argparse
from itertools import product
import json
from pathlib import Path


RATES = (1, 4, 5, 6, 9)
MODES = ("pair", "one", "edit")
VIEWS = ("raw", "count", "posterior")
CONTEXTS = tuple(product((f"U{i:02d}" for i in range(1, 11)), range(2), range(2)))
ARMS = [(view, n, None) for view, n in product(VIEWS, RATES)] + [
    ("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
KEY = ("mode", "uid", "start", "producer", "view", "n", "confirmation")


def mass(p, r):
    return dict(preservation=p, repair=r, success=p + r)


def difference(a, b):
    return {key: a[key] - b[key] for key in a}


def counts(outputs):
    return {"S": outputs.count("S"), "D": outputs.count("D"), "neither": outputs.count("-")}


def masked_mass(masked):
    return mass(25 * masked.count("S"), 25 * masked.count("D"))


def compare(histories, masked):
    """Each string of five deliveries is ordered by increasing working-start mass."""
    if not masked or len(histories) != len(masked) or any(len(h) != 5 for h in histories):
        raise ValueError("need five histories and one Masked delivery per context")
    outputs = "".join(histories)
    if set(outputs + masked) - set("SD-"):
        raise ValueError("unknown behavior")
    baseline = masked_mass(masked)
    equal = mass(5 * outputs.count("S"), 5 * outputs.count("D"))
    observed = mass(sum(w for h in histories for w, y in zip(RATES, h) if y == "S"),
                    sum(10 - w for h in histories for w, y in zip(RATES, h) if y == "D"))

    # Top k centered weights. Put S last and D first to maximize both endpoints at once.
    def radius(label):
        return sum(sum(w - 5 for w in RATES[5 - h.count(label):]) for h in histories)

    span = mass(radius("S"), radius("D"))
    lower = difference(equal, span)
    upper = {k: equal[k] + span[k] for k in equal}

    def dominates(point):
        p, r = (point[k] - baseline[k] for k in ("preservation", "repair"))
        return dict(pareto=min(p, r) >= 0 and max(p, r) > 0, both_strict=min(p, r) > 0)

    return dict(delivered=counts(outputs), observed=observed, equal=equal, lower=lower, upper=upper,
                change=difference(observed, baseline), mix=difference(equal, baseline),
                alignment=difference(observed, equal),
                over_masked=dict(observed=dominates(observed), equal=dominates(equal),
                                 possible=dominates(upper), guaranteed=dominates(lower)))


def profile(rows):
    index = {tuple(g[k] for k in KEY): g for g in rows}
    expected = {(mode, *ctx, *arm) for mode, ctx, arm in product(MODES, CONTEXTS, ARMS)}
    if len(index) != len(rows) or index.keys() != expected:
        raise ValueError("expected the complete transfer roster exactly once")

    def delivery(mode, ctx, view, n=None):
        g = index[mode, *ctx, view, n, None]
        if type(g["valid"]) is not bool or g["joint"] not in (0, 1, None):
            raise ValueError("invalid grade")
        if not g["valid"]:
            return "S"
        if g["joint"] is None:
            return "-"
        return "S" if g["joint"] == g["start"] else "D"

    result = {}
    for mode in MODES:
        masked = "".join(delivery(mode, ctx, "masked") for ctx in CONTEXTS)
        result[mode] = dict(masked=dict(delivered=counts(masked), observed=masked_mass(masked)))
        for view in VIEWS:
            histories = ["".join(delivery(mode, ctx, view, w if ctx[1] == ctx[2] else 10 - w)
                                 for w in RATES) for ctx in CONTEXTS]
            result[mode][view] = compare(histories, masked)
    return result


def report(profiles):
    if set(profiles) != {"t", "g"}:
        raise ValueError("both transfer profiles required")
    return dict(contexts=40, denominators=mass(1000, 1000),
                profiles={p: profile(rows) for p, rows in profiles.items()})


def sealed_report():
    from ..record import RUNS
    if not all((RUNS / f"transfer_{p}" / "seal.json").is_file() for p in ("t", "g")):
        raise ValueError("both transfer seals required")
    from ..transfer.score import aggregate, score_all, select, verify_times
    if len(verify_times()) != 20:
        raise ValueError("incomplete rotation")
    profiles = score_all()["profiles"]
    result = report(profiles)
    for p, rows in profiles.items():
        for mode, view in product(MODES, ("masked", *VIEWS)):
            original = aggregate(select(rows, mode=mode, view=view))
            scale = 5 if view == "masked" else 1
            expected = mass(scale * original["kept_mass"], scale * original["repaired_mass"])
            if result["profiles"][p][mode][view]["observed"] != expected:
                raise ValueError("guarded joint masses disagree with transfer replay")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", action="store_true", required=True, help="replay both sealed profiles")
    parser.add_argument("--output", type=Path, help="new JSON file (default stdout)")
    args = parser.parse_args()
    data = json.dumps(sealed_report(), indent=2, sort_keys=True)
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            print(data, file=stream)
    else:
        print(data)


if __name__ == "__main__":
    main()
