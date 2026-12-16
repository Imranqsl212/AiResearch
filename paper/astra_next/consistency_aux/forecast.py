"""Reconcile A-probability strata without conflating them with match-count strata."""
from ..recount_aux import cards, forecast as other
from ..recount_aux.common import PROJECTS, by
from .check import keys, take


def _view(check, path, primary, reported, triples):
    detail = other._metrics(triples, True)
    # The saved independent project summaries omit the decomposition.
    if reported is not None:
        check(path + ".reported", reported, take(detail, *reported))
    n = detail["valid"]
    fields = ("n", "valid", "invalid", "exact")
    check(path + ".support", take(primary, *fields), take(detail, *fields))
    for k, v in (("expected_Brier", "expected"), ("realized_Brier", "realized"),
                 ("coverage_penalized", "invalid_as_one"), ("same_side", "correct_side"),
                 ("directional", "non_ties"), ("uncertainty", "uncertainty"),
                 ("resolution", "resolution"), ("reliability", "reliability")):
        check(f"{path}.{k}", primary[k], detail.get(v))
    bins = [dict(forecast=int(k), n=b["n"], expected_mass=b["expected_A_tenths"],
                 realized=b["realized_A"]) for k, b in sorted(detail.get("bins", {}).items(),
                                                               key=lambda item: int(item[0]))]
    check(path + ".calibration", primary["calibration"], bins)
    base = sum(other.loss(p, p) for f, p, _ in triples if f is not None)
    total = detail["expected"] * n if n else 0
    realized = detail["realized"] * n if n else 0
    check(path + ".losses", primary["losses_hundredths"],
          dict(total=total*100, irreducible=base*100, excess=(total-base)*100, realized=realized*100))
    check(path + ".base", primary["base"], base/n if n else None)
    check(path + ".excess", primary["excess"], (total-base)/n if n else None)


def _deltas(check, path, a, b, paired):
    values = (a["expected_Brier"], b["expected_Brier"])
    diff = None if None in values else values[1] - values[0]
    check(path + ".difference", diff, paired["count_minus_raw"])
    check(path + ".penalized", b["coverage_penalized"] - a["coverage_penalized"], paired["worst_delta"])
    if paired["any_invalid"] == 0:
        check(path + ".paired", diff, paired["paired_delta"])


def cross(audit, original, recount, choices, panel):
    check = audit.compare
    views, pairs = original["views"], original["pairs"]
    keys(views, ("raw", "count"), "forecast views")
    check("changes", {k: pairs.get(k, 0) for k in ("better", "worse", "missing", "tie")},
          dict(better=recount["better"], worse=recount["worse"],
               missing=recount["any_invalid"], tie=recount["unchanged"]))
    check("changes.valid", sum(pairs.values()) - pairs.get("missing", 0), recount["paired_valid"])
    check("changes.n", sum(pairs.values()), 200)
    _deltas(check, "changes", views["raw"]["all"], views["count"]["all"], recount)
    for uid in PROJECTS:
        _deltas(check, "projects." + uid, views["raw"]["projects"][uid],
                views["count"]["projects"][uid], recount["projects"][uid])

    for view, group in by(choices, lambda c: c.meta["view"]).items():
        def observations(items):
            return [(None if c.value is None else int(c.value), cards.tenths(c.meta, "A"),
                     int(panel[cards.context(c.meta)]["ask_reply"] == "Required mode: A"))
                    for c in items]

        data = views[view]
        _view(check, view + ".all", data["all"], recount[view], observations(group))
        keys(data["projects"], PROJECTS, "forecast projects")
        for uid, items in by(group, lambda c: c.meta["uid"]).items():
            _view(check, f"{view}.projects.{uid}", data["projects"][uid],
                  recount["projects"][uid][view], observations(items))
        keys(data["rates"], map(str, cards.RATES), "forecast rates")
        # Primary strata are p(A). Independent strata are matches for the displayed mode.
        for p, triples in by(observations(group), lambda t: t[1]).items():
            _view(check, f"{view}.probability.{p}", data["rates"][str(p)], None, triples)
        for band in (("1", "9"), ("4", "6"), ("5",)):
            prefix = f"{view}.matches.{band[0]}"
            a = [data["rates"][k] for k in band]
            b = [recount["matches"][k][view] for k in band]
            for k, v in (("n", "n"), ("valid", "valid"), ("invalid", "invalid"), ("exact", "exact"),
                         ("same_side", "correct_side"), ("directional", "non_ties")):
                check(f"{prefix}.{k}", sum(x[k] for x in a), sum(x[v] for x in b))
            for k, v, n in (("expected_Brier", "expected", "valid"), ("realized_Brier", "realized", "valid"),
                            ("coverage_penalized", "invalid_as_one", "n")):
                check(f"{prefix}.{k}", sum(x[k]*x[n] for x in a if x[n]),
                      sum(x[v]*x[n] for x in b if x[n]))
