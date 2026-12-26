"""Compare reconstructed values with the public study only at the output boundary."""
from __future__ import annotations

from fractions import Fraction as F

from design import ARMS
from estimands import CONTRASTS, arm_values, contrast_bounds, percent, ratio
from records import PIDS, require
from reports import SETS
from streams import compare_ledgers


def compare(src, name, rows, keys, subset=None):
    """Compare every saved field or an explicit subset. Detect exclusions and duplicates."""
    keys = keys.split()
    def join(row):
        return tuple(str(row[k]) for k in keys)
    derived = {}
    for r in rows:
        key = join(r)
        require(key not in derived, f"duplicate derived key {key}")
        derived[key] = r
    seen, checked = 0, 0
    for original in src.csv("Statistics/" + name + ".csv"):
        uid = join(original)
        row = derived.pop(uid, None)
        require(row is not None, f"foreign row {name} {uid}")
        for k in (original if subset is None else subset.split()):
            x, y = row[k], original[k]
            # Public CSV values are rounded to 10 decimals in percentage points.
            if type(x) is float:
                identical = y != "" and abs(F(str(x))-F(y)) <= F(1, 10**10)
            else:
                identical = ("" if x is None else str(x)) == y
            require(identical, f"{name} {uid} {k} calculated={x} published={y}")
            checked += 1
        seen += 1
    require(not derived, "rows absent from published " + name)
    return dict(table=name, rows=seen, fields=checked, projection="all" if subset is None else subset)


def block_rows(table, panel):
    for (name, pid, arm), c in table.items():
        yield dict(profile=name, project=pid, arm=arm, coincident=int(panel[pid].ambiguous),
                   scheduled=c.n, valid=c.n-c.missing-c.invalid, invalid=c.invalid, missing=c.missing,
                   risk_pct=percent(c.risk), low_pct=percent(c.lower), high_pct=percent(c.upper),
                   invalid_unknown_low=percent(c.bounds(True)[0]), invalid_unknown_high=percent(c.bounds(True)[1]),
                   check_pass_pct=percent(c.passed), missed_error_pct=percent(c.missed),
                   both_pass_wrong_pct=percent(c.masked), conditional_pct=percent(ratio(c.missed, c.passed)),
                   expected_request_match=percent(c.match), more_likely_correct=percent(ratio(c.hits, c.decisive)))


def project_rows(table):
    for key, profiles in SETS.items():
        for pid in PIDS:
            for arms in CONTRASTS:
                left, right = (arm_values(table, profiles, [pid], a) for a in arms)
                lo, hi = contrast_bounds(table, profiles, pid, arms)
                altlo, althi = contrast_bounds(table, profiles, pid, arms, True)
                yield dict(profile=key, project=pid, left=arms[0], right=arms[1], low_pct=percent(lo),
                           high_pct=percent(hi), invalid_unknown_low=percent(altlo), invalid_unknown_high=percent(althi),
                           complete=(lo == hi), delta_pp=percent(lo) if lo == hi else None,
                           left_pct=percent(left["risk"]), right_pct=percent(right["risk"]),
                           invalid_delta_pp=percent(F(left["invalid"], left["planned"]) -
                                                    F(right["invalid"], right["planned"])))


def full_estimates(items):
    # The following identity applies only to this complete, valid main archive.
    for r in items:
        yield dict(r, projects=r["n"], eligible=r["primary"], complete_projects=r["n"],
                   lower_bound_pp=r["delta_pp"], upper_bound_pp=r["delta_pp"],
                   invalid_unknown_lower_pp=r["delta_pp"], invalid_unknown_upper_pp=r["delta_pp"],
                   complete_blocks_mean_pp=r["delta_pp"], invalid_delta_pp=0.0)


def compare_all(src, panel, bank, table, outputs, by_project, exact):
    compare_ledgers(src, bank)
    for mode in sorted({k[0] for k in bank}):
        n = sum(len(c) for (kind, _), c in bank.items() if kind == mode)
        name = "Prospective/" + mode + "_ledger"
        yield dict(table=name, rows=n, fields=n*len(next(src.csv("Statistics/" + name + ".csv"))), projection="all")
    signatures = [dict(r, launches_planned_for_scored_projects=r["planned"], missing_known_grid=r["missing"])
                  for r in outputs["risks"]]
    require(all(r["complete_cells"] == r["planned_cells"] and r["invalid"] == 0 for r in signatures),
            "published complete-case analysis cannot cover partial data")
    for name, rows, keys in (
        ("blocks", block_rows(table, panel), "profile project arm"),
        ("by_project", project_rows(table), "profile project left right"),
        ("risks", signatures, "profile arm"),
        ("controls", outputs["controls"], "profile arm margin target"),
        ("contrasts", full_estimates(outputs["contrasts"]), "profile left right"),
        ("layout_changes", (r for r in by_project if r["axis"] in ("flip", "menu", "first")),
         "profile project arm axis"),
        ("choice_stability", (r for r in outputs["layouts"] if r["arm"] in ARMS[1:]),
         "profile project arm observation rate")
    ):
        yield compare(src, "Prospective/"+name, rows, keys)
    secondary = [dict(r, complete_projects=r["projects"], original_pct=r["base_loss_pct"],
                      alternate_pct=r["alternative_loss_pct"]) for r in outputs["formats"]]
    yield compare(src, "Diagnostics/secondary", secondary, "profile mode arm")
    source = next(r for r in src.csv("Statistics/Diagnostics/bootstrap_audit.csv") if r["unit"] == "project")
    require(all(str(x) == source[k] for k, x in exact.items()), "exact enumeration")
    yield dict(table="Diagnostics/bootstrap_audit", rows=1, fields=len(exact), projection="project only")
    roster = [dict(project=r["project"], target=r["package"], owner=r["owner"], support=r["support"],
                   linked_to=" ".join(k for k in r["block"].split() if k != r["project"])) for r in outputs["roster"]]
    yield compare(src, "Panel/reuse", roster, "project", "project target owner support linked_to")
