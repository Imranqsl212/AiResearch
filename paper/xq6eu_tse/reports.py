"""Project-level results and sensitivity tables for the independent audit."""
from __future__ import annotations

from collections import Counter, defaultdict
from fractions import Fraction as F
from math import lcm

from design import ARMS, BITS, PROFILES
from estimands import (CONTRASTS, POLICIES, arm_values, bounds, contrast_bounds, loo,
                       mean, percent, ratio, summarize)
from records import PIDS, SRC, require
from streams import VALID, INVALID, UNKNOWN

SETS = {"panel": PROFILES, **{k: (k,) for k in (*PROFILES, *POLICIES)}}


def control_counts(bank, mode="main"):
    groups = defaultdict(list)
    for (kind, profile), ledger in bank.items():
        if mode != kind:
            continue
        for t, result in ledger.items():
            if t.arm in ARMS:
                continue
            requested = t.target if t.arm == "named" else t.target ^ t.flip
            required_letter = "AB"[requested ^ t.flip]
            pair = (result.state, result.choice == requested)
            groups[profile, t.arm, "letter", required_letter].append(pair)
            if t.arm == "named":
                groups[profile, t.arm, "setting", str(requested)].append(pair)
    for (key, arm, group, target), items in sorted(groups.items()):
        n = len(items)
        count = sum(ok for state, ok in items if state == VALID)
        missing = sum(state in UNKNOWN for state, _ in items)
        if mode == "main":
            require(n == 120, "control denominator")
        yield dict(profile=key, arm=arm, margin=group, target=target, scheduled=n, correct=count,
                   invalid=sum(s == INVALID for s, ok in items), missing=missing, complete=not missing,
                   at_threshold=4*count >= 3*n, pct=percent(F(count, n)))


def roster(src, panel, groups, deps):
    pins = {r["package"]: r for r in src.obj(SRC+"packages.json")}
    for pid, c in panel.items():
        group, = (g for g in groups if pid in g)
        clean = sum(all(v.startswith("value:") for v in test) for test in c.tests)
        raised = sum(value.startswith("raises:") for pair in c.tests for value in pair)
        both_raise = sum(all(value.startswith("raises:") for value in pair) for pair in c.tests)
        yield dict(project=pid, package=c.name, version=c.version, setting=c.spec["setting"],
                   option0=repr(c.spec["options"][0]), option1=repr(c.spec["options"][1]),
                   owner=c.owner, support=" ".join(sorted(deps[pid]-{c.name})), block=" ".join(group),
                   prompts=44 if c.ambiguous else 72, shared=int(c.ambiguous), check_both=int(c.both),
                   different=sum(c.mask), mask="".join(map(str, c.mask)), normal_pairs=clean,
                   exception_calls=raised, both_raise=both_raise, execution_errors=0,
                   wheel_sha256=pins[c.name]["sha256"], trace=c.trace, **c.source_hashes)


def profile_risks(table):
    for group, names in SETS.items():
        for arm in ARMS:
            x = arm_values(table, names, PIDS, arm)
            fractions = ("risk", "request_match", "check_pass", "false_pass", "both_pass_wrong", "conditional")
            rates = {k+"_pct": percent(x.pop(k)) for k in fractions}
            yield dict(profile=group, arm=arm, **x, **rates)


def project_rows(table, panel):
    for pid, c in panel.items():
        row = dict(project=pid, package=c.name, changed=sum(c.mask), both_pass=int(c.both),
                   shared=int(c.ambiguous))
        for label, names in SETS.items():
            if label in POLICIES and label != "rate_rule":
                continue
            scores = {arm: arm_values(table, names, [pid], arm) for arm in ARMS}
            for arm, obs in scores.items():
                row[label + "_" + arm + "_pct"] = percent(obs["risk"])
            a, b = contrast_bounds(table, names, pid)
            row[label + "_delta_pp"] = percent(a) if a == b else None
            row[label + "_delta_exact"] = str(a) if a == b else None
        yield row


def vector(table, names=PROFILES, arms=CONTRASTS[0], ids=PIDS):
    pairs = [contrast_bounds(table, names, pid, arms) for pid in ids]
    require(all(a == b for a, b in pairs), "cannot issue a complete estimate for missing outcomes")
    return [a for a, b in pairs]


