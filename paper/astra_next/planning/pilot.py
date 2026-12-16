"""Read only a completed transfer.score.measures() summary supplied by the caller."""
from hashlib import sha256
import json
from math import fsum, isclose, isfinite, sqrt
from statistics import fmean


IDS = tuple(f"U{i:02d}" for i in range(1, 11))
# Click and Jinja share Pallets. Each of the remaining projects has its own owner.
ORGS = (("U02", "U06"),) + tuple((k,) for k in IDS if k not in ("U02", "U06"))
ENDPOINTS = ("preservation", "repair")


def _reachable():
    # Row a, column b denotes a tenths kept and b tenths repaired. Each delivery
    # may keep, repair or fail both. There are at most 100 repair tenths, so
    # each 128-bit row is wide enough for all intermediate outcomes.
    state = 1
    for w in (1, 4, 5, 6, 9)*4:
        state |= (state << (128*w)) | (state << (10-w))
    return state


RAW_SUPPORT = _reachable()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def _unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate JSON key")
    return data


def _number(x):
    return type(x) in (int, float) and isfinite(x)


def _matches(record, pair):
    for name, expected in zip((*ENDPOINTS, "success"), (*pair, fmean(pair)), strict=True):
        actual = record[name]
        require(_number(actual) and isclose(actual, expected, rel_tol=0, abs_tol=1e-10),
                f"inconsistent {name}")


def _pair(record, rows, masked):
    mass = 5 * rows
    require(all(type(record[k]) is int for k in ("rows", "working_mass", "faulty_mass")) and
            record["rows"] == rows and record["working_mass"] == record["faulty_mass"] == mass,
            "wrong assignment or probability mass denominator")
    amounts = (record["kept_mass"], record["repaired_mass"])
    require(all(type(a) is int and 0 <= a <= mass for a in amounts), "invalid endpoint mass")
    if masked:
        require(all(a % 5 == 0 for a in amounts) and sum(amounts) <= mass, "impossible masked outcome")
    else:
        require(sum(amounts) <= 7*rows, "raw success exceeds perfect information use")
        if rows == 20:
            require((RAW_SUPPORT >> (128*amounts[0]+amounts[1])) & 1,
                    "unattainable project masses for raw history")
    result = tuple(a / mass for a in amounts)
    _matches(record, result)
    return result


def _mean(points):
    return tuple(fmean(col) for col in zip(*points, strict=True))


def extract(data):
    """Enforce the frozen profile, complete roster and guarded joint endpoint."""
    require(data["blocks"] == 20 and set(data["by_profile"]) == {"t", "g"}, "unclosed pilot")
    for profile in data["by_profile"].values():
        for mode in ("pair", "one", "edit"):
            require(profile["usage"][mode]["rows"] == 720, "incomplete pilot wave")
    profile = data["by_profile"]["t"]
    usage = profile["usage"]["edit"]
    require(_number(usage["seconds"]) and usage["seconds"] > 0 and
            type(usage["generated_tokens"]) is int and 0 <= usage["generated_tokens"] <= 720*1152,
            "invalid edit usage")
    edit = profile["interfaces"]["edit"]
    parts = edit["by_project"]
    sens = edit["sensitivity"]
    require(set(parts) == set(sens["per_project"]) == set(IDS), "wrong pilot lineages")
    views = {}
    for view, n in (("raw", 20), ("masked", 4)):
        views[view] = {uid: _pair(parts[uid][view], n, view == "masked") for uid in IDS}
        total = edit["guarded"][view]
        _pair(total, 10*n, view == "masked")
        _matches(total, _mean(views[view].values()))
    points = {}
    for uid in IDS:
        points[uid] = tuple(round(x-y, 10) for x, y in zip(
            views["raw"][uid], views["masked"][uid], strict=True))
        _matches(sens["per_project"][uid], points[uid])
    _matches(edit["raw_minus_masked"], _mean(points.values()))
    _matches(sens["equal_organization"], _mean(_mean(points[k] for k in org) for org in ORGS))
    return points, {v: _mean(p.values()) for v, p in views.items()}, usage


def residuals(points, groups=ORGS):
    """Distribution for one project from a uniformly chosen new organization.

    Correct finite donor variance *between* group means only. Within-owner
    dispersion already enters the one-project draw with its population weight.
    """
    means = [_mean(points[k] for k in org) for org in groups]
    center = _mean(means)
    scale = sqrt(len(groups)/(len(groups)-1))
    atoms = []
    for org, mean in zip(groups, means, strict=True):
        for uid in org:
            xy = (scale*(m-c) + (v-m) for m, c, v in zip(mean, center, points[uid], strict=True))
            atoms.append((1/(len(groups)*len(org)), *xy))
    return atoms


def moments(atoms):
    """The input is a centered probability distribution of paired contrasts."""
    a = sqrt(fsum(p*x*x for p, x, y in atoms))
    b = sqrt(fsum(p*y*y for p, x, y in atoms))
    rho = fsum(p*x*y for p, x, y in atoms)/(a*b) if min(a, b) > 1e-12 else None
    return dict(sd=[a, b], correlation=None if rho is None else max(-1., min(1., rho)))


def describe(points):
    atoms = residuals(points)
    full = moments(atoms)
    project = moments(residuals(points, tuple((k,) for k in IDS)))
    leaves = {"/".join(org): moments(residuals(points, ORGS[:i]+ORGS[i+1:]))
              for i, org in enumerate(ORGS)}
    stress = [max(.25, 1.25*max(m["sd"][j] for m in (full, project, *leaves.values())))
              for j in range(2)]
    active = [sum(any(points[k][j] != 0 for k in org) for org in ORGS) for j in range(2)]
    flags = []
    if full["correlation"] is None:
        flags.append("At least one constant endpoint. Empirical resampling is disabled.")
    elif abs(full["correlation"]) >= .95:
        flags.append("Nearly singular paired contrasts.")
    if len(set(points.values())) < 4 or min(active) < 3:
        flags.append("Sparse support. A few donor organizations may determine the spread.")
    if any(min(leave["sd"][j] for leave in leaves.values()) < .5*full["sd"][j]
           for j in range(2) if full["sd"][j] > 1e-12):
        flags.append("Omitting one owner more than halves an endpoint SD.")
    return atoms, dict(lineages=10, organizations=9, distinct_pairs=len(set(points.values())),
                       active_organizations=active, one_per_organization=full,
                       project_weighted=project, omit_one_organization=leaves,
                       stress_sd=stress, warnings=flags)


def read_pilot(path):
    raw = path.read_bytes()
    try:
        points, levels, usage = extract(json.loads(raw, object_pairs_hook=_unique))
    except (KeyError, AttributeError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError(f"Expected a complete transfer/score.py results.json ({exc})") from exc
    atoms, summary = describe(points)
    if levels["masked"][0] > .95:
        summary["warnings"].append("A five-point gain requires a lower masked preservation baseline.")
    if levels["raw"][1] == levels["masked"][1] == 0:
        summary["warnings"].append("Neither pilot arm repairs a fault. Noninferiority alone has little value.")
    summary.update(sha256=sha256(raw).hexdigest(), profile="t", pilot_project_means=levels,
                   seconds_per_edit=usage["seconds"]/720, tokens_per_edit=usage["generated_tokens"]/720)
    return atoms, summary
