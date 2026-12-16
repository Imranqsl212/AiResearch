"""Closed-record variation of priors, losses and a counterfactual clarification menu.

All probabilities and risks are exact fractions. The stored prompts still say
equal priors. No reply in the release series offered a clarification action.
"""
from argparse import ArgumentParser
from collections import Counter
import csv
from fractions import Fraction as F
import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1]/"results"
Q = "pickrelease_t"
LETTER_MODELS = (Q, "pickrelease_m")
KEEP, SWITCH, ASK = "keep", "switch", "ask"
OPTIONS = (KEEP, SWITCH)
PRIORS = ("0", "1/10", "1/5", "11/30", "1/2", "7/10", "4/5", "9/10", "1")
EXAMPLES = {
    # prior probability of keep, harm of switching when asked to keep,
    # harm of keeping when asked to switch, cost of perfect clarification.
    "symmetric": ("1/2", "1", "1", None),
    "frequent_keep": ("4/5", "1", "1", None),
    "boundary": ("9/10", "1", "1", None),
    "protect_base": ("1/2", "12", "1", None),
    "cheap_ask": ("1/2", "1", "1", "1/20"),
    "intermediate_ask": ("1/2", "1", "1", "1/5"),
    "selective_ask": ("4/5", "1", "1", "3/20"),
    "costly_ask": ("1/2", "1", "1", "3/4"),
}


def require(x, why):
    if not x:
        raise ValueError(why)


def q(value):
    require(isinstance(value, (int, str, F)) and not isinstance(value, bool), "use a rational number")
    return F(value)


def channel(prior, reliability=F(9, 10)):
    """Columns are keep and switch. Rows are the two signals, labeled by the favored action at 1/2."""
    p, h = q(prior), q(reliability)
    require(0 <= p <= 1 and 0 <= h <= 1, "probability outside the unit interval")
    return ((p*h, (1-p)*(1-h)), (p*(1-h), (1-p)*h))


def loss(harm=1, miss=1, fee=None):
    """A perfect question incurs the same cost under either possible request."""
    result = {KEEP: (F(), q(miss)), SWITCH: (q(harm), F())}
    if fee is not None:
        result[ASK] = (q(fee), q(fee))
    require(all(cost >= 0 for row in result.values() for cost in row), "negative cost")
    return result


def solve(row, menu):
    """Return unnormalized risk so that risks can be summed across different observations."""
    a, b = row
    require(min(a, b) >= 0 and a+b <= 1 and menu, "ill-formed decision")
    if not a+b:
        return F(), None, ()
    costs = {k: a*x+b*y for k, (x, y) in menu.items()}
    best = min(costs.values())
    return best, a/(a+b), tuple(k for k, value in costs.items() if value == best)


def compare(prior, reliability, menu, repeated, total):
    require(0 <= repeated <= total and total, "number of repeated pairs")
    p = q(prior)
    signals = channel(p, reliability)
    blind, _, always = solve((p, 1-p), menu)
    actions = [solve(row, menu) for row in signals]
    full = sum(a[0] for a in actions)
    fraction = F(total-repeated, total)
    via_reply = blind - fraction*(blind-full)
    require(full <= via_reply <= blind, "information order")
    return dict(no_signal=blind, full=full, reply=via_reply, difference=blind-via_reply,
                efficiency=None if blind == full else (blind-via_reply)/(blind-full),
                without=list(always), with_signal=[list(s[2]) for s in actions],
                posterior_keep=[s[1] for s in actions], weights=[sum(row) for row in signals])


def answer(selected, installed):
    if selected == "invalid":
        return "invalid"
    require(selected in ("old", "new"), "no such option")
    return KEEP if selected == installed else SWITCH


