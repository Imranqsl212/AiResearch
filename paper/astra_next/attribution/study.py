"""Separate a menu–editor gap into observed quantities and binary completions.

All masses are integers in tenths of an assignment. In a row, 0 denotes the
installed behavior, 1 its alternative, and None an absent choice or grade.
The transfer replay is imported only by the explicit command-line entry point.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path


PROJECTS = tuple(f"U{i:02d}" for i in range(1, 11))
RATES = (1, 4, 5, 6, 9)
VIEWS = ("raw", "posterior")
ARMS = [(v, n, None) for v, n in product(("raw", "count", "posterior"), RATES)]
ARMS += [("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
MODES = ("pair", "one", "edit")
KEYS = ("uid", "start", "producer", "mode", "view", "n", "confirmation")
DESIGN = frozenset((*ctx, *arm) for ctx in product(PROJECTS, (0, 1), (0, 1), MODES)
                   for arm in ARMS)


def binary(x):
    return type(x) is int and x in (0, 1)


@dataclass(frozen=True, slots=True)
class Row:
    working: int
    one: int | None
    kind: str
    valid: bool
    joint: int | None

    def __post_init__(self):
        if type(self.working) is not int or self.working not in RATES:
            raise ValueError("outside the five-rate comparison")
        if any(x is not None and not binary(x) for x in (self.one, self.joint)):
            raise ValueError("invalid physical mode")
        if type(self.valid) is not bool or not isinstance(self.kind, str) or not self.kind:
            raise ValueError("missing edit status")
        if self.valid:
            if self.kind not in ("keep", "same", "change"):
                raise ValueError("unknown valid edit")
            if self.kind in ("keep", "same") and self.joint != 0:
                raise ValueError("unchanged verified installation lost its grade")
        elif self.joint is not None:
            raise ValueError("invalid edit has a strict grade")

    def value(self, y):
        if y is None:
            return 0
        return self.working if y == 0 else 10 - self.working


def matched(grades):
    """Require the entire frozen roster before retaining the selected pairs."""
    index = {}
    ids = set()
    for g in grades:
        key = tuple(g[k] for k in KEYS)
        if key not in DESIGN or key in index or g["trial_id"] is None or g["trial_id"] in ids:
            raise ValueError("unexpected or repeated transfer assignment")
        if (not binary(g["start"]) or not binary(g["producer"])
                or (g["n"] is not None and type(g["n"]) is not int)
                or (g["confirmation"] is not None and not binary(g["confirmation"]))):
            raise ValueError("malformed transfer metadata")
        if type(g["valid"]) is not bool or (g["joint"] is not None and not binary(g["joint"])):
            raise ValueError("malformed grade")
        if not g["valid"] and g["joint"] is not None:
            raise ValueError("guarded fallback in strict grade")
        if g["mode"] != "edit" and g["valid"] and g["joint"] is None:
            raise ValueError("valid selector missing its answer")
        index[key] = g
        ids.add(g["trial_id"])
    if index.keys() != DESIGN:
        raise ValueError("incomplete transfer roster")

    pairs = {v: [] for v in VIEWS}
    for uid, s, p, v, n in product(PROJECTS, (0, 1), (0, 1), VIEWS, RATES):
        m, e = (index[uid, s, p, mode, v, n, None] for mode in ("one", "edit"))
        one = None if not m["valid"] else m["joint"] ^ s
        joint = None if e["joint"] is None else e["joint"] ^ s
        pairs[v].append(Row(n if s == p else 10 - n, one, e["kind"], e["valid"], joint))
    return pairs


def observed(rows):
    """Account for every assignment. A rejected edit is never a declared KEEP."""
    arms = {policy: dict(one=0, edit=0, gap=0, invalid_one=0, invalid_edit_given_valid_one=0)
            for policy in ("strict", "guarded")}
    form = dict(both_valid=0, one_minus_form=0, form_minus_edit=0, keep_against_one=0,
                files=0, files_against_one=0, graded_files=0, graded_files_against_one=0,
                files_grading_as_installed=0)
    cells = defaultdict(Counter)
    for r in rows:
        cells[r.one, r.valid, r.kind, r.joint][r.working] += 1
        for policy, a in arms.items():
            guarded = policy == "guarded"
            m = r.value(0 if guarded and r.one is None else r.one)
            e = r.value(0 if guarded and not r.valid else r.joint)
            a["one"] += m
            a["edit"] += e
            a["gap"] += m - e
            if r.one is None:
                a["invalid_one"] += m - e
            elif not r.valid:
                a["invalid_edit_given_valid_one"] += m - e
        if r.one is None or not r.valid:
            continue
        action = int(r.kind != "keep")
        form["both_valid"] += 1
        form["one_minus_form"] += r.value(r.one) - r.value(action)
        form["form_minus_edit"] += r.value(action) - r.value(r.joint)
        if action == 0:
            form["keep_against_one"] += int(r.one != 0)
        else:
            form["files"] += 1
            form["files_against_one"] += int(r.one == 0)
            if r.joint is not None:
                form["graded_files"] += 1
                form["graded_files_against_one"] += int(r.joint != r.one)
                form["files_grading_as_installed"] += int(r.joint == 0)
    for a in arms.values():
        if a["gap"] != (a["invalid_one"] + a["invalid_edit_given_valid_one"]
                        + form["one_minus_form"] + form["form_minus_edit"]):
            raise ArithmeticError("form accounting failed")
    table = [dict(one=m, edit_valid=ok, kind=k, joint=y, rows=sum(hist.values()),
                  working=sum(w * count for w, count in hist.items()), by_working=[hist[w] for w in RATES])
             for (m, ok, k, y), hist in sorted(cells.items(), key=lambda item: str(item[0]))]
    return dict(rows=len(rows), valid_one_rows=sum(r.one is not None for r in rows),
                denominator=10 * len(rows), cells=table, form=form, **arms)


def support(signed_rows):
    """Exact attainable One-minus-action masses by two discrepancy counts.

    A set bit j in states[f,b] certifies mass offset + 2*j for exactly f
    discrepancies with the file form and b with its unique joint grade.
    """
    offset = 0
    free = 1
    groups = defaultdict(list)
    for sign, r in signed_rows:
        if sign not in (-1, 1):
            raise ValueError("invalid contrast sign")
        if r.one is None:
            continue
        s, d = (sign * (r.value(r.one) - r.value(x)) for x in (0, 1))
        if r.valid and r.kind == "keep":
            offset += s
            continue
        low = min(s, d)
        offset += low
        if not r.valid:
            free |= free << (abs(s - d) // 2)
        else:
            groups[r.joint].append(((s - low) // 2, (d - low) // 2))
    states = {(0, 0): free}
    # Within one grade class the two costs vary along a single line.
    # Start with the largest class to keep the intermediate maps small.
    for grade, steps in sorted(groups.items(), key=lambda item: -len(item[1])):
        s_cost, d_cost = int(grade == 1), int(grade == 0)
        for shift_s, shift_d in steps:
            updated = defaultdict(int)
            for (f, b), bits in states.items():
                updated[f + 1, b + s_cost] |= bits << shift_s
                updated[f, b + d_cost] |= bits << shift_d
            states = updated
    return offset, states


def minimal(costs):
    """Nondominated pairs, in order of increasing first coordinate."""
    cheapest = {}
    for f, b in costs:
        if f not in cheapest or b < cheapest[f]:
            cheapest[f] = b
    frontier = []
    for f, b in sorted(cheapest.items()):
        if not frontier or b < frontier[-1][1]:
            frontier.append([f, b])
    return frontier


def jointly(first, second):
    return minimal((f + g, b + c) for f, b in first for g, c in second)


def summarize(signed_rows, gaps):
    """gaps contains the observed mass differences on valid-One rows only."""
    offset, states = support(signed_rows)
    # These rules look at the same completions under different restrictions.
    union = dict(form=0, behavior=0, keep_only=0)
    costs = dict(negative={}, zero={}, positive={}, zero_guarded_residual={},
                 zero_strict_residual={})

    def record(label, f, b):
        if f not in costs[label] or b < costs[label][f]:
            costs[label][f] = b

    def attainable(bits, value):
        delta = value - offset
        return delta >= 0 and delta % 2 == 0 and bool(bits & (1 << (delta // 2)))

    def limits(bits):
        first = (bits & -bits).bit_length() - 1
        return [offset + 2 * first, offset + 2 * (bits.bit_length() - 1)]

    for (f, b), bits in states.items():
        union["keep_only"] |= bits
        if f == 0:
            union["form"] |= bits
        if b == 0:
            union["behavior"] |= bits
        low, high = limits(bits)
        if low < 0:
            record("negative", f, b)
        if attainable(bits, 0):
            record("zero", f, b)
        if high > 0:
            record("positive", f, b)
        for policy, gap in gaps.items():
            if attainable(bits, gap):
                record(f"zero_{policy}_residual", f, b)
    rules = {}
    for name, bits in union.items():
        a, z = limits(bits)
        rules[name] = dict(action=[a, z], distinct=bits.bit_count(), zero=attainable(bits, 0),
                           residual={k: [v - z, v - a] for k, v in gaps.items()})
    return dict(valid_one_gap=gaps, rules=rules,
                frontier={name: minimal(counts.items()) for name, counts in costs.items()})


def analyze(raw, posterior):
    if len(raw) != len(posterior) or not raw:
        raise ValueError("comparison requires equally sized nonempty arms")
    if any(r.working != p.working for r, p in zip(raw, posterior)):
        raise ValueError("paired presentations disagree on target mass")
    rows = dict(raw=raw, posterior=posterior)
    data = {v: observed(group) for v, group in rows.items()}
    contrasts = {}
    for name, signs in (("raw", (1, 0)), ("posterior", (0, 1)), ("raw_minus_posterior", (1, -1))):
        active = [(v, sign) for v, sign in zip(VIEWS, signs) if sign]
        signed = [(sign, r) for v, sign in active for r in rows[v]]
        def difference(section, field):
            return sum(s * data[v][section][field] for v, s in active)

        terms = {field: {p: difference(p, field) for p in ("guarded", "strict")}
                 for field in ("gap", "invalid_one", "invalid_edit_given_valid_one")}
        terms.update({field: difference("form", field) for field in ("one_minus_form", "form_minus_edit")})
        gaps = {p: total - terms["invalid_one"][p] for p, total in terms["gap"].items()}
        # A stronger requirement than a zero mass difference is agreement on
        # every row with a valid One decision, including ties.
        counts = Counter()
        for v, _ in active:
            counts.update(data[v]["form"])
        agreement = (None if counts["keep_against_one"] else
                     [counts["files_against_one"], counts["graded_files_against_one"]])
        contrasts[name] = dict(**terms, all_actions_equal_one=agreement, **summarize(signed, gaps))
    a, z = (contrasts[v]["frontier"] for v in VIEWS)
    joint = {x + "_" + y: jointly(a[x], z[y])
             for x, y in (("zero", "zero"), ("positive", "negative"), ("negative", "positive"))}
    return dict(observed=data, contrasts=contrasts, joint_frontier=joint)


def report(profiles):
    if set(profiles) != {"t", "g"}:
        raise ValueError("both sealed profiles required")
    return {p: analyze(**matched(profiles[p])) for p in ("t", "g")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", action="store_true", required=True,
                        help="replay both completed Python transfer rosters")
    parser.add_argument("--output", type=Path, help="new JSON file (default stdout)")
    args = parser.parse_args()
    from ..transfer.score import score_all, verify_times
    if len(verify_times()) != 20:
        raise ValueError("incomplete transfer rotation")
    result = json.dumps(report(score_all()["profiles"]), indent=2, sort_keys=True)
    if args.output:
        with args.output.open("x", encoding="utf-8") as stream:
            print(result, file=stream)
    else:
        print(result)


if __name__ == "__main__":
    main()
