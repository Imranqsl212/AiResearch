"""Read the verified transfer summary only. No access to responses or grading."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
import json

from ..planning.pilot import IDS, ORGS, ENDPOINTS, extract, _unique
from .tv import crossing, extreme, frontier, mean, meet, miss, pair, upper

P = F(1, 20)
MARGINS = (F(1, 20), F(1, 40))
N = len(IDS)
EQUAL = (F(1, N),) * N
OWNERS = tuple(next(F(1, len(ORGS)*len(g)) for g in ORGS if uid in g) for uid in IDS)


def boundary(cut):
    return None if cut is None else cut._asdict()


def axis_report(scores, targets):
    negative = [-x for x in scores]
    signs = [("<0", False, F(0), True), ("=0", sum(scores) <= 0, F(0), False),
             (">0", True, F(0), True)]
    return dict(lower=[-x for x in upper(negative)], upper=upper(scores),
                reversals={op: boundary(crossing(scores if above else negative,
                                                 limit if above else -limit, strict))
                           for op, above, limit, strict in signs + targets})


def describe(parts):
    # After consistency checks, recover fractions directly from integer masses.
    levels = {v: [(F(parts[uid][v]["kept_mass"], mass), F(parts[uid][v]["repaired_mass"], mass))
                  for uid in IDS] for v, mass in (("raw", 100), ("masked", 20))}
    points = [(p-q, r-s) for (p, r), (q, s) in zip(*levels.values(), strict=True)]

    def row(weights):
        p, r = pair(points, weights)
        return dict(weights=weights, tv=sum(abs(w-EQUAL[0]) for w in weights)/2,
                    preservation=p, repair=r,
                    absolute_repair={v: mean([x[1] for x in rows], weights)
                                     for v, rows in levels.items()},
                    meets={str(m): p >= P and r > -m for m in MARGINS})

    def joint(margin, desired):
        if desired:
            cut = meet(points, P, -margin)
            def solve(radius):
                return frontier(points, radius, P)
        else:
            cut, axis = miss(points, P, -margin)
            def solve(radius):
                return extreme([-x[axis] for x in points], radius)
        if cut is None:
            return None
        result = dict(**boundary(cut), boundary=row(solve(cut.radius)))
        if not cut.attained:
            # Interpolate toward this feasible point to approach the open boundary.
            result["toward"] = row(solve(F(N-1, N)))
        return result

    drops = {ids: row(tuple(F(0) if uid in ids else F(1, N-2) for uid in IDS))
             for ids in combinations(IDS, 2)}
    worst = {}
    for name in ENDPOINTS:
        ids = min(drops, key=lambda k: drops[k][name])
        ties = sum(d[name] == drops[ids][name] for d in drops.values())
        worst[name] = dict(omitted=ids, tied_pairs=ties, **drops[ids])
    counts = {str(m): sum(d["meets"][str(m)] for d in drops.values()) for m in MARGINS}
    p, r = zip(*points, strict=True)
    return dict(projects=dict(zip(IDS, points, strict=True)), equal_projects=row(EQUAL),
                equal_owners=row(OWNERS), drop_two=dict(pairs=len(drops), passing=counts, worst=worst),
                preservation=axis_report(p, [(">=1/20", True, P, False), ("<1/20", False, P, True)]),
                repair=axis_report(r, [(op + str(-m), above, -m, above)
                                      for m in MARGINS for op, above in ((">", True), ("<=", False))]),
                joint={str(m): dict(meet=joint(m, True), miss=joint(m, False)) for m in MARGINS})


def report(raw):
    data = json.loads(raw, object_pairs_hook=_unique)
    profiles = data["by_profile"]
    # The planning reader validates both rosters but checks endpoint masses in
    # the primary slot only. Run the same checks with the alternate in that slot.
    extract(data)
    extract(dict(data, by_profile={"t": profiles["g"], "g": profiles["t"]}))
    return dict(input_sha256=sha256(raw).hexdigest(), weight_order=IDS,
                tv_knots=[F(k, N) for k in range(N)],
                profiles={k: describe(profiles[k]["interfaces"]["edit"]["by_project"])
                          for k in ("t", "g")})


def markdown(data):
    def pct(x):
        return f"{100*float(x):.2f}"

    def cut(c):
        if c is None:
            return "never"
        return ("≥ " if c["attained"] else "> ") + str(c["radius"])

    lines = ["# Raw minus Masked on guarded Edit", "",
             "Paired changes in percentage points. Repair levels are percentages.",
             "A pass requires Δ preservation ≥ 5 points and Δ repair strictly above the negative margin.",
             "TV budgets are exact fractions. A strict bound excludes equality.",
             "", "Input SHA-256 " + data["input_sha256"]]
    for key, name in (("t", "Qwen3 4B Instruct 2507 (primary)"), ("g", "Granite 4.0 Micro")):
        d = data["profiles"][key]
        drops = d["drop_two"]
        lines += ["", "## " + name, "",
                  "| Weights | TV | Δ preservation | Δ repair | Raw repair | Masked repair | 5 pp | 2.5 pp |",
                  "|---|---:|---:|---:|---:|---:|---|---|"]
        rows = [("Projects", d["equal_projects"]), ("Owners", d["equal_owners"])]
        for axis, w in drops["worst"].items():
            rows.append(("Lowest " + axis + " without " + ", ".join(w["omitted"]), w))
        for label, w in rows:
            cells = [label, str(w["tv"]), pct(w["preservation"]), pct(w["repair"]),
                     pct(w["absolute_repair"]["raw"]), pct(w["absolute_repair"]["masked"])]
            cells.extend("pass" if yes else "miss" for yes in w["meets"].values())
            lines.append("| " + " | ".join(cells) + " |")
        lines += ["", "| Repair loss margin | TV to meet both | TV to miss either | Passing omissions / 45 |",
                  "|---|---|---|---:|"]
        for m, events in d["joint"].items():
            lines.append(f"| {pct(F(m))} pp | {cut(events['meet'])} | {cut(events['miss'])} | {drops['passing'][m]} |")
        lines += ["", "| TV | Δ preservation range | Δ repair range |", "|---:|---:|---:|"]
        for i, radius in enumerate(data["tv_knots"]):
            ranges = [pct(d[k]["lower"][i]) + " to " + pct(d[k]["upper"][i]) for k in ENDPOINTS]
            lines.append(f"| {radius} | {ranges[0]} | {ranges[1]} |")
        lines += ["", "Each endpoint can use a different mixture for its extremes.", "",
                  "| Single endpoint event (fractions) | TV required |", "|---|---|"]
        for axis in ENDPOINTS:
            for event, bound in d[axis]["reversals"].items():
                lines.append(f"| Δ {axis} `{event}` | {cut(bound)} |")
    return "\n".join(lines)
