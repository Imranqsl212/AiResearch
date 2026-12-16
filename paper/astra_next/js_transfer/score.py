"""Summarize complete adapter rosters from execution receipts alone."""
import argparse
from collections import Counter
import json

from ..js_grading.libraries import BY_CASE, PACKAGES
from ..record import ROOT, check, create, dump
from .grade import score_all
from .plan import MODES, N_RUN, PROFILES_USED, VIEWS, plan

CONDITIONS = (*VIEWS, "confirmed")
ENDPOINTS = ("preservation", "repair", "success")


def select(rows, **criteria):
    return [r for r in rows if all(r[k] == v for k, v in criteria.items())]


def weights(g):
    if g["view"] == "confirmed":
        w = 10 * int(g["confirmation"] == g["start"])
    else:
        w = g["n"] if g["producer"] == g["start"] else 10 - g["n"]
    return w, 10 - w


def effective(g, guard=True):
    if not g["valid"]:
        return g["start"] if guard else None
    return g["joint"]


def aggregate(rows, guard=True):
    tally = Counter()
    for g in rows:
        a, b = weights(g)
        s, p, y = g["start"], g["producer"], effective(g, guard)
        tally.update(dict(rows=1, working_mass=a, faulty_mass=b, kept_mass=a * (y == s),
                          repaired_mass=b * (y == 1 - s), retained=int(y == s), follow=int(y == p),
                          neither=int(y is None), failed_files=int(g["valid"] and y is None),
                          invalid=int(not g["valid"]), invalid_working_mass=a * (not g["valid"]),
                          invalid_faulty_mass=b * (not g["valid"]), formal_keep=int(g["kind"] == "keep"),
                          identical=int(g["kind"] == "same"), changed=int(g["kind"] == "change"),
                          length=int(g["finish"] == "length")))
    n = tally["rows"]
    check(n and tally["working_mass"] == tally["faulty_mass"] == 5 * n, "unbalanced JS sample")
    ok = tally["kept_mass"] + tally["repaired_mass"]
    wrong = 10 * (n - tally["neither"]) - ok
    check(wrong >= 0, "negative incorrect-mode mass")
    return dict(tally, preservation=tally["kept_mass"] / (5 * n), repair=tally["repaired_mass"] / (5 * n),
                success=ok / (10 * n), failure=(10 * n - ok) / (10 * n), wrong_mode=wrong / (10 * n),
                invalid_rate=tally["invalid"] / n, neither_rate=tally["neither"] / n)


def delta(a, b):
    return {k: a[k] - b[k] for k in ENDPOINTS}


def conditions(rows, guard=True):
    return {view: aggregate(select(rows, view=view), guard) for view in CONDITIONS}


def contrasts(rows, guard=True):
    data = {mode: conditions(select(rows, mode=mode), guard) for mode in MODES}
    return dict(posterior_minus_raw={m: delta(r["posterior"], r["raw"]) for m, r in data.items()},
                one_minus_edit={v: delta(data["one"][v], data["edit"][v]) for v in CONDITIONS})


def paired(rows, field, left, right, *, guard=True):
    def index(value):
        part = select(rows, **{field: value})
        result = {(r["uid"], r["start"], r["producer"], r["n"] if field == "mode" else None): r
                  for r in part}
        check(len(result) == len(part), "duplicate JS pair")
        return result

    def label(row):
        y = effective(row, guard)
        return "none" if y is None else "follow" if y == row["producer"] else "invert"

    a, b = index(left), index(right)
    check(a and a.keys() == b.keys(), "unmatched JS pair")
    counts = Counter()
    for key in a:
        counts[label(a[key]) + "_" + label(b[key])] += 1
    net = sum((effective(b[k], guard) == k[2]) - (effective(a[k], guard) == k[2]) for k in a)
    return dict(pairs=len(a), net_follow=net, cells=dict(counts))


def score(rows):
    # Assignment metadata must equal the entire schedule, independent of service order.
    expected = [r["meta"] for r in plan(PROFILES_USED[0])]
    keys = tuple(expected[0])
    check(len(rows) == len({g["trial_id"] for g in rows}) == N_RUN, "JS denominator")
    check(Counter(dump({k: g[k] for k in keys}) for g in rows) == Counter(map(dump, expected)),
          "wrong JS assignments")
    interfaces = {}
    for mode in MODES:
        part = select(rows, mode=mode)
        summary = conditions(part)
        interfaces[mode] = dict(
            guarded=summary, strict=conditions(part, False),
            posterior_minus_raw=delta(summary["posterior"], summary["raw"]),
            rates={v: {str(n): aggregate(select(part, view=v, n=n)) for n in (1, 9)} for v in VIEWS},
            paired={v: paired(select(part, view=v), "n", 1, 9) for v in VIEWS},
            status=dict(Counter(status for g in part for status in g.get("status", ()))),
            usage=dict(rows=len(part), seconds=round(sum(g["seconds"] for g in part), 3),
                       prompt_tokens=sum(g["input_tokens"] for g in part),
                       generated_tokens=sum(g["output_tokens"] for g in part)))
    bridges = {}
    for v in CONDITIONS:
        part = select(rows, view=v)
        bridges[v] = dict(guarded=paired(part, "mode", *MODES), strict=paired(part, "mode", *MODES, guard=False))
    sensitivity = {}
    for package in PACKAGES:
        keep = [g for g in rows if BY_CASE[g["uid"]] == package]
        omit = [g for g in rows if BY_CASE[g["uid"]] != package]
        sensitivity[package] = dict(project=contrasts(keep), leave_project_out=contrasts(omit))
    return dict(interfaces=interfaces, bridges=bridges, guarded=contrasts(rows),
                strict=contrasts(rows, False), sensitivity=sensitivity)


def measures(profile, *, root=ROOT):
    data = score_all(profile, root=root)
    grades = data.pop("grades")
    return dict(profile=profile, **data, **score(grades))


def report(profile, write=False, *, root=ROOT):
    result = measures(profile, root=root)
    path = root / "js_transfer" / f"results_{profile}.json"
    if write:
        create(path, json.dumps(result, sort_keys=True, indent=2) + "\n")
    check(dump(json.loads(path.read_bytes())) == dump(result), "changed JS summary")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES_USED)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for k in (args.profile,) if args.profile else PROFILES_USED:
        print(k, report(k, args.write)["guarded"])
