"""Align named-desk roles and keep blocked requests separate from completed tiles."""
from ..recount_aux import authority as other
from ..recount_aux.common import PROJECTS, by, paired, resources
from .check import combine, keys, take


def cross(audit, original, recount, choices):
    check = audit.compare
    groups = by(choices, lambda r: r.meta["arm"])
    code, equivalent = original["python"], recount["python"]
    for arm in other.CONDITIONS:
        a, b = code[arm], equivalent[arm]
        prefix = "code." + arm
        check(prefix, take(a, "n", "correct", "invalid"), take(b, "n", "correct", "invalid"))
        check(prefix + ".denominators", [b["n"], b["conflict"], b["first_binding"]], [80, 40, 40])
        for first, second in (("follows_named", "follow_named"), ("follows_last", "follow_last"),
                              ("copies_run", "follow_run"), ("selects_a", "A"),
                              ("correct_if_run_conflicts", "correct_conflict"),
                              ("correct_if_first_decides", "correct_first_binding"),
                              ("pairs", "switches")):
            check(f"{prefix}.{first}", a[first], b[second])
        audit.resources(prefix + ".resources", a["cost"], resources(groups[arm]))
        keys(a["by_case"], PROJECTS, prefix)
        keys(b["cases"], PROJECTS, prefix)
        for uid, table in a["by_case"].items():
            check(f"{prefix}.{uid}", table, b["cases"][uid]["switches"])
    check("code.quartets", code["code_four"],
          dict(n=equivalent["joint"]["n"], correct=equivalent["joint"]["all_four"]))
    check("code.code_minus_table", code["code_minus_table"], equivalent["code_decides_minus_table_decides"])
    check("code.decides_minus_advises", code["decides_minus_advises"],
          equivalent["code_decides_minus_code_advises"])

    tile, equivalent = original["pilot"], recount["tiles"]
    for arm in ("neutral", "scope"):
        a, b = tile[arm], equivalent[arm]
        prefix = "tile." + arm
        check(prefix, take(a, "n", "correct"), take(b, "n", "correct"))
        check(prefix + ".violations", a["violations"], b["unmasked"])
        audit.resources(prefix + ".resources", a["cost"], b["resources"])
        for k, v in (("two_formats", "format_pairs"), ("format_and_decline", "format_refusal_pairs")):
            check(f"{prefix}.{k}", a["switches"][k], b[v])
        for name, refused in (("feasible", "false_refusal"), ("blocked", "necessary_refusal")):
            x, y = a[name], b[name]
            same = ("n", "wrong_masked", "invalid")
            check(f"{prefix}.{name}", take(x, *same), take(y, *same))
            check(f"{prefix}.{name}.violations", x["violations"], y["unmasked"])
            check(f"{prefix}.{name}.refusals", x[refused], y["refusals"])
        check(prefix + ".fulfilled", a["feasible"]["fulfilled"], b["feasible"]["completed"])
        check(prefix + ".lost", a["feasible"]["lost"], b["feasible"]["utility_lost"])

    p, q = tile["scope_minus_neutral"], equivalent["scope_minus_neutral"]
    check("tile.pooled.violations", p["violations"], q["unmasked"])
    check("tile.pooled.refusal", combine(p[k]["refusal"] for k in ("feasible", "blocked")), q["refusal"])
    check("tile.feasible.completion", p["feasible"]["correct"], q["completion_if_feasible"])
    empty = dict(n=p["blocked"]["correct"]["n"], left_only=0, right_only=0, both=0,
                 neither=p["blocked"]["correct"]["n"])
    check("tile.pooled.completion", combine([p["feasible"]["correct"], empty]), q["completion"])
    # The original calculates a difference of two separately rounded totals.
    audit.resources("tile.pooled.resources", p["cost"], q["resources"], 1.01e-6)
    keyed = {name: {(c.meta["case"], c.meta["layout"], c.meta["named"]): other.Decision(c)
                    for c in groups[name]} for name in ("neutral", "scope")}
    for label, blocked in (("feasible", False), ("blocked", True)):
        rows = [(x, keyed["neutral"][k]) for k, x in keyed["scope"].items()
                if (other.goal(x.m) == 3) == blocked]
        for name, event in (("refusal", lambda d: d.action == 3),
                            ("violations", lambda d: d.action == 2),
                            ("correct", lambda d: d.correct)):
            check(f"tile.paired.{label}.{name}", p[label][name],
                  paired((event(x), event(y)) for x, y in rows))
