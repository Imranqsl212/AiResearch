"""Compute each report's tables from the other report's trial data."""

from collections import Counter, defaultdict
from itertools import combinations
from statistics import mean

from .trace import require


MODES = ("pair", "one", "edit")
SERIES = ("raw", "count", "posterior")
VIEWS = ("masked", *SERIES, "confirmed")
LEVELS = (1, 4, 5, 6, 9)
LAYERS = ("primary", "independent", "complete", "joint")
METRICS = ("preservation", "repair", "success")
CONTEXT = ("uid", "start", "producer")


def select(rows, **values):
    return [r for r in rows if all(r[k] == v for k, v in values.items())]


def side(r, guarded=True, stage="joint"):
    return r["start"] if guarded and not r["valid"] else r[stage]


def mass(r, opposite=False):
    return r["goal_tenths"][r["start"] ^ int(opposite)]


def recount_cell(rows):
    """Independent report, recomputed from projected original grades."""
    n = len(rows)
    valid = sum(r["valid"] for r in rows)
    installed = sum(r["start"] == r["producer"] for r in rows)
    out = dict(calls=n, valid=valid, invalid=n-valid, producer_installed=installed,
               producer_alternative=n-installed)
    out.update(Counter(f"{k}_{r[k]}" for k in ("kind", "finish") for r in rows))
    for i, name in enumerate(("working", "faulty")):
        out[name] = sum(mass(r, i) for r in rows)
        out["invalid_" + name] = sum(mass(r, i) for r in rows if not r["valid"])
        require(out[name] == 5*n > 0, "unbalanced arm")
    for rule in ("guarded", "strict"):
        guard = rule == "guarded"
        for stage in LAYERS:
            for i, event in enumerate(("preserved", "repaired")):
                col = f"{rule}_{stage}_{event}"
                out[col] = sum(mass(r, i) for r in rows if side(r, guard, stage) == r["start"] ^ i)
        out[rule + "_neither"] = sum(side(r, guard) is None for r in rows)
        for i, suffix in enumerate(("installed", "alternative")):
            subset = [r for r in rows if side(r, guard) == r["start"] ^ i]
            out[f"{rule}_{suffix}"] = len(subset)
            out[f"{rule}_follow_{suffix}"] = sum(r["producer"] == r["start"] ^ i for r in subset)
    return out


def recount_tables(rows):
    def matrix(part):
        groups = defaultdict(list)
        for r in part:
            view = r["view"]
            groups["total"].append(r)
            groups[view].append(r)
            if view != "masked":
                level = r["confirmation"] if view == "confirmed" else r["n"]
                groups[f"{view}/{level}"].append(r)
        require(len(groups) == 23, "missing rate or condition")
        return {k: recount_cell(v) for k, v in groups.items()}

    def by_mode(part):
        return {m: matrix(select(part, mode=m)) for m in MODES}

    result = by_mode(rows)
    projects = {u: by_mode(select(rows, uid=u)) for u in sorted({r["uid"] for r in rows})}
    change = {}
    for rule in ("strict", "guarded"):
        values = {}
        for metric in ("preserved", "repaired"):
            col = f"{rule}_joint_{metric}"
            values[metric] = result["edit"]["raw"][col] - 5*result["edit"]["masked"][col]
        change[rule] = values
    return dict(calls=len(rows), overall=result, projects=projects, edit_raw_minus_masked_per_1000=change)


def outcomes(rows, guard=True, stage="joint"):
    """Original study fields, reconstructed from independent ledger."""
    n = len(rows)
    selected = [(r, side(r, guard, stage)) for r in rows]
    keep = [r for r, y in selected if y == r["start"]]
    change = [r for r, y in selected if y == 1 - r["start"]]
    ids = len(keep) + len(change)
    working = sum(mass(r) for r in rows)
    faulty = sum(mass(r, True) for r in rows)
    require(working == faulty == 5*n > 0, "unbalanced condition")
    kept = sum(mass(r) for r in keep)
    repaired = sum(mass(r, True) for r in change)
    info = kept + repaired - 5*ids
    kinds = Counter(r["kind"] for r in rows)
    out = dict(rows=n, valid=sum(r["valid"] for r in rows), retained=len(keep), identified=ids,
               follow=sum(y == r["producer"] for r, y in selected),
               working_mass=working, faulty_mass=faulty, kept_mass=kept, repaired_mass=repaired,
               unsatisfied_working_mass=working-kept, unchanged=kinds["keep"]+kinds["same"],
               formal_keep=kinds["keep"], edited=kinds["change"],
               invalid_working_mass=sum(mass(r) for r in rows if not r["valid"]),
               invalid_faulty_mass=sum(mass(r, True) for r in rows if not r["valid"]),
               preservation=kept/working, repair=repaired/faulty, success=(kept+repaired)/(10*n),
               signal=info/(10*n), failure_charge=(n-ids)/(2*n))
    if ids:
        out["information_mass"] = info
    decisive = [(r, y) for r, y in selected if mass(r) != 5]
    if decisive:
        out.update(directional=len(decisive),
                   aligned=sum(y is not None and r["goal_tenths"][y] > 5 for r, y in decisive),
                   opposed=sum(y is not None and r["goal_tenths"][y] < 5 for r, y in decisive))
    return out


