"""Exploratory sensitivity checks on existing data, after the S1 and S4 replays.

Supply S1's paper/caller_study/results/summary.json, verified.json from S4,
and a new output directory. No model or network is used.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

PROFILES = "s g q a05 c05 a15 a7 c7 a14 c14 gr2 gr8 m7 mn p4".split()
DESIGNATED = ("a7", "c7")
PACKAGES = "click falcon marshmallow msgpack peewee pymysql simplejson".split()
RULES = ("keep", "switch", "follow_mode", "blind", "calibrated")
ALL = ("model", *RULES)
# Four binding decisions per package, four probes and ten request-weight units.
PER_PACKAGE = 4 * 4 * 10


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def count(x, n):
    """Invert a rounded summary only if consistent with its integer grid."""
    k = round(x * n)
    require(0 <= x <= 1 and abs(x - k / n) < 1e-9, "incompatible loss denominator")
    return k


def pct(a, b):
    return round(100 * a / b, 8)


def exact_bootstrap(deltas):
    """Return the distribution of the sum over all ordered cluster resamples.

    One integer delta per package. Convolution counts ordered draws correctly
    even if several different packages give the same observed difference.
    """
    require(len(deltas) > 0, "no clusters")
    options = Counter(deltas)
    dist = Counter({0: 1})
    for _ in deltas:
        following = Counter()
        for total, size in dist.items():
            for value, multiplicity in options.items():
                following[total + value] += size * multiplicity
        dist = following
    require(dist.total() == len(deltas) ** len(deltas), "bootstrap mass")
    return dist


def percentile(dist, permille):
    """Inverse empirical CDF, without interpolation."""
    require(0 < permille <= 1000 and dist.total() > 0, "percentile")
    rank = (dist.total() * permille + 999) // 1000
    running = 0
    for score, mass in sorted(dist.items()):
        running += mass
        if running >= rank:
            return score
    raise ValueError("incomplete distribution")


def panel_counts(panel):
    require(panel["n"] == panel["usable"] == 28 and panel["missing"] == 0,
            "expected exactly 28 usable choices")
    packages = panel["packages"]
    require(set(packages) == set(PACKAGES), "unexpected package roster")
    n = len(PACKAGES) * PER_PACKAGE
    successes = panel["successes"]  # distinct inputs with four normal returns
    require(0 < successes <= 28, "unexpected successful probe count")
    result = {}
    for name in ALL:
        amounts = tuple(count(packages[p][name], PER_PACKAGE) for p in PACKAGES)
        require(sum(amounts) == count(panel["penalized"][name], n) ==
                count(panel["valid_only"][name], n), "aggregate loss mismatch")
        result[name] = amounts
    # Each successful input contributes to four binding decisions at weight ten.
    success = {k: count(panel["success_only"][k], successes * 40) for k in ALL}
    return result, successes, success


def contrasts(tables, panel, roster):
    reference = None
    all_drops = defaultdict(list)
    n = PER_PACKAGE * len(PACKAGES)
    for profile in PROFILES:
        counts, successes, success = panel_counts(roster[profile][panel])
        reference_here = (successes, tuple((counts[r], success[r]) for r in RULES))
        if reference is None:
            reference = reference_here
        require(reference_here == reference, "control changed across profiles")
        for j, package in enumerate(PACKAGES):
            tables["package_losses"].append(dict(
                panel=panel, id=profile, package=package, weight=PER_PACKAGE,
                **{name: values[j] for name, values in counts.items()}))
        for rule in RULES:
            model, baseline = counts["model"], counts[rule]
            changes = [x-y for x, y in zip(model, baseline, strict=True)]
            dist = exact_bootstrap(changes)
            removed = [sum(changes)-x for x in changes]
            lo, hi = percentile(dist, 25), percentile(dist, 975)
            tables["paired_baselines"].append(dict(
                panel=panel, id=profile, rule=rule, uses_cost_table=rule in ("blind", "calibrated"),
                weight=n, model_pct=pct(sum(model), n), rule_pct=pct(sum(baseline), n),
                model_minus_rule_pp=pct(sum(changes), n),
                packages_lower=sum(t < 0 for t in changes), packages_tied=changes.count(0),
                packages_higher=sum(t > 0 for t in changes),
                leave_one_min_pp=pct(min(removed), n-PER_PACKAGE),
                leave_one_max_pp=pct(max(removed), n-PER_PACKAGE),
                resamples=dist.total(), q025_pp=pct(lo, n), q975_pp=pct(hi, n),
                success_inputs=successes, success_model_pct=pct(success["model"], successes*40),
                success_rule_pct=pct(success[rule], successes*40),
                success_model_minus_rule_pp=pct(success["model"]-success[rule], successes*40)))
            for j, package in enumerate([*PACKAGES, "none"]):
                delta = sum(changes) if package == "none" else removed[j]
                denom = n if package == "none" else n - PER_PACKAGE
                tables["package_deletions"].append(dict(
                    panel=panel, id=profile, rule=rule, omitted=package, weight=denom,
                    model_minus_rule_pp=pct(delta, denom)))
                all_drops[rule, package].append(delta)
            all_drops[rule, "success_only"].append(success["model"] - success[rule])

    for (rule, condition), differences in all_drops.items():
        tables["rule_sensitivity"].append(dict(
            panel=panel, rule=rule, condition=condition,
            profiles_lower=sum(x < 0 for x in differences), profiles_tied=differences.count(0),
            profiles_higher=sum(x > 0 for x in differences)))


def margins(model):
    targets = model["panels"]["aid"]["controls"]["literal"]["by_target"]
    require(set(targets) == {"0", "1"} and
            all(t["n"] == t["valid"] == 240 and 0 <= t["correct"] <= 240 for t in targets.values()),
            "literal control coverage")
    return targets["0"]["correct"], targets["1"]["correct"]


def transitions(matrix, threshold):
    """A hit count is the number of correct decisions, from zero to four."""
    require(len(matrix) == 5 and all(len(row) == 5 for row in matrix), "hit matrix size")
    cells = Counter()
    for i, row in enumerate(matrix):
        for j, freq in enumerate(row):
            require(type(freq) == int and freq >= 0, "hit frequency")
            cells[i >= threshold, j >= threshold] += freq
    gain, loss = cells[False, True], cells[True, False]
    both, n = cells[True, True], cells.total()
    require(n == 240, "block count")
    return dict(n=n, numbers=both+loss, posterior=both+gain, gained=gain, lost=loss,
                net=gain-loss, delta_pp=pct(gain-loss, n))


def controls(tables, models):
    for profile in PROFILES:
        model = models[profile]
        planned = model["panels"]["primary"]
        require(planned["complete"] and planned["both_valid"] == 240, "aid coverage")
        x, y = margins(model)
        strict = transitions(model["block_detail"]["hit_transition"], 4)
        require(all(planned[k] == strict[k] for k in strict), "strict score mismatch")
        require(planned["control_pass"] == (min(x, y) >= 180), "control mismatch")
        for hits in (4, 3):
            scores = transitions(model["block_detail"]["hit_transition"], hits)
            tables["block_criterion"].append(dict(
                id=profile, designated=profile in DESIGNATED, required_hits=hits,
                control_0=x, control_1=y, minimum_pct=pct(min(x, y), 240), **scores))

    for cutoff in (70, 75, 80):
        needed = 240 * cutoff // 100
        included = [p for p in PROFILES if min(margins(models[p])) >= needed]
        improved = [p for p in included if models[p]["panels"]["primary"]["net"] > 0]
        tables["control_cutoffs"].append(dict(
            cutoff_pct=cutoff, needed_per_target=needed, original_cutoff=cutoff == 75,
            n_qualified=len(included), qualified=" ".join(included), n_positive=len(improved),
            designated_qualified=sum(p in included for p in DESIGNATED),
            pair_supported=all(p in improved for p in DESIGNATED)))


def analyze(s1, s4):
    original, models = s1["profiles"], s4["models"]
    require(set(original) == set(PROFILES[:3]) and set(models) == set(PROFILES), "model roster")
    roster = {p: (original[p] if p in original else models[p]["bridge"])["bridge"]
              for p in PROFILES}
    tables = defaultdict(list)
    for panel in ("fresh", "archive"):
        contrasts(tables, panel, roster)
    controls(tables, models)
    return dict(tables)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("s1_summary", "s4_verified", "output"):
        parser.add_argument(arg, type=Path)
    a = parser.parse_args()
    tables = analyze(json.loads(a.s1_summary.read_bytes()), json.loads(a.s4_verified.read_bytes()))
    a.output.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        with (a.output / (name+".csv")).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(name, len(rows))


if __name__ == "__main__":
    main()
