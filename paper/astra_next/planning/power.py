"""Prospective paired-cluster simulations. No network, model, grader or live run access."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import atan, ceil, cos, exp, fsum, lgamma, log, log1p, pi, sin, sqrt
from pathlib import Path
import random

from .pilot import moments, read_pilot, require


SEED = 20261215
REPLICATES = 20_000
SIZES = (24, 36, 48, 72, 96, 120, 144, 192, 240, 288, 384, 480, 576, 768, 960)
ALPHA = .025
TARGET = .80
RATE = (.1, .4, .5, .6, .9)
# Preservation difference, repair difference, positive repair margin.
CASES = {
    "small": (.02, 0., .05),
    "target": (.05, 0., .05),
    "large": (.08, 0., .05),
    "repair_down": (.05, -.02, .05),
    "repair_up": (.05, .03, .05),
    "adverse_shift": (.03, -.02, .05),
    "strict": (.05, 0., .025),
    "strict_repair_down": (.05, -.02, .025),
    "null_preservation": (0., 0., .05),
    "null_repair": (.05, -.05, .05),
    "null_both": (0., -.05, .05),
    "strict_null_preservation": (0., 0., .025),
    "strict_null_repair": (.05, -.025, .025),
    "strict_null_both": (0., -.025, .025),
}
# Distinct gaps to each component threshold, shared across location shifts.
P_GAPS = sorted({p for p, r, margin in CASES.values()})
F_GAPS = sorted({r+margin for p, r, margin in CASES.values()})
INDEX = [(name, p, r+margin, 4+P_GAPS.index(p), 4+len(P_GAPS)+F_GAPS.index(r+margin))
         for name, (p, r, margin) in CASES.items()]
HOURS = (24, 72, 168)
SECONDS = (2 + 100/16, 4 + 300/12, 4 + 1152/12)


@lru_cache(None)
def critical(n):
    """Student .975 quantile by the cosine integral used in astra/design/power.py."""
    require(n >= 2, "too few independent units")
    df = n - 1
    k = df - 1
    norm = exp(lgamma((df+1)/2)-lgamma(df/2))/sqrt(pi)
    lo, hi = 0., 20.
    for _ in range(56):
        mid = (lo+hi)/2
        theta = atan(mid/sqrt(df))
        s, c = sin(theta), cos(theta)
        integral = s if k % 2 else theta
        for i in range(k % 2 + 2, k+1, 2):
            integral = (s*c**(i-1)+(i-1)*integral)/i
        if .5 + norm*integral < 1 - ALPHA:
            lo = mid
        else:
            hi = mid
    return hi


def signs(a, b, rho):
    """Bounded paired shocks with specified marginal SDs and correlation."""
    return [((1+rho*i*j)/4, i*a, j*b) for i in (-1, 1) for j in (-1, 1)]


def history_law(nested):
    """Exact centered contrasts when related raw histories trigger switches.

    Half the projects are susceptible. Only the two contexts with producer
    equal to start can change. A project shares a fair masked preference. A
    flip reverses that action at a rate. One masked call covers all five rates.
    """
    choices = Counter()
    for bits in product((0, 1), repeat=2 if nested else 10):
        flips = [bit for bit in bits for _ in range(5)] if nested else bits
        p = sum(q*f for q, f in zip((1, 4, 5, 6, 9)*2, flips, strict=True))
        r = p-10*sum(flips)
        choices[p, r] += 1
        choices[-p, -r] += 1
    choices[0, 0] += choices.total()
    total = choices.total()
    return [(count/total, x/100, y/100) for (x, y), count in sorted(choices.items())]


def paired_mean(atoms, shared):
    """Two grids. Copy the whole first pair with probability shared, else redraw."""
    require(0 <= shared <= 1, "invalid shared fraction")
    out = []
    for i, (p, x, y) in enumerate(atoms):
        out.append((p*shared+(1-shared)*p*p, x, y))
        for q, u, v in atoms[:i]:
            out.append((2*(1-shared)*p*q, (x+u)/2, (y+v)/2))
    return out


def feasible(x, y):
    """Convex support of (raw - masked) endpoint pairs, including neither mode."""
    if x+y < -1-1e-10 or min(x, y) < -1-1e-10 or max(x, y) > 1+1e-10:
        return False
    # Each raw row can keep, repair or fail. The five rate knots are the
    # slopes where maximizing this linear functional changes the chosen action.
    for q in RATE:
        best = .4*fsum(max((1-q)*w, q*(1-w)) for w in RATE)
        if (1-q)*x+q*y > best+1e-10:
            return False
    return True


def validate(atoms):
    require(all(p >= 0 for p, x, y in atoms) and abs(fsum(p for p, x, y in atoms)-1) < 1e-10,
            "invalid cluster weights")
    require(abs(fsum(p*x for p, x, y in atoms)) < 1e-10 and
            abs(fsum(p*y for p, x, y in atoms)) < 1e-10, "uncentered shocks")
    return [name for name, (a, b, margin) in CASES.items()
            if any(not feasible(x+a, y+b) for p, x, y in atoms if p)]


def designs(pilot):
    base = signs(.15, .15, -.50)
    yield "low", signs(.10, .10, -.50), 1, 1, 0.
    yield "central", base, 1, 1, 0.
    yield "positive", signs(.15, .15, .50), 1, 1, 0.
    yield "high", signs(.25, .25, -.75), 1, 1, 0.
    yield "skew", [(.1, -.45, .05), (.1, .05, -.45), (.8, .05, .05)], 1, 1, 0.
    yield "rate_flips", history_law(False), 1, 1, 0.
    yield "nested_flips", history_law(True), 1, 1, 0.
    yield "two_layouts_25", base, 1, 2, .25
    yield "two_layouts_80", base, 1, 2, .80
    yield "two_projects_50", base, 2, 1, .50
    if pilot:
        atoms, info = pilot
        yield "pilot_stress", signs(*info["stress_sd"], -.75), 1, 1, 0.
        yield "pilot_centered", atoms, 1, 1, 0.


def mc(k, runs):
    """Binomial Monte Carlo precision conditional on this fixed simulation law."""
    p = k/runs
    z = 1.959963984540054
    den = 1 + z*z/runs
    center = (p + .5*z*z/runs)/den
    half = z*sqrt(p*(1-p)/runs + .25*z*z/runs**2)/den
    return dict(count=k, rate=p, mcse=sqrt(p*(1-p)/runs),
                wilson95=[max(0., center-half), min(1., center+half)])


def precision(widths, runs):
    if not widths:
        return dict(degenerate=runs, mean_pp=None, p90_pp=None, mcse_mean_pp=None)
    n = len(widths)
    mean = fsum(widths)/n
    se = sqrt(fsum((x-mean)**2 for x in widths)/(n*(n-1))) if n > 1 else None
    return dict(degenerate=runs-n, mean_pp=mean, p90_pp=sorted(widths)[ceil(.9*n)-1],
                mcse_mean_pp=se)


def _features(x, y):
    return (x, y, x*x, y*y, *(log1p(.5*(x+d)) for d in P_GAPS), *(log1p(.5*(y+d)) for d in F_GAPS))


def _record(totals, n, widths, counts):
    x, y, xx, yy = totals[:4]
    factor = critical(n)/sqrt(n*(n-1))
    hp = factor*sqrt(max(0., xx-x*x/n))
    hr = factor*sqrt(max(0., yy-y*y/n))
    # A constant sample can have a small positive residual sum of squares
    # after floating-point subtraction. Never use it for a rejection.
    vp = xx-x*x/n > 1e-10
    vr = yy-y*y/n > 1e-10
    if vp:
        widths[0].append(100*hp)
    if vr:
        widths[1].append(100*hr)
    xp, yr = x/n - hp, y/n - hr
    bound = log(1/ALPHA)
    for name, a, b, i, j in INDEX:
        row = counts[name]
        p = vp and xp+a > 1e-12
        r = vr and yr+b > 1e-12
        row[0] += p
        row[1] += r
        if p and r:
            row[2] += 1
            row[3] += (x/n+a >= .05-1e-12)
            row[4] += (xp+a > .05+1e-12)
            row[5] += min(totals[i], totals[j]) > bound


def simulate(atoms, seed, runs, sizes):
    """Use the same study prefixes for all effect shifts and sizes within a law."""
    require(runs >= 1 and tuple(sorted(set(sizes))) == sizes and min(sizes) >= 2, "invalid grid")
    require(not validate(atoms), "impossible shift")
    rng = random.Random(seed)
    features = [_features(x, y) for p, x, y in atoms]
    weights = [p for p, x, y in atoms]
    counts = {n: {k: [0]*6 for k in CASES} for n in sizes}
    widths = {n: ([], []) for n in sizes}
    for _ in range(runs):
        draws = rng.choices(range(len(atoms)), weights, k=sizes[-1])
        start = 0
        totals = [0.]*len(features[0])
        for n in sizes:
            for idx, k in Counter(draws[start:n]).items():
                for j, val in enumerate(features[idx]):
                    totals[j] += k*val
            _record(totals, n, widths[n], counts[n])
            start = n
    result = {}
    for n in sizes:
        cases = {}
        for label, (p, r, joint, point, lower, guard) in counts[n].items():
            rec = dict(preservation=mc(p, runs), repair=mc(r, runs), joint=mc(joint, runs),
                       joint_point_5pp=mc(point, runs), joint_lower_5pp=mc(lower, runs))
            rec["joint_with_product_guard"] = mc(guard, runs)
            cases[label] = rec
        result[str(n)] = dict(halfwidth=[precision(w, runs) for w in widths[n]], cases=cases)
    return result


def budget(groups, projects, layouts, pilot):
    lineages = groups*projects
    grids = lineages*layouts
    calls = grids*24
    row = dict(organizations=groups, lineages=lineages, paired_grids=grids, edit_calls=calls,
               max_generated_tokens=1152*calls, serial_hours=[calls*s/3600 for s in SECONDS],
               full_two_profile_calls=432*grids, full_two_profile_max_generated=175104*grids)
    if pilot:
        row.update(pilot_projected_hours=pilot["seconds_per_edit"]*calls/3600,
                   pilot_projected_tokens=round(pilot["tokens_per_edit"]*calls))
    return row


def report(pilot=None, runs=REPLICATES, sizes=SIZES):
    summary = pilot[1] if pilot else None
    results = {}
    costs = {}
    for name, atoms, projects, layouts, share in designs(pilot):
        cost_key = f"{projects}x{layouts}"
        if cost_key not in costs:
            costs[cost_key] = {str(n): budget(n, projects, layouts, summary) for n in sizes}
        seed = int.from_bytes(sha256(f"{SEED}/{name}".encode()).digest()[:8], "big")
        invalid = validate(atoms)
        groups = paired_mean(atoms, share) if share else atoms
        rec = dict(seed=seed, projects_per_organization=projects, layouts_per_project=layouts,
                   shared_fraction=share, cost_key=cost_key, grid=moments(atoms),
                   organization=moments(groups), grid_law=atoms)
        results[name] = rec
        if rec["grid"]["correlation"] is None:
            rec["unavailable"] = "Degenerate endpoint"
        elif invalid:
            rec["unavailable"] = "Infeasible contrasts for " + ", ".join(invalid)
        else:
            rec["sizes"] = simulate(groups, seed, runs, sizes)
    return dict(seed=SEED, replicates=runs, independent_organizations=sizes, alpha=ALPHA,
                target_joint_power=TARGET,
                case_order=["preservation", "repair", "repair_margin"], cases=CASES,
                pilot=summary, resources=dict(serial_seconds_per_edit=SECONDS, hours=HOURS, grids=costs),
                simulations=results)


def rounded(obj):
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [rounded(v) for v in obj]
    return round(obj, 9) if isinstance(obj, float) else obj


def main():
    from .tables import markdown
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pilot", type=Path, help="sealed transfer/score.py results.json only")
    parser.add_argument("--json", type=Path, help="write a new full JSON report")
    parser.add_argument("--markdown", type=Path, help="write a new compact report instead of stdout")
    parser.add_argument("--check", action="store_true", help="verify the synthetic reference")
    args = parser.parse_args()
    if args.check and (args.pilot or args.json or args.markdown):
        parser.error("--check is a standalone synthetic replay")
    outputs = [p.resolve() for p in (args.json, args.markdown) if p]
    if len(set(outputs)) != len(outputs) or any(p.exists() for p in outputs):
        parser.error("provide distinct new output paths")
    try:
        pilot = read_pilot(args.pilot) if args.pilot else None
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    result = rounded(report(pilot))
    payload = json.dumps(result, sort_keys=True, allow_nan=False, indent=2)+"\n"
    table = markdown(result, sha256(payload.encode()).hexdigest())
    if args.check:
        require(Path(__file__).with_name("synthetic.md").read_text() == table, "reference differs")
        print("Synthetic simulation and JSON digest verified.")
        return
    for path, content in ((args.json, payload), (args.markdown, table)):
        if path:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("x", encoding="utf-8") as out:
                out.write(content)
    if not args.markdown:
        print(table, end="")


if __name__ == "__main__":
    main()
