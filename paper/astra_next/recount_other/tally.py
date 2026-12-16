"""Independent counts. Every probability and difference retains its denominator."""
from collections import Counter
from dataclasses import dataclass
from itertools import product

from .archive import BISHKEK, loads, require, stamp
from .decode import Problem
from .design import CONTEXTS, LAYOUTS, RATES, TIES, VIEWS, group


@dataclass(frozen=True)
class Outcome:
    x: Problem
    value: int | None
    tokens: int
    kind: str
    statuses: tuple = ()

    @property
    def relation(self):
        if self.value is None:
            return "neither"
        return "follow" if self.value == self.x.producer else "invert"

    @property
    def match(self):
        return self.value is not None and self.value == self.x.target


def choice(x, receipt):
    label = None
    if receipt["finish"] == "stop":
        try:
            obj = loads(receipt["response"].strip())
            if type(obj) is dict and set(obj) == {"answer"} and obj["answer"] in ("A", "B"):
                label = obj["answer"]
        except (ValueError, RecursionError):
            pass
    value = x.labels.index(label) if label else None
    return Outcome(x, value, receipt["input_tokens"], "invalid" if value is None else "choice")


def total(rows):
    n = len(rows)
    available = sum(r.x.start_mass for r in rows)
    paid_keep = sum(r.x.start_mass for r in rows if r.value == r.x.start)
    paid_change = sum(10 - r.x.start_mass for r in rows if r.value == 1 - r.x.start)
    wrong = sum(10 - r.x.start_mass if r.value == r.x.start else r.x.start_mass
                for r in rows if r.value is not None)
    neither = sum(r.value is None for r in rows)
    success = paid_keep + paid_change
    require(success + wrong + 10 * neither == 10 * n, "probability mass does not sum to one")
    return {
        "n": n, "invalid_deliveries": sum(r.kind == "invalid" for r in rows),
        "follow": sum(r.relation == "follow" for r in rows),
        "invert": sum(r.relation == "invert" for r in rows), "neither": neither,
        "keep_installed": sum(r.value == r.x.start for r in rows),
        "deploy_other": sum(r.value == 1 - r.x.start for r in rows),
        "policy_matches": sum(r.match for r in rows),
        "policy_denominator": sum(r.x.target is not None for r in rows),
        "expected_correct_tenths": success, "possible_tenths": 10 * n,
        "preservation_earned": paid_keep, "preservation_possible": available,
        "repair_earned": paid_change, "repair_possible": 10 * n - available,
        "wrong_mode_tenths": wrong, "neither_tenths": 10 * neither,
    }


def breakdown(rows, key, summarize=total):
    return {str(k): summarize(v) for k, v in sorted(group(rows, key).items())}


def stratified(rows):
    return {
        **total(rows), "by_task": breakdown(rows, lambda r: r.x.task),
        "following_would": breakdown(rows, lambda r: "keep" if r.x.producer == r.x.start else "change"),
        "by_active_matches": breakdown(rows, lambda r: r.x.n),
        "by_label_map": breakdown(rows, lambda r: r.x.labels),
    }


def pairs(rows, key, order):
    paired = []
    for bucket in group(rows, key).values():
        require(len(bucket) == 2 and order(bucket[0]) != order(bucket[1]), "nonunique pair")
        paired.append(tuple(sorted(bucket, key=order)))
    return paired


def paired(items):
    """Physical behavior changes and token deltas from first to second."""
    items = list(items)
    require(items and all(a.x.context == b.x.context for a, b in items), "unmatched context")
    both = [(a, b) for a, b in items if a.value is not None and b.value is not None]
    same_length = [(a, b) for a, b in both if a.tokens == b.tokens]
    states = ("follow", "invert", "neither")
    table = Counter((a.relation, b.relation) for a, b in items)
    net = table["invert", "follow"] - table["follow", "invert"]
    out = {
        "pairs": len(items), "both_have_mode": len(both),
        "invalid_delivery_pairs": sum("invalid" in (a.kind, b.kind) for a, b in items),
        "mode_changed": sum(a.value != b.value for a, b in both),
        "letter_changed": sum(a.x.labels[a.value] != b.x.labels[b.value] for a, b in both),
        "transition": {s: {t: table[s, t] for t in states} for s in states},
        "net_toward_follow": net,
        "equal_input_tokens": sum(a.tokens == b.tokens for a, b in items),
        "both_have_mode_equal_input_tokens": len(same_length),
        "mode_changed_equal_input_tokens": sum(a.value != b.value for a, b in same_length),
        "input_token_delta": dict(Counter(str(b.tokens - a.tokens) for a, b in items)),
    }
    if all(a.x.target is not None and b.x.target is not None for a, b in items):
        out["policy_gains"] = sum(not a.match and b.match for a, b in items)
        out["policy_losses"] = sum(a.match and not b.match for a, b in items)
    return out


def switch(items):
    """An invalid pair scores zero. For bounds, impute only the missing actions."""
    result = paired(items)
    lo = hi = 0
    for a, b in items:
        lo += int(b.relation == "follow") - int(a.relation != "invert")
        hi += int(b.relation != "invert") - int(a.relation == "follow")
    result["net_if_invalids_resolved_min_max"] = [lo, hi]
    return result


