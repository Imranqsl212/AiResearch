"""Supplemental accounting for the proposed issue-display comparison.

No collection or execution. See SWITCHES.md for inputs, conditioning and limits.
Positive gains favor showing the issue. Rates and gains are in unit fractions.
"""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import re
import sys

# The public package places these unchanged reference modules alongside this
# file. In the checkout use the existing source, without keeping a second copy.
_HERE = Path(__file__).resolve().parent
_SOURCE = (_HERE if (_HERE / "contrast.py").is_file() else
           _HERE.parents[1] / "author_review/github/no_experts")
sys.path.insert(0, str(_SOURCE))
try:
    import contrast as c
    import diagnostics
finally:
    sys.path.pop(0)

P, M, I, W, S = c.P, c.M, c.I, c.W, c.S
_BASIS = ("switch_help", "switch_harm", "switch_pass_pass", "switch_fail_fail",
          "stable_pass", "stable_fail", "invalid_help", "invalid_harm", "invalid_tie",
          "opportunity", "valid_opportunity")
_MATCH_RATES = {
    "issue_switch": ("switch", "valid"),
    "help_given_switch": ("switch_help", "switch"),
    "harm_given_switch": ("switch_harm", "switch"),
    "stable_pass": ("stable_pass", "stable"),
    "stable_fail": ("stable_fail", "stable"),
    "test_equivalent": ("switch_equal", "switch"),
    "behavior_change": ("behavior_change", "switch"),
    "unchanged_blind": ("blind", "checked_switch"),
    "blind_given_both_pass": ("blind", "both_pass_switch"),
    "recovered": ("gross_help", "opportunity"),
    "net_realized": ("net", "opportunity"),
    "valid_recovered": ("switch_help", "valid_opportunity"),
}
_ARM_RATES = {
    "order_switch": ("order_switch", "order_valid"),
    "relabel_switch": ("relabel_switch", "relabel_valid"),
    "constant": ("constant", "all_valid"),
    "constant_pass": ("constant_pass", "constant"),
    "constant_fail": ("constant_fail", "constant"),
}


def _values(x):
    return (P, M, I) if x is None else (x,)


def _files(outcomes):
    return product(*((0, 1) if v is None else (v,) for v in outcomes))


def _pair(left, right, p, m):
    loss = {P: p, M: m, I: 1}
    a, b = loss[left], loss[right]
    if I in (left, right):
        event = "invalid_help" if a > b else "invalid_harm" if a < b else "invalid_tie"
    elif left == right:
        event = "stable_fail" if a else "stable_pass"
    elif a == b:
        event = "switch_fail_fail" if a else "switch_pass_pass"
    else:
        event = "switch_help" if a > b else "switch_harm"
    potential = a - min(p, m)
    return tuple(int(key == event) for key in _BASIS[:-2]) + (potential, potential * (left != I))


def _matched(outcomes, choices, old, changed):
    # Once the file outcomes are fixed, equal partial count vectors have
    # identical possible continuations. Combine four paired positions only.
    old_pass = {False} if old is None else {bits == (0, 0) for bits in _files(old)}
    for p, m in _files(outcomes):
        totals = {(0,)*len(_BASIS)}
        for left, right in zip(choices[W], choices[S], strict=True):
            events = {_pair(x, y, p, m) for x, y in product(_values(left), _values(right))}
            totals = {tuple(a+b for a,b in zip(t, e, strict=True))
                      for t,e in product(totals, events)}
        for total in totals:
            r = dict(zip(_BASIS, total, strict=True))
            helpful, harmful = r["switch_help"], r["switch_harm"]
            flip = helpful + harmful
            equal = r["switch_pass_pass"] + r["switch_fail_fail"]
            switched = flip + equal
            stable = r["stable_pass"] + r["stable_fail"]
            gain = helpful + r["invalid_help"]
            loss = harmful + r["invalid_harm"]
            residual = r["invalid_help"] - r["invalid_harm"]
            c.require(sum(total[:-2]) == 4 and gain <= r["opportunity"]
                      and helpful <= r["valid_opportunity"], "matched partition")
            # The same two traces and unchanged verdicts apply at all layouts.
            for differs, both in product((False, True) if changed is None else (changed,), old_pass):
                yield dict(r, valid=stable+switched, stable=stable, switch=switched,
                           switch_equal=equal, verdict_churn=flip, behavior_change=switched*differs,
                           gross_help=gain, gross_harm=loss, loss_churn=gain+loss,
                           invalid_residual=residual, net=helpful-harmful+residual,
                           checked_switch=switched*int(old is not None), both_pass_switch=switched*both,
                           blind_help=helpful*both, blind_harm=harmful*both, blind=flip*both)


