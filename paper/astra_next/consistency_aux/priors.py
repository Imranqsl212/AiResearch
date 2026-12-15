"""Physical action pairs and renamings under changed beliefs or loss."""
from ..recount_aux import priors as other
from ..recount_aux.common import PROJECTS, by
from .check import keys, take


def _single_arm(items):
    # There is no valid paired contrast within one arm. Reconstruct only choice outcomes.
    valid = [d for d in items if d.action is not None]
    missing = [d for d in items if d.action is None]
    n = len(items)
    floor = sum(min(d.costs) for d in items) / n
    paid = sum(d.costs[d.action] for d in valid)
    bounds = [(paid + sum(fn(d.costs) for d in missing)) / n for fn in (min, max)]
    return dict(n=n, invalid=len(missing), optimal=sum(d.correct for d in valid),
                keep=sum(d.action == d.m["start"] for d in valid),
                follow=sum(d.action == d.m["producer"] for d in valid),
                select_a=sum(d.m["labels"][d.action] == "A" for d in valid),
                minimum_mean_loss=floor, mean_loss_bounds=bounds,
                mean_regret_bounds=[x - floor for x in bounds])


def _matched(check, path, original, recount, decisions):
    check(path + ".physical", original["physical"],
          dict(n=recount["quartets"], all_four_optimal=recount["all_four"]))
    p, q = original["pairs"], recount["arm_pairs"]
    fields = ("n", "both_optimal", "both_wrong", "signed", "signed_bounds")
    check(path + ".arms", take(p, *fields), take(q, *fields))
    check(path + ".invalid", p["invalid"], q["any_invalid"])
    split = p["same_keep"] + p["same_change"]
    # An arm change reverses the strict optimum while retaining its displayed letter map.
    for k in ("split", "same_physical", "same_letter"):
        check(path + "." + k, split, q[k])
    pairs = by(decisions, lambda d: (other._key(d.m), d.m["swap"]))
    same = [a for a, b in pairs.values() if a.action is not None and a.action == b.action]
    check(path + ".same_keep", p["same_keep"], sum(d.action == d.m["start"] for d in same))
    check(path + ".same_change", p["same_change"], sum(d.action != d.m["start"] for d in same))
    renaming = recount["rename_pairs"]
    check(path + ".renaming", original["renaming"],
          dict(n=renaming["n"], invalid=renaming["any_invalid"],
               same_mode=renaming["same_physical"], same_letter=renaming["same_letter"]))


def cross(audit, original, recount, choices):
    check = audit.compare
    decisions = [other.Decision(c.meta, None if c.value is None else c.meta["labels"].index(c.value),
                                other.losses(c.meta)) for c in choices]
    keys(original["families"], other.FAMILIES, "main families")
    keys(recount["families"], other.FAMILIES, "recount families")
    for family in ("pooled", *other.FAMILIES):
        pooled = family == "pooled"
        rows = decisions if pooled else [r for r in decisions if r.m["family"] == family]
        a = original["pooled"] if pooled else original["families"][family]
        b = recount["overall"] if pooled else recount["families"][family]
        fields = ("n", "invalid", "optimal", "keep", "follow")
        check(family + ".choices", a["choices"],
              dict(**take(b, *fields), select_a=b["A"], minimum_mean_loss=b["best_mean_loss"],
                   mean_loss_bounds=b["loss_bounds"], mean_regret_bounds=b["regret_bounds"]))
        check(family + ".size", b["n"], 480 if pooled else 80)
        check(family + ".arms", a["arms"],
              [_single_arm([d for d in rows if d.m["arm"] == i]) for i in (0, 1)])
        _matched(check, family + ".matched", a, b, rows)
        for field, independent, omit in (("by_project", "projects", False),
                                         ("leave_project_out", "omit_project", True)):
            keys(a[field], PROJECTS, field)
            for uid in PROJECTS:
                part = [d for d in rows if (d.m["uid"] == uid) != omit]
                summary = recount[independent][uid] if pooled else other._summary(part)
                _matched(check, f"{family}.{field}.{uid}", a[field][uid], summary, part)
