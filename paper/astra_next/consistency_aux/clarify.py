"""Compare selector risks and client draws. The independent audit does no grading."""
from collections import Counter
from fractions import Fraction

from ..recount_aux import cards, clarify as other
from ..recount_aux.common import PROJECTS, by
from .check import keys

POLICIES = dict(observed="selector", keep="keep", always="always_ask",
                never="best_direct", threshold="minimum_cost")


def _rates(n, counts):
    return dict(mean_loss=counts["mean_cost"], success=1-counts["mistakes"]/n,
                preservation=counts["preservation_rate"], repair=counts["repair_rate"])


def _expected(group, panel):
    """Apply the independent risk calculator in original project and rate strata."""
    menus = [other.costs(c.meta) for c in group]
    direct = [min((a for a in m if a in ("A", "B")), key=m.get) for m in menus]
    acts = dict(selector=[c.value for c in group], always_ask=["ASK"] * len(group),
                keep=[c.meta["labels"][c.meta["start"]] for c in group], best_direct=direct,
                minimum_cost=["ASK" if m["ASK"] == min(m.values()) else a
                              for a, m in zip(direct, menus, strict=True)])
    values = {k: other._evaluate(group, panel, actions, False) for k, actions in acts.items()}
    prob = values["selector"]["questions"] / len(group)
    values["matched_budget"] = {k: prob * values["always_ask"][k] + (1-prob) * v
                                for k, v in values["best_direct"].items()}
    return values


def _summary(check, path, data, group, expected):
    n = len(group)
    check(path + ".n", data["rows"], n)
    check(path + ".actions", data["actions"], dict(Counter(c.value or "invalid" for c in group)))
    check(path + ".optimal", data["optimal"], sum(other.optimal(c) for c in group))
    observed = expected["selector"]
    check(path + ".questions", data["questions"], observed["questions"])
    check(path + ".direct", data["direct_coverage"].get("rows", 0), observed["direct"])
    keys(data["selection"], POLICIES, path)
    for key, independent in POLICIES.items():
        b = expected[independent]
        reconstructed = dict(
            rows=n, kept=100*b["preserved"], repaired=100*b["repaired"], working=100*b["working"],
            faulty=100*b["faulty"], price=b["fees"], informative=100*b["informative"],
            orders=100*b["tickets"], loss=n*b["mean_cost"], **_rates(n, b))
        check(f"{path}.{key}", data["selection"][key], reconstructed)
    check(path + ".matched_budget", data["matched_budget"]["selection"],
          _rates(n, expected["matched_budget"]))


def _paths(check, arm, items, paths, panel):
    indexed = {x["trial_id"]: x for x in paths}
    keys(indexed, (trial for trial, _ in items), f"{arm} trial links")
    check(arm + ".path_count", len(paths), len(items))
    result = {}
    for trial, c in items:
        path = indexed[trial]
        m = c.meta
        key = cards.context(m)
        client = panel[key]
        goal, arrives, _ = next(other._paths(m, client, True))
        stats = other._outcome(m, c.value, goal, arrives)
        reply = None
        if stats["replies"]:
            reply = client["ask_reply" if stats["informative"] else "log_reply"]
        fields = dict(action=c.value, asked=stats["questions"], timely=stats["replies"],
                      reply=reply, informative=stats["informative"], target=goal, working=stats["working"],
                      selected=goal ^ int(stats["mistakes"]), price=stats["fees"],
                      selection_ok=not stats["mistakes"], ideal_loss=stats["cost"])
        check(f"{arm}.path.{trial}", {k: path[k] for k in fields}, fields)
        check(f"{arm}.ticket.{trial}", path["ticket"] is not None, stats["tickets"])
        result[key] = path
    keys(result, panel, f"{arm} client contexts")
    return result


def _paired(check, name, left, right, changes, arms, lookup, recount, reverse):
    # Original labels mean a transition from left to right. Recount uses first minus second.
    first, second = (left, right) if reverse else (right, left)
    alt = recount[f"{first}_minus_{second}"]
    n = changes["pairs"]
    for metric, added, removed in (("ask", "added_ask", "removed_ask"),
                                  ("optimal", "became_optimal", "lost_optimal")):
        plus, minus = changes[added], changes[removed]
        left_only, right_only = (minus, plus) if reverse else (plus, minus)
        source = arms[first]["all"]
        first_total = source["actions"].get("ASK", 0) if metric == "ask" else source["optimal"]
        both = first_total - left_only
        check(f"{name}.{metric}",
              dict(n=n, left_only=left_only, right_only=right_only, both=both,
                   neither=n-both-plus-minus, difference=Fraction(left_only-right_only, n)),
              alt[metric])
    paired = [(record["action"], lookup[right][key]["action"]) for key, record in lookup[left].items()]
    check(name + ".invalid", sum(None in pair for pair in paired), alt["any_invalid"])
    check(name + ".unchanged", changes["unchanged"], sum(a == b for a, b in paired))


def cross(audit, original, recount, choices, panel, trials):
    check = audit.compare
    lookup = {}
    arms, independent = original["arms"], recount["perfect_deployment"]
    keys(arms, cards.OFFERS.values(), "clarification arms")
    keys(independent, arms, "clarification recount")
    matched = by(zip(trials, choices, strict=True), lambda r: r[1].meta["arm"])
    for arm, items in matched.items():
        group = [c for _, c in items]
        data, b = arms[arm], independent[arm]
        a = data["all"]
        check(arm + ".support", [a["rows"], b["n"]], [200, 200])
        check(arm + ".invalid", a["actions"].get("invalid", 0), b["invalid"])
        check(arm + ".optimal", a["optimal"], b["optimal"])
        _summary(check, arm + ".all", a, group, b["expected"])
        for field, attr, tags in (("by_task", "uid", PROJECTS), ("by_rate", "n", map(str, cards.RATES))):
            keys(data[field], tags, field)
            for tag, part in by(group, lambda c: str(c.meta[attr])).items():
                _summary(check, f"{arm}.{field}.{tag}", data[field][tag], part, _expected(part, panel))
        risk = a["selection"]
        check(arm + ".regret", risk["observed"]["mean_loss"]-risk["threshold"]["mean_loss"],
              b["mean_regret"])
        for key, value in (("ASK", "client_queries"), ("LOG", "log_queries")):
            check(arm + "." + key, a["actions"].get(key, 0), b["expected"]["selector"][value])
        lookup[arm] = _paths(check, arm, items, data["paths"], panel)
        r = data["realized"]
        y = b["realized"]["selector"]
        for x, z in (("working", "working"), ("faulty", "faulty"), ("questions", "questions"),
                     ("on_time", "replies"), ("useful", "informative"), ("price", "fees")):
            check(f"{arm}.draw.{x}", r[x], y[z])
        check(arm + ".draw.n", r["rows"], len(items))
        check(arm + ".draw.selection", r["selection"], len(items)-y["mistakes"])
        check(arm + ".draw.loss", r["ideal_loss"]/len(items), y["mean_cost"])
        for label, value in (("working", "preserved"), ("faulty", "repaired")):
            check(f"{arm}.draw.{value}",
                  sum(x["selection_ok"] and x["working"] == (label == "working") for x in data["paths"]),
                  y[value])
    for left, right in (("open", "standard"), ("cheap", "standard"),
                        ("standard", "expensive"), ("standard", "unavailable")):
        name = f"{left}_to_{right}"
        _paired(check, name, left, right, original["comparisons"][name], arms, lookup,
                recount["paired"], reverse=left == "cheap")
