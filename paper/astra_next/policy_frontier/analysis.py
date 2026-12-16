"""Reveal joint test grades only for scoring and explicit upper bounds."""
from collections import Counter
from fractions import Fraction as F

from .policy import certified_cap, mass, release


GAINS = {"match": F(0), "plus_five": F(1, 20)}
TARGETS = {"match": None, "loss_below_five": F(1, 20), "loss_below_2_5": F(1, 40)}


def require(condition, msg):
    if not condition:
        raise ValueError(msg)


def boundary(values):
    """All deterministic oracle corners (working loss, faulty repair), in tenths."""
    result = [[0, 0]]
    for b in sorted(values, reverse=True):
        require(type(b) is int and 0 < b < 10, "impossible rate")
        c, g = result[-1]
        result.append([c + 10 - b, g + b])
    return result


def best(curve, cap):
    """Whole proposals and optional randomization at the final budget crossing."""
    require(type(cap) in (int, F) and cap >= 0, "invalid cap")
    for i, (c, g) in enumerate(curve[1:]):
        if c > cap:
            left, value = curve[i]
            return {"cost": left, "repair": value,
                    "lottery": str(value + F(cap - left, c - left) * (g - value))}
    c, g = curve[-1]
    return {"cost": c, "repair": g, "lottery": str(g)}


def check_boundary(values, curve):
    """Verify every integer cap by subset DP and every lottery edge by duality."""
    dp = [0] * (1 + sum(10 - b for b in values))
    for b in values:
        cost = 10 - b
        for k in range(len(dp) - 1, cost - 1, -1):
            dp[k] = max(dp[k], b + dp[k - cost])
    changed = [[k, g] for k, g in enumerate(dp) if k == 0 or g != dp[k - 1]]
    require(changed == curve, "integer optimum mismatch")
    for (l, v), (r, y) in zip(curve, curve[1:]):
        step, gain = r - l, y - v
        upper = sum(max(0, step * b - gain * (10 - b)) for b in values)
        require(step * v - gain * l == upper, "lottery support mismatch")


def validate(rows, grades):
    """S = installation, R = replacement, F = neither, after guarded fallback."""
    m = mass(rows)
    require(set(grades) == {x.key for x in rows}, "missing or extra grade")
    for x in rows:
        g = grades[x.key]
        require(g in ("S", "R", "F"), "bad joint class")
        require(g == "S" or x.changed, "non-change lost installation")
        require(g != "S" or not x.harm, "working despite visible violation")
        require(g != "R" or x.eligible, "successful repair vetoed")
    return dict(n=len(rows), mass=m,
                cost=sum(x.cost for x in rows if grades[x.key] != "S"),
                repair=sum(x.b for x in rows if grades[x.key] == "R"),
                visible_harm=sum(x.cost for x in rows if x.harm),
                eligible_cost=sum(x.cost for x in rows if x.eligible))


def score_release(rows, grades, keys):
    """Score the public prefix and all reorderings within the boundary tie."""
    chosen = set(keys)
    taken, count, repaired = Counter(), Counter(), Counter()
    cost = gain = 0
    for x in rows:
        if x.eligible:
            count[x.b] += 1
            repaired[x.b] += int(grades[x.key] == "R")
        if x.key in chosen:
            require(x.eligible and grades[x.key] != "S", "unsafe cost accounting")
            taken[x.b] += 1
            cost += x.cost
            gain += x.b * (grades[x.key] == "R")
    require(len(chosen) == len(keys) == sum(taken.values()), "missing decision")
    low = sum(b * max(0, taken[b] + repaired[b] - n) for b, n in count.items())
    high = sum(b * min(taken[b], repaired[b]) for b in count)
    mean = sum((F(b * taken[b] * repaired[b], n) for b, n in count.items()), F(0))
    require(low <= gain <= high and low <= mean <= high, "tie range")
    return dict(releases=len(keys), cost=cost, repair=gain, min_tie=low,
                max_tie=high, mean_tie=str(mean))


