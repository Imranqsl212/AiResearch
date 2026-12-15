"""Exact paired owner resampling for the sealed independent transfer ledger."""

import argparse
from collections import Counter
from fractions import Fraction
import gzip
from itertools import product
import json
from operator import add
from pathlib import Path


PROJECTS = tuple(f"U{i:02}" for i in range(1, 11))
PAIR = ("U02", "U06")
OWNERS = (PAIR,) + tuple((u,) for u in PROJECTS if u not in PAIR)
RATES = (1, 4, 5, 6, 9)


def changes(rows):
    """Each vector holds (t preservation, t repair, g preservation, g repair)."""
    arms = [(view, n, None) for view in ("raw", "count", "posterior") for n in RATES]
    arms += [("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
    pending = set(product("tg", PROJECTS, range(2), range(2), ("pair", "one", "edit"), arms))
    seen = set()
    vectors = {u: [0] * 4 for u in PROJECTS}
    for r in rows:
        profile, uid, s, p = r["profile"], r["uid"], r["start"], r["producer"]
        view, n, reply = r["view"], r["n"], r["confirmation"]
        key = profile, uid, s, p, r["mode"], (view, n, reply)
        if (key not in pending or r["trial_id"] in seen or
                any(type(a) is not int for a in (s, p, n, reply) if a is not None)):
            raise ValueError("unexpected or duplicate assignment")
        pending.remove(key)
        seen.add(r["trial_id"])
        if r["mode"] != "edit" or view not in ("raw", "masked"):
            continue

        # Reconstruct both masses from the design. Each endpoint has 100 tenths
        # per Raw project and 20 per Masked project, so these are integer pp.
        q = 5 if view == "masked" else n
        weights = [q, 10 - q] if p == 0 else [10 - q, q]
        if r["goal_tenths"] != weights:
            raise ValueError("inconsistent goal weights")
        side = r["guarded_joint"]
        if (type(r["valid"]) is not bool or
                (side is not None and (type(side) is not int or side not in (0, 1))) or
                side != (r["joint"] if r["valid"] else s)):
            raise ValueError("inconsistent guarded joint outcome")
        if side is not None:
            index = 2 * "tg".index(profile) + (side != s)
            vectors[uid][index] += weights[side] * (1 if view == "raw" else -5)
    if pending:
        raise ValueError("incomplete transfer ledger")
    return vectors


def resample(vectors, groups=OWNERS):
    """Convolve one uniform owner draw at a time, merging identical sums."""
    # A state stores project count, four project sums, four doubled owner sums.
    # The factor two keeps half-project averages exact in the integer DP.
    terms = []
    for group in groups:
        sums = tuple(map(sum, zip(*(vectors[u] for u in group), strict=True)))
        terms.append((len(group), *sums, *(2 * x // len(group) for x in sums)))
    full = tuple(map(sum, zip(*terms, strict=True)))
    states = Counter({(0,) * len(full): 1})
    for _ in groups:
        step = Counter()
        for state, count in states.items():
            for term in terms:
                step[tuple(map(add, state, term))] += count
        states = step
    if states.total() != len(groups) ** len(groups):
        raise ArithmeticError("lost ordered draws")
    return full, states


def quantile(hist, numerator, denominator):
    """Return the left inverse empirical CDF and mass through its closed edge."""
    target = hist.total() * numerator
    count = 0
    for value, frequency in sorted(hist.items()):
        count += frequency
        if count * denominator >= target:
            return value, count
    raise ValueError("empty distribution")


def summarize(full, states, offset, owners):
    def point(state):
        denom = 2 * len(OWNERS) if owners else state[0]
        return tuple(Fraction(state[i], denom) for i in (offset, offset + 1))

    a, b = point(full)
    xs, ys, deviations = Counter(), Counter(), Counter()
    passed = 0
    for state, count in states.items():
        x, y = point(state)
        xs[x] += count
        ys[y] += count
        deviations[max(abs(x - a), abs(y - b))] += count
        if x >= 5 and y > -5:
            passed += count
    radius, inside = quantile(deviations, 19, 20)
    return {
        "estimate": [str(a), str(b)],
        "marginal": [[str(quantile(h, p, 40)[0]) for p in (1, 39)] for h in (xs, ys)],
        "radius": str(radius), "inside": inside, "pass": passed, "total": states.total(),
    }


def report(vectors):
    full, states = resample(vectors)
    return {
        profile: {
            "project": summarize(full, states, i, False),
            "owner": summarize(full, states, i + 4, True),
        }
        for profile, i in (("t", 1), ("g", 3))
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sealed", action="store_true", required=True,
                        help="Read the independent ledger after both waves have sealed.")
    parser.parse_args()
    ledger = Path(__file__).resolve().parents[1] / "recount_transfer" / "ledger.jsonl.gz"
    with gzip.open(ledger, "rt", encoding="utf-8") as stream:
        vectors = changes(map(json.loads, stream))
    print(json.dumps(report(vectors), indent=2))


if __name__ == "__main__":
    main()
