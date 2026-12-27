"""Retrospective directional-cost audit on stored XQ6EU decisions, with no writes.

Only the reader is shared with check_display. A second implementation in
test_xq6eu_costs recomputes the same quantities from separate archived tables.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

ARTICLE = Path(__file__).resolve().parents[1] / "paper/xq6eu_tse"
BITS = (0, 1)
CAPS = (1, 2, 5, 9, None)
KEYS = ("hidden_minus_stated", "stated_minus_posterior", "disagree_minus_probability")
PIDS = tuple(f"P{x:02}" for x in range(1, 31))
PROFILES = ("olmo", "rnj", "gemma")


def require(ok, label):
    if not ok:
        raise ValueError(label)


@dataclass(frozen=True)
class Stratum:
    changes: tuple  # For each contrast, two joint mismatch differences by true request.
    accepted: F     # Common coverage of the matched rules, prior to pooling.


def stratum(pid, calls, lane):
    """Forward replay with one unit for every equiprobable ticket and layout."""
    require(len(calls) == 10 and all(len(pair) == 2 for pair in calls), "typed outcomes")
    n = 0
    gains = [Counter() for _ in KEYS]
    passing = Counter()
    distinct = calls[0][0] != calls[0][1]
    positions = {}

    for flip, menu, coin, rate, truth, draw in product(BITS, BITS, BITS, (1, 9), BITS, range(10)):
        produced = truth if draw < rate else 1 - truth
        obs = produced if distinct else 2

        def choose(arm, r=-1, order=-1):
            k = pid, arm, flip, menu, obs, r, order, -1
            require(k in lane, "incomplete decision set")
            file, uid = lane[k]
            require(type(file) is int and file in BITS, "invalid decision")
            require(type(uid) is int and uid > 0 and positions.setdefault(uid, k) == k,
                    "duplicate or absent decision ID")
            return file

        h = choose("hidden")
        s = choose("stated", rate)
        p = choose("posterior", rate, coin)
        other = choose("posterior", rate, 1 - coin)
        errors = [sum(row[t] != row[truth] for row in calls[2:]) for t in BITS]
        gains[0][truth] += errors[h] - errors[s]
        gains[1][truth] += errors[s] - errors[p]
        n += 1
        if calls[1][p] == calls[1][truth]:
            # Priority is entirely observable. Outcomes are used for scoring only.
            prob = (rate if p == obs else 10 - rate) if distinct else 5
            passing[prob, p != other, truth, errors[p]] += 1

    require(n == 320 and len(positions) == (56 if distinct else 28), "stratum size")
    tiers = Counter()
    referred = 0
    for (prob, switch, _, _), count in passing.items():
        tiers[prob] += count
        referred += count * switch

    # Set aside the same mass, uniformly within the threshold tier.
    left = referred
    reject = {}
    for prob in sorted(tiers):
        take = min(tiers[prob], left)
        reject[prob] = F(take, tiers[prob])
        left -= take
    require(left == 0, "unmatched referral volume")
    for (prob, switch, truth, loss), count in passing.items():
        gains[2][truth] += (reject[prob] - int(switch)) * loss * count
    return Stratum(tuple(tuple(F(pair[t], 8*n) for t in BITS) for pair in gains),
                   F(sum(passing.values()) - referred, n))


def replay():
    sys.path.insert(0, str(ARTICLE))
    try:
        from check_display import evidence
    finally:
        sys.path.pop(0)
    calls, lanes = evidence()
    require(set(calls) == set(PIDS), "panel")
    return {(pid, model): stratum(pid, calls[pid], lanes["main", model])
            for pid, model in product(PIDS, PROFILES)}


def aggregate(blocks):
    """Normalize once per contrast. Changing severity never changes coverage."""
    require(set(blocks) == set(product(PIDS, PROFILES)), "profile or project omitted")
    accepted = sum(b.accepted for b in blocks.values())
    require(accepted == len(blocks) * F(4969, 7200), "acceptance mass")
    tables = {}
    for i, label in enumerate(KEYS):
        scale = accepted if i == 2 else len(blocks)
        tables[label] = {pid: tuple(sum(blocks[pid, m].changes[i][t]
                                        for m in PROFILES)/scale for t in BITS)
                         for pid in PIDS}
        target = (F(-3, 400), F(1159, 28800), F(191, 5760) / F(4969, 7200))[i]
        require(sum(map(sum, tables[label].values())) == target, "equal costs: " + label)
    return tables


def radius(cap):
    """Infinite ratio means a closed limit, including a zero cost."""
    if cap is None:
        return F(1)
    require(type(cap) in (int, F) and cap >= 1, "cost ratio below one")
    return F(cap-1, cap+1)


def boundary(baseline, gradient):
    """No finite crossing, limit only and a finite ratio are distinct cases."""
    b = abs(baseline)
    if b == 0:
        return "1"
    if b > gradient:
        return "impossible"
    if b == gradient:
        return "limit"
    return str(F(gradient + b, gradient - b))


def audit(rows):
    require(rows and all(len(row) == 2 and all(type(x) in (int, F) for x in row)
                         for row in rows.values()), "exact directional data required")
    base = sum(map(sum, rows.values()), F())
    gradient = {p: x-y for p, (x,y) in rows.items()}
    ordered = sorted(rows, key=lambda p: (-abs(gradient[p]), p))
    cumulative = [F()]
    for p in ordered:
        cumulative.append(cumulative[-1] + abs(gradient[p]))
    signed = sum(gradient.values())
    data = dict(equal=str(base), common_slope=str(signed), free_slope=str(cumulative[-1]),
                common_zero=boundary(base, abs(signed)), free_zero=boundary(base, cumulative[-1]),
                endpoints={}, coordinates={p: list(map(str, rows[p])) for p in sorted(rows)})
    for cap in CAPS:
        a = radius(cap)
        first = next((i for i, s in enumerate(cumulative) if a*s >= abs(base)), None)
        # A certificate reaches zero. A last partially weighted project can hit equality.
        witness = {}
        left = abs(base)
        if first is not None:
            for p in ordered[:first]:
                offset = min(a, left/abs(gradient[p]))
                witness[p] = str(offset if base*gradient[p] < 0 else -offset)
                left -= offset*abs(gradient[p])
            require(base + sum(gradient[p]*F(s) for p,s in witness.items()) == 0,
                    "incorrect zero certificate")
        def endpoints(s):
            return [str(base-a*s), str(base+a*s)]
        data["endpoints"][str(cap or "limit")] = dict(
            common=endpoints(abs(signed)), free=endpoints(cumulative[-1]),
            minimum_projects=first, witness=witness if first is not None else None)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include exact witness coefficients")
    full = parser.parse_args().json
    results = {k:audit(rows) for k, rows in aggregate(replay()).items()}
    if full:
        print(json.dumps(dict(scope="retrospective, XQ6EU implemented profiles",
                              contrasts=results), sort_keys=True, indent=2))
        return
    print("Post hoc cost differences per 100 original or automatically accepted calls.")
    for name, data in results.items():
        print(name, "zero boundary, common and project-specific:",
              data["common_zero"], data["free_zero"])
        for cap, item in data["endpoints"].items():
            ends = [round(float(F(s)*100), 6) for k in ("common", "free") for s in item[k]]
            print(cap, *ends, "min projects", item["minimum_projects"])


if __name__ == "__main__":
    main()