def minimum_new(working, unavailable, cap, reaches):
    """Fewest additional assignments that would need a successful alternative."""
    ranked = sorted(unavailable, reverse=True)
    def feasible(n):
        return reaches(best(boundary([*working, *ranked[:n]]), cap)["repair"])
    if not feasible(len(ranked)):
        return None
    left, right = 0, len(ranked)
    while left < right:
        mid = (left + right) // 2
        if feasible(mid):
            right = mid
        else:
            left = mid + 1
    return left


def target_report(values, oracle, mask_repair, cap, total):
    required = {}
    nonrepair = list((Counter(values["all"]) - Counter(values["actual"])).elements())
    for name, slack in TARGETS.items():
        def reaches(n):
            return n >= mask_repair if slack is None else n > mask_repair - total * slack
        need = minimum_new(values["actual"], nonrepair, cap, reaches)
        upper = {kind: reaches(point["repair"]) for kind, point in oracle.items()}
        require(upper["actual"] == (need == 0) and upper["all"] == (need is not None),
                "new alternatives mismatch")
        required[name] = dict(whole=upper, veto_lottery_meets=reaches(F(oracle["actual"]["lottery"])),
                              minimum_new=need)
    return required


def release_plan(rows, masked):
    """Materialize all deployable choices without passing any evaluation data."""
    m = mass(rows)
    plans = {}
    for key, gain in GAINS.items():
        cap = certified_cap(masked, m, gain)
        plans[key] = (cap, release(rows, cap))
    return plans


def compare(rows, masked, grades, mask_grades, plans):
    """Compare the release controller against the fixed-file ceiling and relaxations."""
    require(plans == release_plan(rows, masked), "changed public release")
    raw = validate(rows, grades)
    ref = validate(masked, mask_grades)
    m = raw["mass"]
    scale = F(m, ref["mass"])
    base_cost = ref["cost"] * scale
    mask_repair = ref["repair"] * scale
    values = {
        "all": [x.b for x in rows],
        "changed": [x.b for x in rows if x.changed],
        "eligible": [x.b for x in rows if x.eligible],
        "actual": [x.b for x in rows if grades[x.key] == "R"],
    }
    curves = {name: boundary(v) for name, v in values.items()}
    for name, v in values.items():
        check_boundary(v, curves[name])
    require(curves["actual"][-1][1] == raw["repair"], "maximum repair")
    require(curves["eligible"][-1][0] == raw["eligible_cost"], "eligible ledger")
    counts = {str(b): {name: v.count(b) for name, v in values.items()}
              for b in sorted(set(values["all"]), reverse=True)}
    comparisons = {}
    for key, gain in GAINS.items():
        public_cap, keys = plans[key]
        cap = base_cost - gain * m
        require(public_cap <= cap, "incorrect bound on reference")
        result = score_release(rows, grades, keys)
        require(result["cost"] <= max(0, public_cap), "loss budget")
        fill = best(curves["eligible"], max(0, public_cap))
        require(result["cost"] == fill["cost"], "wrong prefix")
        result.update(cap=str(public_cap), certified=public_cap >= 0,
                      meets_gain=result["cost"] <= cap,
                      preservation=str(1 - F(result["cost"], m)), repair_rate=str(F(result["repair"], m)),
                      delta_preservation=str((base_cost - result["cost"]) / m),
                      delta_repair=str((result["repair"] - mask_repair) / m))
        row = dict(cap=str(cap), public=result, feasible_floor=cap >= 0)
        if cap >= 0:
            oracle = {k: best(c, cap) for k, c in curves.items()}
            limited = best(curves["actual"], max(0, public_cap))
            ladder = [oracle[k]["repair"] for k in ("all", "changed", "eligible", "actual")]
            ladder.extend([limited["repair"], result["repair"]])
            gaps = [x-y for x, y in zip(ladder, ladder[1:])]
            require(min(gaps) >= 0, "non-nested bounds")
            row.update(oracle=oracle, actual_at_visible_cap=limited,
                       lost=dict(zip(("outside_change", "failed_screen", "other_failures",
                                      "budget_uncertainty", "release_order"), gaps, strict=True)),
                       targets=target_report(values, oracle, mask_repair, cap, m))
        comparisons[key] = row
    return dict(delivery=raw, masked=ref, available=counts, frontier=curves["actual"],
                comparisons=comparisons)
