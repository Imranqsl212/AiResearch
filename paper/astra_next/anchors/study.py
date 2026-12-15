"""Extend the V2 finite table without assuming random missingness or stable repeated calls."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from ...astra.stat import CONFIG, TASKS, read_panel
from ..record import check, digest, dump

HERE = Path(__file__).resolve().parent
HASHES = {"plan.json": "60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3",
          "responses.jsonl": "f52a591c3840003b01b30f429e037053731af0281b7ed95d5e6647711d88fb52"}
C1, C9, O1, O9 = "current10", "current90", "other10", "other90"
SIGN = {C1: -1, C9: 1, O1: 1, O9: -1}
EXTREMES = list(SIGN)
ACROSS = ("current50", "other50")
NAMES = ("Luna low", "Luna high", "Sol low", "Sol high")
FORMS = ("complete", "neutral", "original_low", "original_high", "union", "equal_history", "factorial")


def archive():
    table, scope = read_panel()
    check(all(scope["sha256"][f] == h for f, h in HASHES.items()), "archive")
    return table


def follow(row, model):
    return int(row["choose"][model] == row["producer"])


def line(text, prefix):
    lines = [x for x in text.splitlines() if x.startswith(prefix)]
    check(len(lines) == 1, "line count")
    return lines[0]


def transported(z, donor):
    """Synthesize only an absent prompt, never an answer. No new requests."""
    prefix = z["runner"]+" executed:  "
    original = line(z["prompt"], prefix)
    new = line(donor["prompt"], prefix)
    check(z["runner"] == donor["runner"] and z["history"] == donor["history"], "context")
    check(z["prompt"].count(original) == 1 and sum(a != b for a, b in zip(original, new, strict=True)) == 4,
          "neutral to extreme")
    # At each extreme at least one card can produce the anchored display for this target.
    cards = [i+1 for i, bit in enumerate(donor["decks"]["current"])
             if bit == (z["target"] == z["producer"])]
    check(len(cards) in (1, 9), "compatible card")
    return z["prompt"].replace(original, new), cards


def make_grid(table, model):
    grid = {}
    anchors = []
    texts = {}
    by_slot = {}
    expanded = set()
    for history, cells in sorted(table.items()):
        for s, p in product("AB", repeat=2):
            grid[history, s, p] = {}
        for c in EXTREMES:
            for r in cells[c]:
                key = (history, r["start"], r["producer"])
                check(c not in grid[key] and r["prompt"] not in texts, "ambiguous extreme key")
                grid[key][c] = follow(r, model)
                texts[r["prompt"]] = (key, c)
                by_slot[history, r["start"], r["target"], c] = r
    check(len(texts) == len(by_slot) == 512, "unique extreme slots")
    for history, cells in sorted(table.items()):
        for z in sorted(cells["current50"], key=lambda r: (r["start"], r["target"])):
            s, t, p = z["start"], z["target"], z["producer"]
            key = history, s, p
            y = grid[key]
            alt, = [r for r in cells["other50"] if (r["start"], r["target"]) == (s, t)]
            check(z["prompt"] == alt["prompt"] and z["producer"] == alt["producer"], "neutral pair")
            check(all(by_slot[history, s, t, c]["producer"] == p for c in (O1, O9)), "control anchor")
            item = dict(task=history[0], history=history[1], start=s, target=t, producer=p,
                        same=s == t, agrees=p == t, y=y,
                        middle=[follow(r, model) for r in (z, alt)], status={}, prompts={})
            for c in (C1, C9):
                donor = by_slot[history, s, t, c]
                prompt, cards = transported(z, donor)
                check(prompt not in expanded, "duplicate intervention")
                expanded.add(prompt)
                if donor["producer"] == p:
                    check(prompt == donor["prompt"] and z["card"] in cards, "direct endpoint")
                    kind = "original"
                else:
                    check(z["card"] not in cards and ((c == C1) == (p == t)), "nesting")
                    kind = "same_text" if c in y else "absent"
                check(texts.get(prompt) == ((key, c) if c in y else None), "substitution")
                item["status"][c] = kind
                item["prompts"][c] = digest(prompt)
            check("original" in item["status"].values(), "no nested endpoint")
            anchors.append(item)
    check(len(anchors) == 128 and len(grid) == 256 and len(expanded) == 256, "roster")
    check(Counter(s for r in anchors for s in r["status"].values()) ==
          {"original": 146, "same_text": 58, "absent": 52}, "slot pattern")
    return grid, anchors


def contrast(y):
    return sum(s * y[k] for k, s in SIGN.items())


def extreme(y, upper):
    return contrast({c: y.get(c, int((s == 1) == upper)) for c, s in SIGN.items()})


def counts(grid, kind):
    filter_by = {"complete": set(EXTREMES), "neutral": {O1, O9},
                 "original_low": {C1}, "original_high": {C9},
                 "union": set(), "equal_history": set(), "factorial": set()}
    subset = {k: y for k, y in grid.items() if (y or kind == "factorial") and filter_by[kind] <= y.keys()}
    h = Counter(k[0] for k in subset)
    weights = {k: 4//h[k[0]] if kind == "equal_history" else 1 for k in subset}
    if kind == "equal_history":
        check(set(h.values()) <= {2, 4}, "history multiplicity")
    return dict(contexts=len(subset), histories=len(h), denominator=sum(weights.values()),
                missing=sum(4-len(y) for y in subset.values()),
                **{name: sum(weights[k]*extreme(y, high) for k, y in subset.items())
                   for name, high in (("lo", False), ("hi", True))})


def sign(r, outcome):
    if outcome == "follow":
        return 1
    check(outcome == "correct", "outcome")
    return 1 if r["agrees"] else -1


def components(anchors, outcome="follow", control=True):
    """A finite linear functional with known, absent and same-text replacement cells."""
    total = up = down = pos = neg = 0
    for r in anchors:
        for c, coefficient in SIGN.items():
            if not control and c in (O1, O9):
                continue
            coef = sign(r, outcome)*coefficient
            cell = r["status"].get(c, "original")
            if cell == "absent":
                pos += coef == 1
                neg += coef == -1
            else:
                total += coef*r["y"][c]
                if cell == "same_text":
                    # A replacement can change the total in just one direction.
                    delta = coef*(1-2*r["y"][c])
                    up += delta == 1
                    down += delta == -1
    return dict(n=len(anchors), lo=total-neg, hi=total+pos, expand_lo=down, expand_hi=up)


def bounds(group, budget=0):
    check(type(budget) is int and budget >= 0, "repeat budget")
    return [group["lo"]-min(budget, group["expand_lo"]), group["hi"]+min(budget, group["expand_hi"])]


def cost(group, value):
    if not bounds(group, 10**6)[0] <= value <= bounds(group, 10**6)[1]:
        return None
    return max(0, group["lo"]-value, value-group["hi"])


def joint(layers, d, z):
    """Least number of same-text departures needed for a specified joint pair."""
    if (d+z) % 2:
        return None
    a = cost(layers["plus"], (d+z)//2)
    b = cost(layers["minus"], (d-z)//2)
    return a+b if None not in (a, b) else None


def region(anchors, control=True):
    layers = {name: components([r for r in anchors if r["agrees"] == status], control=control)
              for name, status in (("plus", True), ("minus", False))}
    return dict(n=len(anchors), layers=layers, **{key: components(anchors, key, control)
                                                 for key in ("follow", "correct")})


def fill(anchors, action):
    check(action in (0, 1), "binary completion")
    v = Counter()
    for r in anchors:
        u = {c: r["y"].get(c, action) for c in SIGN}
        v["falling"] += u[C9] < u[C1]
        part = "preserve" if r["same"] else "repair"
        for suffix, count in [("", contrast(u)), ("_current", u[C9]-u[C1])]:
            v["follow"+suffix] += count
            v[part+suffix] += sign(r, "correct")*count
            v["correct"+suffix] += sign(r, "correct")*count
    return dict(v)


def ordered(anchors, middles):
    """Require both extremes to bracket each listed neutral decision."""
    possible = []
    conflicts = 0
    for r in anchors:
        y = r["y"]
        alt = [b-a for a, b in product((0, 1), repeat=2)
               if a == y.get(C1, a) and b == y.get(C9, b) and a <= b
               and all(a <= r["middle"][i] <= b for i in middles)]
        conflicts += int(not alt)
        possible.append((r, alt))
    out = dict(incompatible=conflicts, n=len(anchors))
    if not conflicts:
        for label, same in (("all", None), ("preserve", True), ("repair", False)):
            selected = [(r, alt) for r, alt in possible if same is None or r["same"] == same]
            result = {"n": len(selected)}
            for outcome in ("follow", "correct"):
                for adjusted in (False, True):
                    result[outcome+("" if adjusted else "_current")] = [
                        sum(fn(sign(r, outcome)*(move+adjusted*(r["y"][O1]-r["y"][O9])) for move in alt)
                            for r, alt in selected) for fn in (min, max)]
            out[label] = result
    return out


def subgroup(anchors):
    return dict(adjusted=region(anchors), current=region(anchors, control=False),
                invert=fill(anchors, 0), copy=fill(anchors, 1))


def evaluate(grid, a):
    check(sum(r["same"] for r in a) == 64 and sum(r["agrees"] for r in a) == 56, "neutral balance")
    grid_result = {k: counts(grid, k) for k in FORMS}
    full = subgroup(a)
    lo, hi = bounds(full["adjusted"]["follow"])
    check([lo, hi] == [grid_result["neutral"][k] for k in ("lo", "hi")], "neutral bounds")
    x, y = full["invert"], full["copy"]
    check(x["follow"] == y["follow"] and x["correct"]-y["correct"] == 52, "equal contrast")
    check(all(x[k]-y[k] == 26 for k in ("repair", "preserve")), "both start classes")
    for z in (x, y):
        check(joint(full["adjusted"]["layers"], z["follow"], z["correct"]) == 0, "unattainable")
    parts = {"all": full}
    for name, state in (("preserve", True), ("repair", False)):
        parts[name] = subgroup([r for r in a if r["same"] == state])
    grid_subsets = {}
    for task in TASKS:
        for prefix, eq in (("only_", True), ("omit_", False)):
            keep = {k: v for k, v in grid.items() if (k[0][0] == task) == eq}
            subset = [r for r in a if (r["task"] == task) == eq]
            grid_subsets[prefix+task] = {field: counts(keep, field) for field in FORMS}
            parts[prefix+task] = subgroup(subset)
    ordering = {key: ordered(a, i) for key, i in
                [("endpoints", ()), ("C5", (0,)), ("O5", (1,)), ("both", (0, 1))]}
    return dict(grid=grid_result, grid_subsets=grid_subsets, neutral=parts, monotonicity=ordering,
                sensitivity=[dict(b=b, **{f: bounds(full["adjusted"][f], b)
                                           for f in ("follow", "correct")}) for b in range(59)])


def analyze():
    data = archive()
    summary = {}
    ledger = []
    for model in CONFIG:
        grid, a = make_grid(data, model)
        summary[model] = evaluate(grid, a)
        ledger.extend(dict(profile=model, **r) for r in a)
    return summary, ledger


def verify(summary, ledger):
    """Two separately implemented historical readers and two different optimizers."""
    import csv
    import io
    from ..anchor_audit import audit as text
    from ..slot_audit import check as slots

    def label(name):
        return "Luna" if name == "gpt-6-luna" else {"gpt-6.2-sol": "Sol"}[name]

    keys = dict(zip(FORMS, ("Quartets", "O anchor", "C1 anchor", "C9 anchor", "Union",
                            "History union", "Factorial"), strict=True))
    independent = text.audit()
    check(text.markdown(independent)+"\n" == (HERE.parent/"anchor_audit/readout.md").read_text(), "text report")
    n_bounds = 0
    for name, v in independent["settings"].items():
        model, effort = name.split()
        for tag, field in keys.items():
            actual = summary[label(model)+"_"+effort]["grid"][tag]
            expected = dict(v["bounds"][field])
            expected["lo"] = expected.pop("lower")
            expected["hi"] = expected.pop("upper")
            check(actual == expected, "public reconstruction "+name+" "+tag)
            n_bounds += 1
    target = io.StringIO()
    csv.writer(target, lineterminator="\n").writerows(slots.rows())
    check(target.getvalue() == (HERE.parent/"slot_audit/bounds.csv").read_text(), "budget report")
    n_sets = n_points = 0
    for (alias, level), panel in slots.panels().items():
        k = label(alias)+"_"+level
        alt = slots.reconstruct(panel)
        for stance, same in (("all", None), ("preserve", True), ("repair", False)):
            for aligned in (None, True, False):
                rows = [r for r in ledger if r["profile"] == k and (same is None or r["same"] == same)
                        and (aligned is None or r["agrees"] == aligned)]
                a = [z for z in alt if (stance == "all" or z.initial == stance)
                     and (aligned is None or z.align == (1 if aligned else -1))]
                layers = region(rows)
                if aligned is None:
                    check(layers == summary[k]["neutral"][stance]["adjusted"], "partition drift")
                direct = slots.attainable(a)
                lo, hi = bounds(layers["layers"]["plus"], 58)
                down, up = bounds(layers["layers"]["minus"], 58)
                derived = {(p+m, p-m): joint(layers["layers"], p+m, p-m)
                           for p in range(lo, hi+1) for m in range(down, up+1)}
                check(direct == derived, "joint attainable actions and costs")
                for b in range(59):
                    observed = slots.project(direct, b)
                    check(list(observed[:4]) == bounds(layers["follow"], b)+bounds(layers["correct"], b),
                          "budget bounds")
                    if aligned is None:
                        check(observed[-1] == "-0+", "improper sign set")
                n_sets += 1
                n_points += len(direct)
    check((n_sets, n_bounds) == (36, 28), "coverage")
    return dict(public_tables=n_bounds, joint_groups=n_sets, attainable_pairs=n_points,
                budget_cells=n_sets*59)


def bracket(v):
    return "["+str(v[0])+", "+str(v[1])+"]"


def tables(summary, audit):
    doc = ["# Completing the same-display comparisons", "",
           "Each entry below is an integer numerator or an interval of integer numerators. "
           "Divide by the listed denominator and multiply by 100 for percentage points. "
           "A contrast is a difference of changes. Its magnitude can exceed 100 points. "
           "The bounds hold the recorded actions fixed. "
           "See the [definitions and interpretation](README.md).", ""]

    def table(header, rows):
        for r in (header, ["---"]*len(header), *rows):
            check(len(r) == len(header), "table columns")
            doc.append("| "+" | ".join(map(str, r))+" |")
        doc.append("")

    def visible():
        for g, name in zip(FORMS, ("Complete", "Neutral", "C1", "C9", "Union",
                                  "Equal history", "Factorial"), strict=True):
            c = summary[CONFIG[0]]["grid"][g]
            limits = [bracket([summary[m]["grid"][g][t] for t in ("lo", "hi")]) for m in CONFIG]
            yield [name, c["histories"], c["contexts"], c["missing"], c["denominator"], *limits]

    doc.extend(["## Which contexts are included?", ""])
    table(["Set", "Histories", "Contexts", "Gaps", "Divide by", *NAMES], visible())
    doc.extend(["## Same text under a different hidden request", "",
                "Bounds use all 128 neutral slots. The budget limits the number of substitutions that "
                "may change the action, among 58 identical user texts. The 52 absent cells stay unrestricted. "
                "D measures following the producer. Z measures satisfying the neutral slot's hidden request. "
                "Each includes the subtraction for the other runner. The two ranges are marginal.", ""])
    table(["Setting", "Allowed changes", "D /128", "Z /128"],
          ([name, b, bracket(d["follow"]), bracket(d["correct"])]
           for k, name in zip(CONFIG, NAMES) for b in (0, 1, 5, 10, 20, 40, 58)
           for d in [summary[k]["sensitivity"][b]]))
    doc.extend(["## Two completions per setting", "",
                "Use the observed choice for every observed text. On the 52 unseen messages complete "
                "every response by inverting or every response by copying. No model answered those messages. "
                "The first three columns after the rule use C9 minus C1 alone. The next three subtract "
                "the corresponding O9 minus O1 change. Fall counts current pairs changing from following "
                "to inversion, out of 128.", ""])
    table(["Setting", "Fill", "Follow /128", "Preserve /64", "Repair /64", "D /128", "P adj /64",
           "R adj /64", "Fall"], ([name, rule, *[v[x] for x in ("follow_current", "preserve_current",
                                                "repair_current", "follow", "preserve", "repair", "falling")]]
                                  for k, name in zip(CONFIG, NAMES) for rule in ("invert", "copy")
                                  for v in [summary[k]["neutral"]["all"][rule]]))
    doc.extend(["## Sensitivity to endpoint ordering", "",
                "Require nondecreasing following between C1 and C9. Optionally put C5, O5 or both observed "
                "neutral answers between them. C5 and O5 may differ from each other. Incompatible counts "
                "are out of 128. With even one conflict the assumed restriction is infeasible for this "
                "setting. Ranges are shown for the current runner alone.", ""])
    def ordered_rows():
        for k, name in zip(CONFIG, NAMES):
            for key, r in summary[k]["monotonicity"].items():
                yield [name, key, r["incompatible"], *[
                    bracket(r[term][which]) if not r["incompatible"] else "infeasible"
                    for term, which in (("all", "follow_current"), ("preserve", "correct_current"),
                                        ("repair", "correct_current"))]]
    table(["Setting", "Constraint", "Conflicts", "Follow /128", "Preserve /64", "Repair /64"], ordered_rows())
    doc.extend(["## Leave one interface out", "",
                "These are producer bounds at the neutral anchor. All 96 remaining slots contribute. "
                "Each range uses either no disagreements on the observed texts or unrestricted imputation.", ""])
    table(["Omitted", "Budget", *NAMES],
          ([name, b, *[bracket(bounds(summary[k]["neutral"]["omit_"+name]["adjusted"]["follow"], b))
                        for k in CONFIG]] for name in TASKS for b in (0, 58)))
    doc.extend(["## Cross-check", "",
                f"The text reconstruction matched all {audit['public_tables']} context summaries. "
                f"Across {audit['joint_groups']} groups the minimum substitution costs match "
                f"for all {audit['attainable_pairs']:,} attainable pairs. The budget audit checked "
                f"{audit['budget_cells']:,} projections. Intermediate records are available in "
                "[the slot index](cells.jsonl) and [the numeric results](results.json).", ""])
    return "\n".join(doc)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    opt = parser.parse_args()
    data, ledger = analyze()
    checked = verify(data, ledger)
    outputs = {"table.md": tables(data, checked),
               "results.json": json.dumps(dict(settings=data, archive=HASHES, checks=checked),
                                          indent=2, sort_keys=True)+"\n",
               "cells.jsonl": "".join(dump(r)+"\n" for r in ledger)}
    for name, value in outputs.items():
        if opt.write:
            (HERE/name).write_text(value)
        check((HERE/name).read_text() == value, "changed "+name)
    print(checked)
