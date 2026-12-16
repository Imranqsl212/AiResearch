"""Verify the decision values from the literal cards, independent grades and raw strings.

For each fixed context enumerate the two requests and the uniform positions in
both decks, conditioning on the recorded display. Try every map from observed
answers to decisions. Neither the production scorer nor its decision formula
enters this calculation.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from math import lcm
import re

from . import recount
from .crosstab import RESULTS, must

L, R = "keep", "switch"


def option(x, base):
    if x == "X":
        return "reject"
    return L if x == base else R


def from_cards(grades, plans, answers):
    groups = defaultdict(dict)
    for record in plans:
        uid = record["trial_id"]
        case, base, label, shown, arm, target, value = grades[uid][:7]
        if arm not in ("high", "low", "mask"):
            continue
        raw = record["prompt"].splitlines()[2]
        cards = re.search(r"Cards: ([HF?]{10})\.", raw)[1]
        outcome = option(value, base)
        if arm == "mask":
            groups[case, label]["mask"] = outcome
            continue
        hits = []
        for goal in (L, R):
            n = sum((goal == option(shown, base)) == (card == "H") for card in cards)
            hits.append(n)
        must(sorted(hits) == [1, 9] and sum(hits) == 10, "deck outcomes")
        favored = int(hits[1] > hits[0])
        groups[case, label][favored] = (tuple(hits), answers[uid], outcome)
    codes = Counter()
    totals = Counter()
    differences = Counter()
    for (case, label), table in groups.items():
        must(len(table) == 3 and table[0][0] == table[1][0][::-1], "pair")
        signals = tuple(table[key][0] for key in (0, 1))
        same = int(table[0][1] == table[1][1])
        codes[signals, same] += 1
        differences[case] += 1-same
        for key, goal in enumerate((L, R)):
            for j in (0, 1):
                for name, choice in (("visible", table[j][2]), ("masked", table["mask"])):
                    if goal == choice:
                        totals[name, goal] += table[j][0][key]
    must(len(groups) == 120 and len(differences) == 60, "complete series")
    empirical = {kind: {goal: F(totals[kind, goal], len(groups)*10) for goal in (L, R)}
                 for kind in ("visible", "masked")}
    return codes, empirical, Counter(differences.values())


def weighted_bounds(sites, ratio):
    # The extremizer over a box of positive weights is at a vertex. Count
    # vertices by the number assigned the larger weight in each stratum.
    ranks = tuple(range(sites[i]+1) for i in (0, 1, 2))
    def candidates():
        for choice in product(*ranks):
            a, b, c = [sites[i]+(ratio-1)*n for i, n in enumerate(choice)]
            yield F(b+2*c, 2*(a+b+c))
    return [str(min(candidates())), str(max(candidates()))]


def optimization(regimes, props):
    pi, harm, miss, fee = (F(v) if v is not None else None for v in props)
    menu = {L: (0, miss), R: (harm, 0)}
    if fee is not None:
        menu["ask"] = (fee, fee)
    p = (pi, 1-pi)
    separate = tied = via = F()
    n = sum(regimes.values())
    for (counts, same), occurrences in regimes.items():
        state = [[p[i]*c/10 for i, c in enumerate(row)] for row in counts]
        costs = [{a: sum(row[t]*menu[a][t] for t in (0, 1)) for a in menu} for row in state]
        pair = [(u, v, costs[0][u]+costs[1][v]) for u, v in product(menu, repeat=2)]
        separate += occurrences*min(risk for u, v, risk in pair)
        minimum = min(risk for u, v, risk in pair if u == v)
        tied += occurrences*minimum
        via += occurrences*min(risk for u, v, risk in pair if not same or u == v)
        base = [u for u, v, r in pair if u == v and r == minimum]
        modes = [[a for a in menu if row[a] == min(row.values())] for row in costs]
        weights = [sum(row) for row in state]
        post = [row[0]/sum(row) for row in state]
    return dict(no_signal=tied/n, full=separate/n, reply=via/n, difference=(tied-via)/n,
                efficiency=None if tied == separate else (tied-via)/(tied-separate),
                without=base, with_signal=modes, posterior_keep=post, weights=weights)


def rational(data):
    return json.loads(json.dumps(data, default=str))


def mixture(score, pi):
    return pi*score[L]+(1-pi)*score[R]


def audit(record, scenarios, grades, wave):
    plan, raw, _ = recount.read_wave(wave)
    groups, rates, sites = from_cards(grades, plan, raw)
    retained = sum(amount for (_, equal), amount in groups.items() if not equal)
    n = sum(groups.values())
    must(record["conditional"] == rational(rates), wave+" conditional")
    must([record["n"], record["separable"], record["equal"], record["gains"]] ==
         [n, retained, n-retained, str(F(retained, n))], "cardinality")
    for k, interval in record["site_weights"].items():
        must(interval == weighted_bounds(sites, int(k)), "heterogeneity "+wave)
    for name, values in scenarios.items():
        answer = optimization(groups, values)
        must(record["illustrations"][name] == rational(answer), (wave, name))
    for key, row in record["prior"].items():
        pi = F(key)
        a, b = (mixture(rates[k], pi) for k in ("visible", "masked"))
        answer = optimization(groups, (pi, 1, 1, None))
        must(rational(dict(observed=a, masked=b, gap=a-b, full_upper=1-answer["full"],
                           reply_upper=1-answer["reply"], no_signal_upper=1-answer["no_signal"]))
             == row, (wave, key))
    # If the linear gap has a crossing, the integer score scale bounds the
    # denominator of that crossing. Enumerate the candidates by weights until
    # the common denominator of the two conditional failures is reached.
    x, y = (rates["visible"][v]-rates["masked"][v] for v in (L, R))
    scale = lcm(x.denominator, y.denominator)
    step = int(abs(x-y)*scale)
    if not step:
        possible = "all" if not x else None
    else:
        hits = [i for i in range(step+1) if i*x+(step-i)*y == 0]
        must(len(hits) <= 1, "non-constant line")
        possible = str(F(hits[0], step)) if hits else None
    must(possible == record["crossing"], (wave, "sign change"))


def run(data=None):
    if data is None:
        data = recount.collect()
    saved = json.loads((RESULTS/"stakes.json").read_bytes())
    series = saved["series"]
    must(set(series) == {n for n, v in data["waves"].items() if v["received"] == v["planned"]},
         "all and only complete panels")
    for name, record in series.items():
        audit(record, saved["scenarios"], data["waves"][name]["grades"], name)
    return len(series)*len(saved["scenarios"])


if __name__ == "__main__":
    print("Enumerated all policies for", run(), "profile and loss combinations and checked prior shifts.")