def _arm(outcomes, choices):
    for row in product(*map(_values, choices)):
        valid = I not in row
        same = valid and len(set(row)) == 1
        changes = {}
        for axis, edges in c.AXES.items():
            eligible = [(row[i], row[j]) for i,j in edges if I not in (row[i], row[j])]
            changes[axis+"_valid"] = len(eligible)
            changes[axis+"_switch"] = sum(x != y for x,y in eligible)
        for files in _files(outcomes):
            verdict = files[int(row[0] == M)]
            yield dict(changes, all_valid=int(valid), constant=int(same),
                       constant_pass=int(same and verdict == 0),
                       constant_fail=int(same and verdict == 1))


def _pattern(row):
    if None in row:
        return "unknown"
    if I in row:
        return "invalid"
    return "constant" if len(set(row)) == 1 else "variable"


def _stability(actions):
    # A matched issue switch and a new sensitivity to layout are distinct.
    states = [{_pattern(row) for row in product(*map(_values, actions[arm]))}
              for arm in c.ARMS]
    for left, right in product(*states):
        eligible = "invalid" not in (left, right)
        yield dict(eight_valid=int(eligible),
                   withheld_constant=int(eligible and left == "constant"),
                   new_variation=int(left == "constant" and right == "variable"),
                   lost_variation=int(left == "variable" and right == "constant"))


def _support(rows, rates):
    """Retain the joint numerator and denominator values for each future ratio."""
    counts, points = {}, {key: set() for key in rates}
    for row in rows:
        for key, value in row.items():
            lo, hi = counts.get(key, (value, value))
            counts[key] = min(lo, value), max(hi, value)
        for key, (a, b) in rates.items():
            points[key].add((row[a], row[b]))
    return counts, points


def _ratio(parts):
    # At a given accumulated denominator only numerator extremes can attain a
    # final extreme. Future tasks add the same set of options to either.
    extrema = {0: (0, 0)}
    for options in parts:
        next_extrema = {}
        for (d, (lo, hi)), (x, y) in product(extrema.items(), options):
            left, right = next_extrema.get(d+y, (lo+x, hi+x))
            next_extrema[d+y] = min(left, lo+x), max(right, hi+x)
        extrema = next_extrema
    lower = [F(lo,d) for d,(lo,hi) in extrema.items() if d]
    upper = [F(hi,d) for d,(lo,hi) in extrema.items() if d]
    return dict(denominator=(min(extrema), max(extrema)), zero_possible=0 in extrema,
                bounds=(min(lower), max(upper)) if lower else None)


def _aggregate(parts):
    counts = {key: tuple(sum(row[key][i] for row,_ in parts) for i in (0, 1))
              for key in parts[0][0]}
    rates = {key: _ratio(points[key] for _,points in parts) for key in parts[0][1]}
    return dict(counts=counts, rates=rates)


def _report(tasks):
    if not tasks:
        return None
    result = {name: _aggregate([row[name] for row in tasks])
              for name in ("matched", W, S, "stability")}
    planned = 4*len(tasks)
    result["planned"] = planned
    result["per_planned"] = {k: tuple(F(n,planned) for n in bounds)
                             for k,bounds in result["matched"]["counts"].items()}
    result["gain"] = result["per_planned"]["net"]
    return result


