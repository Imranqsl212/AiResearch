"""Retrospective test policies. No change to OSF endpoints or inference requests.

Each pass/fail comparison requires a trustworthy reference. Reusing a noisy
observation as an oracle is explicitly excluded. The eight rotations exhaust
one extra test drawn uniformly from the fixed hidden set. The other seven are
the evaluation set for every policy, including those that use no extra test.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction as F

from design import ARMS, BITS, PROFILES
from estimands import mean, percent, ratio, weights
from records import require
from streams import VALID

RULES = ("check", "calibration", "fresh", "matched_fresh", "unresolved_calibration")
QUANTITIES = ("pass", "oracle", "second_order", "flag", "accept", "silent", "mismatch")


def screen(rule, passed, both, cal_distinct, agrees_on_calibration, agrees_on_fresh, different_order):
    if not passed or rule == "check":
        return False, False, False
    if rule in ("calibration", "unresolved_calibration"):
        ask = cal_distinct and (rule == "calibration" or both)
        return ask, False, ask and not agrees_on_calibration
    if rule in ("fresh", "matched_fresh"):
        ask = rule == "fresh" or cal_distinct
        return ask, False, ask and not agrees_on_fresh
    require(rule == "order", "unknown triage rule")
    return False, True, different_order


def strata(panel, bank):
    """Compress by sufficient state after integrating the two latent request masses."""
    for name in PROFILES:
        ledger = bank["main", name]
        counts, mass = Counter(), defaultdict(Counter)
        for t, d in ledger.items():
            if t.arm not in ARMS:
                continue
            require(d.state == VALID, "this descriptive comparison requires every choice")
            alternate = ledger[t._replace(first=1-t.first)] if t.arm == "posterior" else d
            require(alternate.state == VALID, "incomplete paired order")
            key = t.pid, t.arm
            counts[key] += 1
            for truth, amount in enumerate(weights(t)):
                mass[key][truth, d.choice, d.choice != alternate.choice] += amount
        for (pid, arm), states in sorted(mass.items()):
            denom = counts[pid, arm]
            require(sum(states.values()) == denom and pid in panel, "mass normalization")
            yield name, pid, arm, {k: v/denom for k, v in states.items()}


def rotations(c, states, rule):
    acc = Counter()
    for (t, a, unstable), prob in states.items():
        match = c.checks[t] == c.checks[a]
        cal_match = c.calibration[t] == c.calibration[a]
        differences = [int(pair[t] != pair[a]) for pair in c.tests]
        for i, heldout_query in enumerate(differences):
            ask, second, flag = screen(rule, match, c.both, not c.ambiguous, cal_match,
                                       not heldout_query, unstable)
            accept = match and not flag
            tail = sum(differences[:i])+sum(differences[i+1:])
            require(tail <= 7, "evaluation overlap")
            flags = (match, ask, second, flag, accept, accept and tail > 0, F(accept*tail, 7))
            for k, v in zip(QUANTITIES, flags):
                acc[k] += prob*v/8
    require(acc["pass"] == acc["flag"] + acc["accept"] and
            0 <= acc["mismatch"] <= acc["silent"] <= acc["accept"] <= 1 and
            acc["flag"] <= acc["oracle"] + acc["second_order"], "triage accounting")
    return dict(acc)


def analytical(c, states, rule):
    """Independent count over test-set sizes, without visiting rotations or screen().

    A pair with k revealing tests has k/8 chance of being caught by a fresh
    test. If it escapes, k of the remaining seven calls differ. A single
    revealing input can never be both the query and a later failure.
    """
    k = sum(c.mask)
    result = Counter()
    for (t, a, unstable), prob in states.items():
        wrong = t != a
        if wrong and not c.both:
            continue
        result["pass"] += prob
        random_query = rule == "fresh" or (rule == "matched_fresh" and not c.ambiguous)
        ask = random_query or (not c.ambiguous and (
            rule == "calibration" or (rule == "unresolved_calibration" and c.both)))
        result["oracle"] += prob*ask
        result["second_order"] += prob*(rule == "order")
        if random_query:
            reject = F(k, 8) if wrong else F(0)
        elif rule == "order":
            reject = F(unstable)
        else:
            reject = F(ask and wrong)
        accepts = prob*(1-reject)
        result["flag"] += prob*reject
        result["accept"] += accepts
        if wrong and k:
            result["silent"] += accepts*(F(7, 8) if k == 1 and not random_query else 1)
            result["mismatch"] += accepts*F(k, 7 if random_query else 8)
    return {k: result[k] for k in QUANTITIES}


def policy_cells(panel, bank):
    for key, pid, arm, states in strata(panel, bank):
        c = panel[pid]
        policies = (*RULES, "order") if arm == "posterior" else RULES
        results = {r: rotations(c, states, r) for r in policies}
        normal = results["check"]
        expected = sum(w*F(sum(c.mask), 8) for (t, a, _), w in states.items() if t != a and c.both)
        require(normal["mismatch"] == expected, "rotation accounting")
        require(results["matched_fresh"]["oracle"] == results["calibration"]["oracle"], "unequal query budget")
        for k in set(QUANTITIES)-{"oracle"}:
            require(results["unresolved_calibration"][k] == results["calibration"][k], "redundant oracle")
        for policy, data in results.items():
            require(analytical(c, states, policy) == data, "closed-form validation " + pid + " " + policy)
            yield dict(profile=key, project=pid, arm=arm, rule=policy, **data)


def summarize_policies(records):
    groups = defaultdict(list)
    for r in records:
        for name in ("panel", r["profile"]):
            groups[name, r["arm"], r["rule"]].append(r)
    for (key, arm, rule), rows in sorted(groups.items()):
        require(len(rows) == (90 if key == "panel" else 30), "unbalanced triage set")
        avg = {k: mean(x[k] for x in rows) for k in QUANTITIES}
        rates = {k + "_pct": percent(v) for k, v in avg.items()}
        yield dict(profile=key, arm=arm, rule=rule, cells=len(rows), **rates,
                   silent_given_accept_pct=percent(ratio(avg["silent"], avg["accept"])),
                   mismatch_given_accept_pct=percent(ratio(avg["mismatch"], avg["accept"])),
                   exact_silent=str(avg["silent"]), exact_mismatch=str(avg["mismatch"]))