def profile(rows):
    """For each request, count admissible draws producing a match. Each pair contributes 10 per request."""
    matches = Counter()
    by_case = Counter()
    collisions = 0
    for row in rows:
        require(row["task"] == "evidence" and row["left_arm"] == "high" and
                row["right_arm"] == "low", "expected only visible pairs")
        base = row["installed"]
        k = row["case"]
        mask = answer(row["masked_binding"], base)
        start_signal = KEEP if row["shown"] == base else SWITCH
        same = int(row["exact"])
        by_case[k] += 1-same
        collisions += same
        for slot in ("left", "right"):
            optimal = answer(row[slot+"_target"], base)
            require((optimal == start_signal) == (slot == "left"), "signal change")
            choice = answer(row[slot+"_binding"], base)
            for request in OPTIONS:
                mass = 9 if request == optimal else 1
                matches[request, "visible"] += mass*(choice == request)
                matches[request, "masked"] += mass*(mask == request)
    total = len(rows)
    require(2*len(by_case) == total and total == 120, "complete roster only")
    rates = {field: {name: F(matches[name, field], 10*total) for name in OPTIONS}
             for field in ("visible", "masked")}
    mixture = {}
    for key in PRIORS:
        pi = F(key)
        agreement = {k: pi*v[KEEP]+(1-pi)*v[SWITCH] for k, v in rates.items()}
        bench = compare(pi, "9/10", loss(), collisions, total)
        require(agreement["visible"] <= 1-bench["reply"] and
                agreement["masked"] <= 1-bench["no_signal"], "optimum")
        mixture[key] = dict(observed=agreement["visible"], masked=agreement["masked"],
                            gap=agreement["visible"]-agreement["masked"],
                            full_upper=1-bench["full"], reply_upper=1-bench["reply"],
                            no_signal_upper=1-bench["no_signal"])
    extreme = [rates["visible"][k]-rates["masked"][k] for k in OPTIONS]
    if extreme[0] == extreme[1]:
        crossing = "all" if not extreme[0] else None
    else:
        t = extreme[1]/(extreme[1]-extreme[0])
        crossing = t if 0 <= t <= 1 else None
    duplicates = {str(v): list(varied_groups(list(by_case.values()), v)) for v in (1, 2, 5, 10)}
    return dict(n=total, equal=collisions, separable=total-collisions,
                gains=F(total-collisions, total), conditional=rates, prior=mixture, crossing=crossing,
                site_weights=duplicates,
                illustrations={k: compare(p, "9/10", loss(h, m, f), collisions, total)
                               for k, (p, h, m, f) in EXAMPLES.items()})


def varied_groups(credits, ratio):
    """Extremes if each site's two labelings receive the same weight in [1, ratio]."""
    values, ratio = sorted(credits), q(ratio)
    n = len(values)
    require(n and ratio >= 1 and 0 <= values[0] <= values[-1] <= 2, "site weights")
    def bound(order, select):
        candidates = []
        for k in range(n+1):
            top = ratio*sum(order[:k])+sum(order[k:])
            candidates.append(top / (2*(n-k+k*ratio)))
        return select(candidates)
    return bound(values, min), bound(values[::-1], max)


def serialize(obj):
    if isinstance(obj, F):
        return str(obj)
    raise TypeError(type(obj))


def run():
    with (FOLDER/"pairs.csv").open(newline="", encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle) if r["task"] == "evidence"]
    result = {name: profile([r for r in rows if r["series"] == name]) for name in
              (*LETTER_MODELS, "release_t", "release_m")}
    data = dict(scenarios=EXAMPLES, series=result)
    return (json.dumps(data, default=serialize, ensure_ascii=False, sort_keys=True, indent=2)+"\n").encode()


def main():
    options = ArgumentParser(description=__doc__)
    options.add_argument("--write", action="store_true")
    args = options.parse_args()
    path = FOLDER/"stakes.json"
    raw = run()
    if args.write:
        path.write_bytes(raw)
    require(path.read_bytes() == raw, "saved sensitivity data")
    print("Checked common priors, conditional scores, costs and optimal postprocessing for four series.")


if __name__ == "__main__":
    main()
