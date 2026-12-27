"""Offline retrospective votes over physical files, never letters or model profiles.

The archived answers are constants. The only randomness is the imaginary
uniform order of distinct layouts and, when specified, a fair tie breaker.
No new trials, network, executions, estimates of runtime or writable output.
"""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import json
from math import comb
from pathlib import Path
import sys
from typing import NamedTuple

ARTICLE = Path(__file__).resolve().parents[1] / "paper/xq6eu_tse"
IDS = tuple(f"P{i:02}" for i in range(1, 31))
REPEAT = ("P01", "P05", "P07", "P17", "P23", "P30")
SAMPLES = dict(main=IDS, subset=REPEAT, repeat=REPEAT, table=IDS)
MODELS = ("olmo", "rnj", "gemma")
ARMS = dict(hidden=4, stated=4, posterior=8)
BITS = (0, 1)
TIES = {"fair": Q(1, 2), "zero": Q(0), "one": Q(1)}


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


class Rule(NamedTuple):
    k: int
    tie: str = "fair"


class Score(NamedTuple):
    risk: Q
    passed: Q
    false_pass: Q
    tie: Q
    lookups: Q
    file_one: Q
    saved: Q
    added: Q


def average(rows):
    rows = tuple(rows)
    check(rows, "empty group")
    return Score(*(sum(col, Q()) / len(rows) for col in zip(*rows, strict=True)))


def rules(n):
    return (*(Rule(k) for k in range(1, n + 1)), Rule(n, "zero"), Rule(n, "one"))


@lru_cache(maxsize=128, typed=True)
def vote(n, ones, k, tie="fair"):
    """File 1 probability, tie probability and expected number read before decision."""
    check(all(type(v) is int for v in (n, ones, k)) and n in (4, 8) and
          0 <= ones <= n and 1 <= k <= n and tie in TIES, "vote coordinates")

    def p(j, a):
        return Q(comb(ones, a) * comb(n - ones, j - a), comb(n, j))

    equal = p(k, k // 2) if k % 2 == 0 else Q()
    majority = k // 2 + 1
    win = sum((p(k, a) for a in range(majority, k + 1)), Q())
    # A lookup j+1 occurs iff neither choice has won after j.
    cost = sum((p(j, a) for j in range(k) for a in range(j + 1)
                if max(a, j-a) < majority), Q())
    return win + TIES[tie] * equal, equal, cost


def group(n, ones, p0, distance, both, rule):
    """The vote itself has no oracle access. Only the scoring step sees outcomes."""
    w, tie, cost = vote(n, ones, *rule)
    wrong = p0 * w + (1-p0) * (1-w)
    passed = Q(1) if both else 1-wrong
    fp = wrong if both and distance else Q()
    reduction = distance * (2*p0-1) * (Q(ones, n) - w)
    return Score(distance*wrong, passed, fp, tie, cost, w,
                 max(Q(), reduction), max(Q(), -reduction))


def blocks(pid, calls, lane, counts=None):
    """One score per project/profile/arm/rule. Match all display coordinates."""
    check(len(calls) == 10 and all(len(pair) == 2 for pair in calls), "trace length")
    distinct = [a != b for a, b in calls]
    distance = Q(sum(distinct[2:]), 8)
    seen = set()
    result = {}
    for arm, n in ARMS.items():
        observations = BITS if distinct[0] else (2,)
        rates = (-1,) if arm == "hidden" else (1, 9)
        orders = BITS if arm == "posterior" else (-1,)
        cells = []
        for obs, r in product(observations, rates):
            ones = 0
            for flip, menu, first in product(BITS, BITS, orders):
                key = (pid, arm, flip, menu, obs, r, first, -1)
                check(key in lane, "missing layout")
                choice, uid = lane[key]
                check(type(choice) is int and choice in BITS, "invalid choice")
                check(type(uid) is int and uid > 0 and uid not in seen, "duplicate or bad UID")
                seen.add(uid)
                ones += choice
            p0 = Q(1, 2) if obs == 2 or r == -1 else Q(r if obs == 0 else 10-r, 10)
            cells.append((ones, p0))
            if counts is not None:
                modal = None if p0 == Q(1, 2) else (n-ones if p0 > Q(1, 2) else ones)
                counts.append(dict(project=pid, arm=arm, observation=obs, rate=r,
                                   votes_one=ones, layouts=n, modal_votes=modal,
                                   differing_calls=sum(distinct[2:])))
        for rule in rules(n):
            score = average(group(n, x, p, distance, not distinct[1], rule) for x, p in cells)
            result[arm, rule] = score
            baseline = result[arm, Rule(1)].risk
            check(baseline-score.risk == score.saved-score.added, "gain decomposition")
            if rule.tie == "fair" and rule.k % 2 == 0:
                earlier = result[arm, Rule(rule.k-1)]
                check(score._replace(lookups=earlier.lookups, tie=earlier.tie) == earlier,
                      "fair even vote differs from one fewer")
    check(len(seen) == (56 if distinct[0] else 28), "incomplete layout set")
    return result


def replay(*, counts=None):
    sys.path.insert(0, str(ARTICLE))
    try:
        from check_display import evidence
    finally:
        sys.path.pop(0)
    calls, lanes = evidence()
    check(set(calls) == set(IDS), "project set")
    raw = {}
    for mode in ("main", "repeat", "table"):
        for model in MODELS:
            lane = lanes[mode, model]
            check(len({uid for _, uid in lane.values()}) == len(lane), "nonunique UID")
            for pid in SAMPLES[mode]:
                cells = [] if counts is not None and mode == "main" else None
                raw[mode, model, pid] = blocks(pid, calls[pid], lane, cells)
                if cells is not None:
                    counts.extend(dict(profile=model, **c) for c in cells)
    return raw


def summaries(raw, by_project=False):
    for mode, ids in SAMPLES.items():
        src = "main" if mode == "subset" else mode
        scopes = [("panel", *MODELS), *((m, m) for m in MODELS)]
        for profile, *models in scopes:
            for project in (("all",) + ids if by_project else ("all",)):
                pids = ids if project == "all" else (project,)
                strata = [raw[src, m, p] for m, p in product(models, pids)]
                for arm, n in ARMS.items():
                    for rule in rules(n):
                        s = average(block[arm, rule] for block in strata)
                        yield (mode, profile, project, arm, rule.k, rule.tie), s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="exact fractions for every sample and profile")
    parser.add_argument("--projects", action="store_true", help="include individual projects with --json")
    args = parser.parse_args()
    if args.projects and not args.json:
        parser.error("--projects requires --json")
    counts = [] if args.json else None
    table = summaries(replay(counts=counts), args.projects)
    if args.json:
        rows = [dict(sample=sample, profile=profile, project=pid, arm=arm, k=k, tie_rule=tie,
                     **{col: str(v) for col, v in score._asdict().items()})
                for (sample, profile, pid, arm, k, tie), score in table]
        print(json.dumps(dict(status="retrospective archive replay", rows=rows,
                              main_groups=counts), separators=(",", ":")))
        return
    print("Retrospective main panel. Percentages except k and mean number consulted.")
    print("arm          k  tie     risk    pass    jointFP tied    read    saved   added")
    for (sample, model, pid, arm, k, tie), s in table:
        if sample == "main" and model == "panel":
            fields = (100*s.risk, 100*s.passed, 100*s.false_pass, 100*s.tie,
                      s.lookups, 100*s.saved, 100*s.added)
            print(f"{arm:12} {k}  {tie:5} " + " ".join(f"{float(x):7.3f}" for x in fields))


if __name__ == "__main__":
    main()
