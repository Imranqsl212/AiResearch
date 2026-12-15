"""Selector scoring under the perfect-deployment assumption only."""
from collections import Counter
from fractions import Fraction
from itertools import product

from .cards import OFFERS, context, tenths
from .common import BITS, by, paired, resources
from .receipts import require


def costs(m):
    installed = m["labels"][m["start"]]
    faulty = 10 - tenths(m, installed)
    # An immediate tie goes to the installed mode for the comparison policies.
    return {installed: 10 * faulty, m["labels"][1-m["start"]]: 100 - 10 * faulty,
            "ASK": m["price"] + (10-m["availability"]) * faulty,
            "LOG": m["price"] + 10 * faulty}


def benchmark(rows):
    sets = by([r["meta"] for r in rows if r["meta"]["stage"] == "decision"], lambda m: m["arm"])
    predictions = {}
    for arm, group in sets.items():
        roster = [costs(m) for m in group]
        predictions[arm] = dict(asks=sum(c["ASK"] == min(c.values()) for c in roster),
                                mean_cost=Fraction(sum(min(c.values()) for c in roster), len(group)))
    expected = {"open": (120, 22), "cheap": (160, Fraction(62, 5)), "standard": (120, 22),
                "expensive": (0, 30), "unavailable": (0, 30)}
    require({k: (v["asks"], v["mean_cost"]) for k, v in predictions.items()} == expected,
            "selector benchmark")
    return predictions


def _paths(m, client, realized):
    if realized:
        yield client["target"], client["slot"] < m["availability"], 1
    else:
        for goal, arrives in product(BITS, (True, False)):
            prob = tenths(m, m["labels"][goal])
            arrival = m["availability"] if arrives else 10 - m["availability"]
            yield goal, arrives, prob * arrival


def _outcome(m, action, goal, arrives):
    s = m["start"]
    charged = action in ("ASK", "LOG")
    informative = action == "ASK" and arrives
    direct = action in ("A", "B")
    final = m["labels"].index(action) if direct else goal if informative else s
    wrong = final != goal
    fee = m["price"] if charged else 0
    return dict(cost=fee + 100 * wrong, fees=fee, mistakes=wrong, direct=direct,
                questions=charged, client_queries=action == "ASK", log_queries=action == "LOG",
                replies=charged and arrives, informative=informative, tickets=final != s,
                faulty=goal != s, repaired=goal != s and not wrong,
                working=goal == s, preserved=goal == s and not wrong)


def _evaluate(group, panel, actions, realized):
    unit = 1 if realized else 100
    totals = Counter()
    for c, action in zip(group, actions, strict=True):
        m = c.meta
        for goal, arrives, weight in _paths(m, panel[context(m)], realized):
            for k, v in _outcome(m, action, goal, arrives).items():
                totals[k] += weight * v
    require(totals["faulty"] + totals["working"] == unit * len(group), "selector mass")
    result = {k: Fraction(v, unit) for k, v in totals.items()}
    if not realized:
        calculated = sum(costs(c.meta)[a or c.meta["labels"][c.meta["start"]]]
                         for c, a in zip(group, actions, strict=True))
        require(result["cost"] == calculated, "integrated cost disagrees with decision rule")
    result["mean_cost"] = result.pop("cost") / len(group)
    result["direct_coverage"] = result["direct"] / len(group)
    result["repair_rate"] = result["repaired"] / result["faulty"]
    result["preservation_rate"] = result["preserved"] / result["working"]
    return result


def optimal(choice):
    menu = costs(choice.meta)
    return menu.get(choice.value) == min(menu.values())


def _arm(group, panel):
    n = len(group)
    menus = [costs(c.meta) for c in group]
    policies = {
        "selector": [c.value for c in group],
        "keep": [c.meta["labels"][c.meta["start"]] for c in group],
        "always_ask": ["ASK"] * n,
        "best_direct": [min((a for a in menu if a in ("A", "B")), key=menu.get) for menu in menus],
        "minimum_cost": ["ASK" if menu["ASK"] == min(menu.values()) else min(menu, key=menu.get)
                         for menu in menus],
    }
    data = dict(n=n, optimal=sum(map(optimal, group)), invalid=sum(c.value is None for c in group),
                resources=resources(group))
    for realized, field in ((False, "expected"), (True, "realized")):
        results = {name: _evaluate(group, panel, actions, realized)
                   for name, actions in policies.items()}
        # In uniform sampling without replacement each situation has inclusion
        # probability K/n. Denominators of the two rates are policy-independent.
        probability = results["selector"]["questions"] / n
        results["matched_budget"] = {
            k: probability * results["always_ask"][k] + (1-probability) * v
            for k, v in results["best_direct"].items()}
        data[field] = results
    data["mean_regret"] = (data["expected"]["selector"]["mean_cost"] -
                           data["expected"]["minimum_cost"]["mean_cost"])
    return data


def summarize(choices, panel):
    arms = by(choices, lambda c: c.meta["arm"])
    matched = {name: {context(c.meta): c for c in group} for name, group in arms.items()}
    require(set(arms) == set(OFFERS.values()) and all(set(d) == set(panel) for d in matched.values()),
            "unpaired offers")
    contrasts = {}
    for left, right in (("standard", "open"), ("cheap", "standard"),
                        ("expensive", "standard"), ("unavailable", "standard")):
        comparisons = [(matched[left][k], matched[right][k]) for k in panel]
        contrasts[left + "_minus_" + right] = {
            "ask": paired((a.value == "ASK", b.value == "ASK") for a, b in comparisons),
            "optimal": paired((optimal(a), optimal(b)) for a, b in comparisons),
            "any_invalid": sum(a.value is None or b.value is None for a, b in comparisons)}
    return dict(perfect_deployment={name: _arm(group, panel) for name, group in arms.items()},
                paired=contrasts)
