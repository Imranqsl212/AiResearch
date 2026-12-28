"""Independent scoring in exact fractions. The input is the reconstructed choice stream.

One application of the loss function sums over the two latent requests. Hidden
responses are scored twice at half weight. Repeated observations, menu positions,
rates, row order, test cases and profiles never become independent projects.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from math import lcm
from random import Random
import re
import sys

from design import ARMS, BITS, PROFILES, grid
from records import PIDS, SRC, require
from streams import INVALID, VALID, UNKNOWN

POLICIES = ("keep", "switch", "A", "B", "observe", "opposite", "rate_rule", "known_request")
CONTRASTS = (("hidden", "stated"), ("stated", "posterior"))
SEED = 20261222
ITERATIONS = 10_000


def mean(values):
    v = list(values)
    return F(sum(v), len(v))


def percent(value):
    return None if value is None else round(float(100*value), 10)


def ratio(a, b):
    return None if not b else F(a, b)


def posterior(task, rate):
    """Obtain normalized probabilities by enumeration of generated observations.

    A prior probability of 1/2 and a denominator of 10 cancel during normalization.
    When both settings have the observed outcome both routes contribute.
    """
    require(task.arm in ARMS and rate in (1, 9) and task.obs in (0, 1, 2), "not evidence")
    likelihoods = []
    for requested in BITS:
        likelihoods.append(sum(rate if used == requested else 10-rate for used in BITS
                               if task.obs in (used, 2)))
    return tuple(F(w, sum(likelihoods)) for w in likelihoods)


@lru_cache(maxsize=128)
def _averaged(arm, obs, rate):
    from design import Task
    t = Task("", arm, 0, 0, obs, rate)
    rates = (1, 9) if arm == "hidden" else (rate,)
    weights = [posterior(t, rho) for rho in rates]
    p = tuple(mean(r[i] for r in weights) for i in BITS)
    require(sum(p) == 1 and 10*p[0] == t.p0(), "weight law")
    return p


def weights(task):
    return _averaged(task.arm, task.obs, task.rate)


def modal(task):
    p, q = weights(task)
    return None if p == q else int(q > p)


def policy(task, name, truth=None):
    if name == "known_request":
        require(truth in BITS, "oracle needs a request")
        return truth
    if name in ("keep", "switch"):
        return int(name == "switch")
    if name in ("A", "B"):
        return int(name == "B") ^ task.flip
    if name in ("observe", "opposite"):
        return 0 if task.obs == 2 else task.obs ^ int(name == "opposite")
    if name == "rate_rule":
        return modal(task) or 0
    raise ValueError("undefined policy " + name)


@dataclass(frozen=True, slots=True)
class Score:
    loss: F | None
    match: F = F(0)
    passed: F = F(0)
    missed: F = F(0)
    masked: F = F(0)
    invalid: int = 0
    correct: int | None = None


def behavior(c, requested, choice):
    """Ordered pair of reference outcomes for each held-out input, indexed by file.

    The caller has already verified that each selected file matches its own
    explicit reference. This comparison still visits all eight other outcomes.
    """
    require(requested in BITS and choice in BITS and len(c.tests) == 8, "unscorable file")
    mismatches = sum(pair[requested] != pair[choice] for pair in c.tests)
    check = c.checks[requested] == c.checks[choice]
    return mismatches, check


def evaluate(c, task, decision=None, baseline=None):
    goal = modal(task)
    if c is None:
        return Score(None)
    if baseline is None:
        if decision is None or decision.state in UNKNOWN:
            return Score(None)
        if decision.state == INVALID:
            return Score(F(1), invalid=1, correct=None if goal is None else 0)
        require(decision.state == VALID and decision.choice in BITS, "invalid decision state")
    totals = [F(0)] * 5
    for t, mass in enumerate(weights(task)):
        a = policy(task, baseline, t) if baseline else decision.choice
        count, check = behavior(c, t, a)
        false_pass = bool(check and count)
        values = F(count, 8), a == t, check, false_pass, false_pass and c.both
        for k, x in enumerate(values):
            if x:
                totals[k] += mass * x
    hit = None if goal is None or baseline == "known_request" else int(goal == a)
    return Score(*totals, correct=hit)


@dataclass(frozen=True, slots=True)
class Cell:
    n: int
    missing: int
    invalid: int
    lower: F
    upper: F
    match: F | None
    passed: F | None
    missed: F | None
    masked: F | None
    hits: int
    decisive: int

    @property
    def risk(self):
        return None if self.missing else self.lower

    def bounds(self, invalid_unknown=False):
        return self.lower - F(self.invalid if invalid_unknown else 0, self.n), self.upper


def cell(scores):
    scores = list(scores)
    n = len(scores)
    missing = sum(a.loss is None for a in scores)
    invalid = sum(a.invalid for a in scores)
    low = mean(a.loss if a.loss is not None else 0 for a in scores)
    high = low + F(missing, n)
    fields = ("match", "passed", "missed", "masked")
    pieces = [None if missing else mean(getattr(a, k) for a in scores) for k in fields]
    hits = [a.correct for a in scores if a.correct is not None]
    return Cell(n, missing, invalid, low, high, *pieces, sum(hits), len(hits))


def cells(panel, bank, mode="main", profiles=PROFILES, policies=POLICIES):
    result = {}
    for pid, c in panel.items():
        for name in (*profiles, *policies):
            decisions = bank.get((mode, name), {})
            groups = defaultdict(list)
            for t in grid(pid, c.ambiguous):
                if t.arm not in ARMS or (mode == "value" and t.flip):
                    continue
                groups[t.arm].append(evaluate(c, t, decisions.get(t), name if name in policies else None))
            for arm in ARMS:
                group = cell(groups[arm])
                expected = {"hidden": 8, "stated": 16, "posterior": 32}[arm]
                require(group.n * (2 if c.ambiguous else 1) * (2 if mode == "value" else 1) == expected,
                        "unbalanced weighting")
                if arm == "hidden" and name != "known_request" and not group.missing and not group.invalid:
                    require(group.risk == F(sum(c.mask), 16), "hidden-response invariance")
                result[name, pid, arm] = group
    return result


def arm_values(table, profiles, ids, arm):
    items = [table[name, pid, arm] for pid in ids for name in profiles]
    n = sum(a.n for a in items)
    complete = sum(a.missing == 0 for a in items)
    def agg(k):
        return mean(getattr(a, k) for a in items) if complete == len(items) else None
    passed, missed = agg("passed"), agg("missed")
    return dict(complete_cells=complete, planned_cells=len(items), planned=n,
                missing=sum(a.missing for a in items), invalid=sum(a.invalid for a in items),
                risk=agg("risk"), request_match=agg("match"), check_pass=passed, false_pass=missed,
                both_pass_wrong=agg("masked"), conditional=ratio(missed, passed),
                correct=sum(a.hits for a in items), decisive=sum(a.decisive for a in items))


def contrast_bounds(table, profiles, pid, arms=CONTRASTS[0], invalid_unknown=False):
    """Include missing cells at their planned weight, with unknown loss in [0,1]."""
    def at(name, arm):
        item = table.get((name, pid, arm))
        return item.bounds(invalid_unknown) if item else (F(0), F(1))
    pairs = [(at(name, arms[0]), at(name, arms[1])) for name in profiles]
    return mean(a[0]-b[1] for a, b in pairs), mean(a[1]-b[0] for a, b in pairs)


def bounds(table, profiles=PROFILES, ids=PIDS, arms=CONTRASTS[0], invalid_unknown=False):
    limits = [contrast_bounds(table, profiles, p, arms, invalid_unknown) for p in ids]
    lo, hi = (mean(c) for c in zip(*limits))
    observed = [a for a, b in limits if a == b]
    pairs = [contrast_bounds(table, (k,), pid, arms, invalid_unknown)
             for pid in ids for k in profiles]
    complete = [a for a, b in pairs if a == b]
    return dict(low_pp=percent(lo), high_pp=percent(hi), n_projects=len(ids),
                complete_projects=len(observed), complete_mean_pp=percent(mean(observed)) if observed else None,
                n_blocks=len(pairs), complete_blocks=len(complete),
                block_mean_pp=percent(mean(complete)) if complete else None)


def partition(src, panel):
    """Derive the transitive closure from the pinned runtime dependency records."""
    manifest = src.obj(SRC+"packages.json")
    items = {x["package"].lower(): x for x in manifest}
    names = set(items)
    def closure(package):
        seen = {package}
        required = [package]
        while required:
            need = required.pop()
            for spec in items[need]["dependencies"]:
                # No marked requirement in these 36 saved releases applies to CPython 3.11 on macOS.
                if ";" in spec:
                    marker = spec.split(";", 1)[1].strip()
                    require(("win32" in marker or re.fullmatch(
                        r'python_version\s*(?:<|==)\s*"(?:2\.7|3\.[2458])"', marker)), marker)
                    continue
                child = re.match(r"[a-zA-Z0-9_.-]+", spec)[0].lower().replace("_", "-")
                require(child in names, "unresolved support package " + child)
                if child not in seen:
                    required.append(child)
                    seen.add(child)
        return seen
    sets = {k: closure(c.name) for k, c in panel.items()}
    groups = []
    for k, c in panel.items():
        match = [g for g in groups if any((sets[k] & sets[v]) or c.owner == panel[v].owner for v in g)]
        group = {k}
        for g in match:
            group.update(g)
            groups.remove(g)
        groups.append(group)
    groups = sorted(tuple(sorted(x)) for x in groups)
    multi = [b for b in groups if len(b) > 1]
    require(multi == [("P06", "P07", "P08", "P21", "P24"), ("P09", "P28")], "OSF groups")
    require(len({c.owner for c in panel.values()}) == len(panel), "owner cluster")
    return groups, sets


def bootstrap(values, groups=None):
    """Use exact integer sums, then exact ratios for differently sized draws."""
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 11),
            "registered analysis requires CPython 3.11")
    values = [F(v) for v in values]
    groups = groups if groups is not None else [(i,) for i in range(len(values))]
    require(sorted(i for g in groups for i in g) == list(range(len(values))) and all(groups), "partition")
    scale = lcm(*(x.denominator for x in values))
    ticks = [int(x * scale) for x in values]
    units = [(sum(ticks[i] for i in g), len(g)) for g in groups]
    rng = Random(SEED)
    n = len(units)
    dist = []
    for _ in range(ITERATIONS):
        total = count = 0
        for _ in range(n):
            subtotal, size = units[rng.randrange(n)]
            count += size
            total += subtotal
        dist.append(F(total, count*scale))
    dist.sort()
    return dist[250-1], dist[9750-1]


def verdict(lo=None, hi=None, complete=False):
    if not complete:
        return "incomplete"
    require(lo is not None and hi is not None and lo <= hi, "interval")
    if lo >= F(1, 20):
        return "benchmark"
    if lo > 0:
        return "positive"
    if hi < 0:
        return "negative"
    return "inconclusive"


def loo(values):
    s = sum(values)
    return [F(s - x, len(values)-1) for x in values]


def summarize(values, groups=None, primary=False):
    require(len(values) >= 2 and all(type(x) is F for x in values), "project contrasts")
    low, high = bootstrap(values, groups)
    drops = loo(values)
    return dict(n=len(values), blocks=len(groups) if groups else len(values),
                delta_pp=percent(mean(values)), low_pp=percent(low), high_pp=percent(high),
                exact_delta=str(mean(values)), exact_low=str(low), exact_high=str(high),
                wins=sum(x > 0 for x in values), ties=values.count(0), losses=sum(x < 0 for x in values),
                loo_min_pp=percent(min(drops)), loo_max_pp=percent(max(drops)),
                decision=verdict(low, high, True) if primary and len(values) == 30 else "descriptive")