def _trace_relation(files, traces):
    c.require(type(traces) in (tuple, list) and len(traces) == 2, "two primary traces")
    for verdict, trace in zip(files, traces, strict=True):
        c.require(trace is None if verdict is None else
                  type(trace) is str and re.fullmatch("[0-9a-f]{64}", trace),
                  "trace must follow the verified primary observation")
    return None if None in traces else traces[0] != traces[1]


def _observations(tasks, changes):
    # Never substitute possible completions for measured switches.
    fields = ("changed_same_verdict", "changed_different_verdict",
              "equal_same_verdict", "equal_different_verdict", "unresolved")
    result = {group: dict.fromkeys(fields, 0)
              for group in ("matched", *(a+"/"+axis for a in c.ARMS for axis in c.AXES))}
    for key, task in tasks.items():
        p, m = task["outcomes"]
        changed = changes[key]
        field = ("unresolved" if changed is None else
                 ("changed" if changed else "equal") + ("_same_verdict" if p == m else "_different_verdict"))
        for group in result:
            result[group][field] += task["counts"][group]["switch"]
    return result


def _coverage(row, cells):
    """Observed fractions only. Do not condition the primary estimate on these subsets."""
    def share(a, b):
        return dict(numerator=a, denominator=b, rate=F(a,b) if b else None)

    resolved = row["switch"] - row["switch_unknown"]
    repeated = row["same_file"] - row["same_unknown"]
    changed = cells["changed_same_verdict"] + cells["changed_different_verdict"]
    c.require(row["switch"] - cells["unresolved"] == resolved, "trace coverage mismatch")
    return dict(planned=row["planned"], switch=share(row["switch"], row["both_valid"]),
                help=share(row["switch_help"], resolved), harm=share(row["switch_harm"], resolved),
                test_equivalent=share(row["switch_tie"], resolved),
                stable_pass=share(row["same_passing"], repeated),
                stable_fail=share(row["same_failing"], repeated),
                behavior_change=share(changed, resolved))


def reduce_panel(locked, outcomes, choices, secondary, traces, *, reasons=None):
    """Use the v1 maps from diagnostics plus primary reduce_test traces per task.

    primary and diagnostics retain the original observations, signs and bounds.
    observed contains only actual valid switches. tasks and panel contain
    marginal identification ranges under all allowed completions.
    """
    primary = c.reduce_panel(locked, outcomes, choices)
    checks = diagnostics.reduce_panel(locked, outcomes, choices, secondary, reasons=reasons)
    c.require(type(traces) is dict and traces.keys() == locked.keys(), "complete trace map")
    supports, changes, tasks = {}, {}, {}
    states = ("unknown", "invalid", "constant", "variable")
    patterns = {state: dict.fromkeys(states, 0) for state in states}
    for key, task in primary["tasks"].items():
        files, actions = task["outcomes"], task["choices"]
        changes[key] = _trace_relation(files, traces[key])
        rows = _matched(files, actions, secondary[key], changes[key])
        summary = {"matched": _support(rows, _MATCH_RATES)}
        for arm in c.ARMS:
            summary[arm] = _support(_arm(files, actions[arm]), _ARM_RATES)
        patterns[_pattern(actions[W])][_pattern(actions[S])] += 1
        summary["stability"] = _support(_stability(actions),
                                        {"new_variation": ("new_variation", "withheld_constant")})
        supports[key] = summary
        tasks[key] = _report([summary])
        c.require(tasks[key]["gain"] == task["bounds"][c.PRIMARY], "task gain mismatch")
    panel = _report(list(supports.values()))
    if panel:
        c.require(panel["gain"] == primary["panel"][c.PRIMARY], "panel gain mismatch")
    observed = _observations(primary["tasks"], changes)
    coverage = {}
    for group, cells in observed.items():
        c.require(sum(cells.values()) == primary["counts"][group]["switch"], "trace partition")
        coverage[group] = _coverage(primary["counts"][group], cells)
    return dict(primary=primary, diagnostics=checks, observed=observed, coverage=coverage, patterns=patterns,
                tasks=tasks, panel=panel)