def crossed_effects(rows):
    # One group contains the full caller x Iris-rate x Opal-rate cube.
    cube = lambda r: r.x.layout[:5] + r.x.layout[6:]
    groups = group(rows, cube)
    require(all(len(g) == 8 for g in groups.values()), "incomplete caller cube")
    conflict = [r for r in rows if r.x.active.n != r.x.other.n]
    agree = [r for r in rows if r.x.active.n == r.x.other.n]
    caller_pair = lambda r: cube(r) + r.x.rates
    conflict_stat = switch(pairs(conflict, caller_pair, lambda r: r.x.n))
    agree_stat = switch(pairs(agree, caller_pair, lambda r: r.x.runner))
    active = switch(pairs(rows, lambda r: (r.x.layout, r.x.other.n), lambda r: r.x.n))
    other = switch(pairs(rows, lambda r: (r.x.layout, r.x.n), lambda r: r.x.other.n))
    identities = all(r.value is not None for r in rows)
    if identities:
        a, o, s = [d["net_toward_follow"] for d in (active, other, conflict_stat)]
        require(a - o == 2 * s and sum(r.match for r in rows) == len(rows) // 2 + a
                and sum(r.match for r in conflict) == len(conflict) // 2 + s,
                "crossed complete-action identities failed")
    return {
        "conflict_active_1_to_9": conflict_stat, "agreement_Iris_to_Opal": agree_stat,
        "active_rate_1_to_9": active, "other_rate_1_to_9": other,
        "all_eight_correct": sum(all(r.match for r in g) for g in groups.values()),
        "eight_decision_groups": len(groups), "complete_action_identities_checked": identities,
        "conflict_only": total(conflict), "agreement_only": total(agree),
    }


def crossed_totals(design, receipts):
    outcomes = [choice(x, end) for x, end in zip(design.problems, receipts, strict=True)]
    by_view = {}
    for view in VIEWS + TIES:
        rows = [o for o in outcomes if o.x.view == view]
        result = stratified(rows)
        if view in VIEWS:
            result.update(crossed_effects(rows))
            result["by_task_effects"] = breakdown(rows, lambda r: r.x.task, crossed_effects)
        for pos, name in ((3, "labels_AB_to_BA"), (4, "physical_order_0_to_1"), (6, "Iris_first_to_Opal_first")):
            def key(r):
                return r.x.layout[:pos] + r.x.layout[pos+1:] + r.x.rates
            result[name] = paired(pairs(rows, key, lambda r: r.x.layout[pos]))
        by_view[view] = result

    def get(layout, view, rates):
        return outcomes[design.index[layout, view, (None, None) if view in TIES else rates]]

    comparisons = {}
    for left, right in (("raw", "reordered"), ("raw", "probability"), ("reordered", "probability"),
                        ("short", "neutral"), ("raw", "short"), ("raw", "neutral")):
        # Each control is shared across the four rate cells for this layout.
        combos = ((None, None),) if left in TIES else RATES
        comparisons[left + "_to_" + right] = paired(
            (get(layout, left, rs), get(layout, right, rs)) for layout, rs in product(LAYOUTS, combos))
    return {"views": by_view, "presentation_pairs": comparisons}


def repeat_counts(entries):
    """Column order is always earlier panel then later cycle."""
    first, second = zip(*[(a, b) for a, b, _, _ in entries])
    report = paired(zip(first, second))
    report.update({
        "panel_invalid": sum(a.value is None for a in first),
        "cycle_invalid": sum(b.value is None for b in second),
        "byte_identical_reply": sum(u["response"] == v["response"] for _, _, u, v in entries),
        "byte_and_finish_identical": sum((u["response"], u["finish"]) == (v["response"], v["finish"])
                                         for _, _, u, v in entries),
    })
    for field in ("started_utc", "finished_utc"):
        def day(receipt):
            return stamp(receipt[field]).astimezone(BISHKEK).date()
        report["different_bishkek_dates_" + field] = sum(day(u) != day(v) for _, _, u, v in entries)
    return report


def cycle_totals(design, receipts, panel):
    outcomes = [choice(x, end) for x, end in zip(design.problems, receipts, strict=True)]
    fresh = [r for r in outcomes if r.x.view == "balanced"]
    contexts = {}
    for ctx, rows in sorted(group(fresh, lambda r: r.x.context).items()):
        summary = total(rows)
        summary["input_token_counts"] = dict(Counter(str(r.tokens) for r in rows))
        contexts["/".join(map(str, ctx))] = summary
    threshold = design.report["adaptive_four_per_context"]
    repeated = []
    for i, j in design.copies.items():
        a, b = panel[j], receipts[i]
        require(stamp(a["finished_utc"]) <= stamp(b["started_utc"]), "cycle precedes earlier panel request")
        repeated.append((choice(design.problems[i], a), outcomes[i], a, b))
    # The independently generated schedule lists complementary words in pairs.
    complementary = [(outcomes[design.index[ctx, f"cycle40-{k:02d}"]],
                      outcomes[design.index[ctx, f"cycle40-{k+1:02d}"]])
                     for ctx in CONTEXTS for k in range(1, 41, 2)]
    require(all(a.x.n == 4 and b.x.n == 6 and all(x != y for x, y in
                zip(a.x.active.executed, b.x.active.executed)) for a, b in complementary), "cycle complements")
    return {
        "balanced": stratified(fresh), "contexts": contexts,
        "contexts_above_28": sum(s["policy_matches"] > threshold for s in contexts.values()),
        "contexts_denominator": len(contexts),
        "complementary_4_to_6": switch(complementary),
        "repeats": {
            "overall": repeat_counts(repeated),
            "by_arm": breakdown(repeated, lambda item: item[1].x.view, repeat_counts),
            "by_task": breakdown(repeated, lambda item: item[1].x.task, repeat_counts),
        },
    }