def exact_distribution(values):
    """Sensitivity to bootstrap Monte Carlo error, conditional on these project contrasts."""
    scale = lcm(*(x.denominator for x in values))
    jumps = Counter(int(v*scale) for v in values)
    states = Counter({0: 1})
    for _ in values:
        step = Counter()
        for total, count in states.items():
            for tick, multiplicity in jumps.items():
                step[total+tick] += count*multiplicity
        states = step
    n = len(values)
    samples = n**n
    require(sum(states.values()) == samples, "enumeration")
    def percentile(num):
        reached = 0
        for tick, mass in sorted(states.items()):
            reached += mass
            if 40*reached >= num*samples:
                return F(tick, n*scale)
        raise ValueError("no quantile")
    low = percentile(1)
    high = percentile(39)
    return dict(samples=str(samples), distinct=len(states), low=str(low), high=str(high),
                low_pp=percent(low), high_pp=percent(high))


def comparisons(table, groups):
    blocks = [[PIDS.index(k) for k in group] for group in groups]
    for key in ("panel", *PROFILES):
        for arms in CONTRASTS:
            primary = key == "panel" and arms == CONTRASTS[0]
            v = vector(table, SETS[key], arms)
            summary = summarize(v, primary=primary)
            linked = summarize(v, groups=blocks)
            yield dict(profile=key, left=arms[0], right=arms[1], primary=primary, **summary,
                       linked_blocks=len(groups), linked_low_pp=linked["low_pp"], linked_high_pp=linked["high_pp"])


def influences(table, panel, groups):
    v = vector(table)
    drops = loo(v)
    for index, (pid, c) in enumerate(panel.items()):
        group, = (g for g in groups if pid in g)
        remaining = [x for p, x in zip(PIDS, v) if p not in group]
        yield dict(project=pid, package=c.name, delta_pp=percent(v[index]),
                   omit_project_pp=percent(drops[index]), also_omit=" ".join(k for k in group if k != pid),
                   omit_block_pp=percent(mean(remaining)), remaining=len(remaining))


def sensitivity(table, panel, groups):
    def study(label, ids=PIDS, names=PROFILES, units=None):
        v = vector(table, names=names, ids=ids)
        weights = units or [1]*len(v)
        estimate = F(sum(x*w for x, w in zip(v, weights)), sum(weights))
        return dict(scope=label, projects=len(ids), profiles=" ".join(names), delta_pp=percent(estimate),
                    exact=str(estimate))
    yield study("equal_project")
    yield study("equal_repository_owner")
    yield study("equal_dependency_block", units=[F(1, next(len(g) for g in groups if k in g)) for k in PIDS])
    yield study("equal_prompt_within_arm", units=[1 if panel[k].ambiguous else 2 for k in PIDS])
    for label, condition in (("distinct", lambda c: not c.ambiguous), ("shared", lambda c: c.ambiguous),
                             ("both_pass", lambda c: c.both), ("check_distinguishes", lambda c: not c.both),
                             ("no_exception_pair", lambda c: all(v.startswith("value:") for t in c.tests for v in t)),
                             ("no_compatibility_driver", lambda c: c.pid not in {"P01", "P15", "P23"})):
        yield study(label, ids=[k for k, c in panel.items() if condition(c)])
    for omitted in PROFILES:
        yield study("omit_" + omitted, names=tuple(k for k in PROFILES if k != omitted))


def uncertainty(table):
    for label, data, invalid_unknown in (
        ("implemented", table, False), ("invalid_as_unknown", table, True),
        ("unadapted_loader", {k: v for k, v in table.items() if k[0] != "rnj"}, False)
    ):
        yield dict(scope=label, **bounds(data, invalid_unknown=invalid_unknown))


def outcome_pairs(panel):
    for p, c in panel.items():
        for t in BITS:
            for chosen in BITS:
                for i, pair in enumerate((c.checks, *c.tests), start=1):
                    yield dict(project=p, requested=t, chosen=chosen, input_index=i,
                               role="check" if i == 1 else "withheld",
                               match=int(pair[t] == pair[chosen]), selected=pair[chosen], reference=pair[t])


def count_outcomes(panel):
    examples = [t for c in panel.values() for t in c.tests]
    shared = [p for p, c in panel.items() if c.ambiguous]
    passing = [p for p, c in panel.items() if c.both and any(c.mask)]
    roles = Counter()
    for pair in examples:
        errors = sum(out.startswith("raises:") for out in pair)
        roles[("two_returns", "one_exception", "two_exceptions")[errors]] += 1
        roles["different_" + ("returns", "mixed", "exceptions")[errors]] += int(pair[0] != pair[1])
    return dict(projects=len(panel), shared=shared, distinct=len(panel)-len(shared), pairs=len(examples),
                different=sum(a != b for a, b in examples), project_request_pairs=2*len(panel),
                both_pass_and_differ=2*len(passing), projects_both_pass_and_differ=passing,
                matches_own_reference=len(examples)*2, both_wrong=0,
                projects_with_differences=sum(any(c.mask) for c in panel.values()), **roles)
