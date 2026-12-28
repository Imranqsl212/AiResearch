"""Retrospective sensitivity to heterogeneous reliability, from archived XQ6EU calls.

Never changes a prompt or answer. x denotes running the requested setting in
the low regime and failing to run it in the high regime. Both default to 1/10.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import argparse
import json
import sys

ARTICLE = Path(__file__).resolve().parents[1] / "paper/xq6eu_tse"
B = (0, 1)
PROFILES = ("olmo", "rnj", "gemma")
PROJECTS = tuple(f"P{i:02}" for i in range(1, 31))
ACTIONS = ("hidden", "stated", "posterior", "smaller", "larger")
PAIRS = (("hidden", "stated"), ("stated", "posterior"), ("smaller", "larger"))
HALF, BASE = Q(1, 2), Q(1, 10)
MAX = HALF - BASE
RADII = (Q(0), Q(1, 20), BASE, Q(1, 5), MAX)


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def scalar(x, upper):
    require(type(x) in (int, Q) and 0 <= x <= upper, "invalid rational probability")


@dataclass(frozen=True)
class Row:
    project: str
    shared: bool
    distance: Q
    alignment: tuple  # by regime, then policy, nominal modal match coded -1 or +1

    def __post_init__(self):
        require(type(self.project) is str and self.project and type(self.shared) is bool,
                "project key or observation class")
        scalar(self.distance, 1)
        require(len(self.alignment) == 2 and all(
            len(row) == len(ACTIONS) and all(type(b) in (int, Q) and abs(b) <= 1
                                             and (not self.shared or b == 0) for b in row)
            for row in self.alignment), "invalid alignment")
        require(self.alignment[0][0] == -self.alignment[1][0], "hidden choices depend on regime")
        require(all(a[2]*2 == a[3]+a[4] for a in self.alignment), "order mixture")

    def risk(self, policy, low=BASE, high_error=BASE):
        x = low, high_error
        for e in x:
            scalar(e, 1)
        i = ACTIONS.index(policy)
        return self.distance*(HALF - sum((HALF-x[r])*self.alignment[r][i] for r in B)/2)

    def coefficients(self, pair):
        """Gain is the dot product with (0.5 - low, 0.5 - high_error)."""
        left, right = map(ACTIONS.index, pair)
        return tuple(self.distance*(row[right]-row[left])*HALF for row in self.alignment)

    def optimal(self, low=BASE, high_error=BASE):
        """Best hidden, best informed. The rule knows the actual error law."""
        for e in (low, high_error):
            scalar(e, HALF)
        d = self.distance
        if self.shared:
            return d*HALF, d*HALF
        return d*(1-abs(low-high_error))*HALF, d*(low+high_error)*HALF


def read_row(pid, calls, lanes):
    require(set(lanes) == set(PROFILES) and len(calls) == 10 and
            all(len(call) == 2 for call in calls), "trace or profiles")
    d = Q(sum(a != b for a,b in calls[2:]), 8)
    shared = calls[0][0] == calls[0][1]
    used = {}
    result = []
    for r, rate in enumerate((1, 9)):
        totals = [0]*len(ACTIONS)
        for m, flip, menu, o in product(PROFILES, B, B, B):
            obs = 2 if shared else o

            def lookup(arm, level=-1, order=-1):
                key = pid, arm, flip, menu, obs, level, order, -1
                require(key in lanes[m], "missing response")
                z, uid = lanes[m][key]
                require(type(uid) is int and uid > 0 and used.setdefault((m, uid), key) == key,
                        "terminal identity mismatch")
                require(type(z) is int and z in B, "not a valid choice")
                return z

            h = lookup("hidden")
            s = lookup("stated", rate)
            p = tuple(lookup("posterior", rate, k) for k in B)
            mode = o if r else 1-o
            for coin in B:
                choices = h, s, p[coin], p[coin if shared else 1-mode], p[coin if shared else mode]
                for i, choice in enumerate(choices):
                    totals[i] += 1 if choice == mode else -1
        # Even for a shared display both possible generators were counted.
        result.append(tuple(Q(value, 3*2**4) for value in totals))
    require(len(used) == (84 if shared else 168), "project schedule size")
    return Row(pid, shared, d, tuple(result))


def archive():
    sys.path.insert(0, str(ARTICLE))
    try:
        from check_display import evidence
    finally:
        sys.path.pop(0)
    calls, lanes = evidence()
    require(set(calls) == set(PROJECTS), "project roster")
    main = {m: lanes["main",m] for m in PROFILES}
    rows = tuple(read_row(pid, calls[pid], main) for pid in PROJECTS)
    require(sum(84 if r.shared else 168 for r in rows) == 4788, "inference count")
    return rows


def partition(labels, stratify):
    require(labels and all(type(x) is bool for x in labels)
            and type(stratify) is bool, "bad groups")
    if not stratify:
        return (tuple(range(len(labels))),)
    return tuple(tuple(i for i, x in enumerate(labels) if x == v) for v in sorted(set(labels)))


def box(e):
    scalar(e, MAX)
    return max(BASE - e, Q(0)), BASE + e


def allocation(scores, e):
    """Maximize score-weighted x with a prescribed mean within one block."""
    lower, upper = box(e)
    require(scores and all(type(v) in (int, Q) for v in scores), "invalid scores")
    xs = [lower]*len(scores)
    mass = len(scores)*(BASE-lower)
    for i in sorted(range(len(xs)), key=scores.__getitem__, reverse=True):
        move = min(mass, upper-lower)
        xs[i] += move
        mass -= move
    require(mass == 0, "infeasible mean")
    return tuple(xs)


def evaluate(coeffs, xs):
    return sum(a*(HALF-x) + b*(HALF-y)
               for (a,b),(x,y) in zip(coeffs,xs,strict=True))/len(coeffs)


def endpoint(coeffs, groups, coupled, e, direction):
    """Direction +1 obtains the upper endpoint. Return an attaining channel."""
    require(type(direction) is int and direction in (-1, 1) and type(coupled) is bool,
            "invalid direction or coupling")
    require(coeffs and all(len(row) == 2 and all(type(a) in (int, Q) for a in row)
                           for row in coeffs) and
            sorted(i for group in groups for i in group) == list(range(len(coeffs))),
            "population mismatch")
    xs = [[None, None] for _ in coeffs]
    for group in groups:
        for levels in ((B,) if coupled else ((0,), (1,))):
            scores = tuple(-direction*sum(coeffs[i][r] for r in levels) for i in group)
            for i,x in zip(group,allocation(scores,e),strict=True):
                for r in levels:
                    xs[i][r] = x
    return evaluate(coeffs,xs), tuple(map(tuple,xs))


def knots(groups):
    """Every change of slope for a box centered at 0.1 clipped at 0."""
    points = {Q(0), BASE, MAX}
    for group in groups:
        for k in range(1, len(group)):
            e = BASE*(Q(len(group), k)-1)
            if BASE < e < MAX:
                points.add(e)
    return sorted(points)


def crossing(coeffs, groups, coupled):
    """First radius permitting zero. A tie at the last point need not permit reversal."""
    start = evaluate(coeffs, [(BASE, BASE)]*len(coeffs))
    previous = Q(0)
    if start == 0:
        return previous
    direction = -1 if start > 0 else 1
    gap = abs(start)
    for e in knots(groups)[1:]:
        value, _ = endpoint(coeffs, groups, coupled, e, direction)
        next_gap = -direction*value
        require(next_gap <= gap, "non-monotone radius")
        if next_gap <= 0:
            return previous + (e-previous)*gap/(gap-next_gap)
        previous, gap = e, next_gap
    return None

def report(rows, witnesses=False):
    n = len(rows)
    require(n and len(set(r.project for r in rows)) == n, "empty or repeated project")
    data = dict(projects=[r.project for r in rows],
                policy_risks={a: sum(r.risk(a) for r in rows)/n for a in ACTIONS},
                optimal=[sum(r.optimal()[t] for r in rows)/n for t in B],
                comparisons={})
    for pair in PAIRS:
        coeffs = [r.coefficients(pair) for r in rows]
        slopes = tuple(sum(row[t] for row in coeffs)/n for t in B)
        base = data["policy_risks"][pair[0]] - data["policy_risks"][pair[1]]
        require(sum(slopes)*MAX == base, "contrast reconstruction")
        out = dict(original=base, common=slopes, project_coefficients=coeffs, bounds={})
        for stratify, coupled in product((False, True), repeat=2):
            groups = partition([r.shared for r in rows], stratify)
            threshold = crossing(coeffs, groups, coupled)
            mode = ("split" if stratify else "all") + ("_complement" if coupled else "_free")
            rec = dict(zero=threshold, limits={})
            for e in sorted(set(RADII) | ({threshold} if threshold is not None else set())):
                cell = {}
                for s, name in ((-1,"min"), (1,"max")):
                    v, xs = endpoint(coeffs, groups, coupled, e, s)
                    check_value = sum(r.risk(pair[0], *x)-r.risk(pair[1], *x)
                                      for r,x in zip(rows,xs,strict=True))/n
                    require(v == check_value, "witness risk mismatch")
                    cell[name] = v
                    if witnesses:
                        # Return both accuracies, not the internal error coordinate.
                        cell[name+"_q"] = [(x,1-y) for x,y in xs]
                if e == threshold:
                    require(0 in (cell["min"],cell["max"]), "bad crossing")
                rec["limits"][str(e)] = cell
            out["bounds"][mode] = rec
        data["comparisons"]["-".join(pair)] = out
    return data


def pp(q):
    return "none" if q is None else f"{float(100*q):.6f}"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--json", action="store_true", help="exact fractions and attaining channels")
    args = p.parse_args()
    result = report(archive(), witnesses=args.json)
    if args.json:
        print(json.dumps(result, default=str))
        return
    print("Post hoc fixed-decision stress test. Risks in %, gains and radii in pp.")
    print("Policy risks", {k: pp(v) for k,v in result["policy_risks"].items()})
    print("Ideal hidden and stated", *map(pp, result["optimal"]))
    print("Radii", *map(pp, RADII))
    for name, values in result["comparisons"].items():
        print(name, pp(values["original"]), "common coefficients", *values["common"])
        for mode, row in values["bounds"].items():
            cells = [row["limits"][str(e)] for e in RADII]
            intervals = ["[" + pp(c["min"]) + "," + pp(c["max"]) + "]" for c in cells]
            print(mode, "zero", pp(row["zero"]), row["zero"], *intervals)


if __name__ == "__main__":
    main()