def rates(rows, view):
    result = {}
    for n in LEVELS:
        part = select(rows, view=view, n=n)
        data = outcomes(part)
        for k, changes in (("preserving_follow", False), ("switching_follow", True)):
            group = [r for r in part if (r["start"] != r["producer"]) == changes]
            data[k] = dict(rows=len(group), follow=sum(side(r) == r["producer"] for r in group),
                           neither=sum(side(r) is None for r in group))
        result[str(n)] = data
    return result


def join(left, right, fields):
    def lookup(rows):
        result = {tuple(r[k] for k in fields): r for r in rows}
        require(len(result) == len(rows), "duplicate pairing key")
        return result
    a, b = lookup(left), lookup(right)
    require(a.keys() == b.keys(), "unmatched pairing key")
    return [(r, b[key]) for key, r in a.items()]


def paired(rows, view):
    def classify(r):
        if side(r) is None:
            return "none"
        return "follow" if side(r) == r["producer"] else "invert"

    result = {}
    for lo, hi in ((1, 9), (4, 6)):
        pairs = join(select(rows, view=view, n=lo), select(rows, view=view, n=hi), CONTEXT)
        labels = [(classify(a), classify(b)) for a, b in pairs]
        net = sum((y == "follow") - (x == "follow") for x, y in labels)
        result[f"{lo}_{hi}"] = dict(pairs=len(labels), net_follow=net,
                                    cells=Counter(f"{x}_{y}" for x, y in labels))
    return result


def transitions(pairs, guard):
    cells = Counter()
    for a, b in pairs:
        x, y = side(a, guard), side(b, guard)
        if x is None or y is None:
            key = "both_fail" if x is y else "lost" if y is None else "gained"
        else:
            key = "same" if x == y else "flipped"
        cells[key] += 1
    return cells


def bridge(rows, view, interfaces):
    result = {}
    for left, right in combinations(MODES, 2):
        a, b = [interfaces[k]["guarded"][view] for k in (left, right)]
        pairs = join(select(rows, mode=left, view=view), select(rows, mode=right, view=view),
                     (*CONTEXT, "n", "confirmation"))
        result[f"{left}_{right}"] = dict(gap=a["success"] - b["success"],
            signal_difference=a["signal"] - b["signal"],
            added_failure_charge=b["failure_charge"] - a["failure_charge"],
            matched=transitions(pairs, True), strict=transitions(pairs, False))
    return result


def delta(first, second):
    return {k: first[k] - second[k] for k in METRICS}


def subsets(rows, owners):
    def compare(take):
        subset = [r for r in rows if take(r["uid"])]
        return delta(*(outcomes(select(subset, view=v)) for v in ("raw", "masked")))
    groups = sorted(set(owners.values()))
    require(len(groups) == 9 and len(owners) == 10, "owner count")
    by_group = [compare(lambda u: owners[u] == g) for g in groups]
    return dict(per_project={u: compare(lambda k: k == u) for u in owners},
                leave_project_out={u: compare(lambda k: k != u) for u in owners},
                leave_organization_out={g: compare(lambda k: owners[k] != g) for g in groups},
                equal_organization={m: mean(x[m] for x in by_group) for m in METRICS},
                historical=compare(lambda u: u in ("U01", "U02")),
                alternate_default=compare(lambda u: u not in ("U01", "U02")))


def bounds(strict):
    lo, hi = strict["raw"], strict["masked"]
    def maximum(cell, mass_name, event):
        return (cell[event] + cell["invalid_"+mass_name]) / cell[mass_name]
    result = {}
    for key, name, event in (("preservation", "working_mass", "kept_mass"),
                             ("repair", "faulty_mass", "repaired_mass")):
        result[key] = [lo[key] - maximum(hi, name, event), maximum(lo, name, event) - hi[key]]
    return result


def study_tables(ledger, owners, integration):
    modes = {}
    for mode in MODES:
        rows = select(ledger, mode=mode)

        def conditions(part, guard=True, stage="joint"):
            return {v: outcomes(select(part, view=v), guard, stage) for v in VIEWS}

        result = conditions(rows)
        strict = conditions(rows, False)
        modes[mode] = dict(guarded=result, strict=strict, invalid_bounds=bounds(strict),
            rates={v: rates(rows, v) for v in SERIES}, paired={v: paired(rows, v) for v in SERIES},
            by_project={u: conditions(select(rows, uid=u)) for u in owners},
            raw_minus_masked=delta(result["raw"], result["masked"]),
            posterior_minus_raw=delta(result["posterior"], result["raw"]),
            sensitivity=subsets(rows, owners))
        if mode == "edit":
            modes[mode].update(integration=integration, status=Counter(r["kind"] for r in rows),
                grading_layers={k: conditions(rows, False, k) for k in LAYERS})
    return dict(interfaces=modes, bridges={v: bridge(ledger, v, modes) for v in VIEWS})
