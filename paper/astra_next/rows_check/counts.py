"""Finite comparisons on independently decoded histories and replies."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import combinations

from .history import ARMS
from .receipts import answer
from .records import require


class Trial:
    def __init__(self, history, end):
        self.h = history
        self.end = end
        self.y = answer(end) if end is not None else None
        self.pred = history.guesses


def overlap(trials, *, partial=False):
    """Index sets keep invalid deliveries distinct from unobserved assignments."""
    keys = ("simple", "shared", "constant")
    present = {i for i, t in enumerate(trials) if t.end is not None}
    missing = len(trials) - len(present)
    invalid = sum(trials[i].y is None for i in present)
    hit = {k: {i for i in present if trials[i].pred[k] == trials[i].y} for k in keys}
    if partial:
        out = {"assigned": len(trials), "received": len(present), "missing": missing,
               "match_bounds": {k: [len(v), len(v) + missing] for k, v in hit.items()}}
    else:
        require(not missing, "withhold point estimates for incomplete tables")
        out = {"n": len(trials), **{k: len(v) for k, v in hit.items()}}
    out["invalid"] = invalid
    for left, right in combinations(keys, 2):
        differing = {i for i, t in enumerate(trials) if t.pred[left] != t.pred[right]}
        a, b = hit[left], hit[right]
        delta = len(a) - len(b)
        counts = {"gain": len(a - b), "loss": len(b - a), "both": len(a & b),
                  "neither": len(present - (a | b)), "disagree": len(differing)}
        if partial:
            radius = len(differing - present)
            counts.update(missing_disagree=radius, net_bounds=[delta - radius, delta + radius])
        else:
            counts["net"] = delta
        out[f"{left}_minus_{right}"] = counts
    return out


def bounds(histories, ends):
    """After disposition only. Caller verifies the prefix and pads its missing suffix with None."""
    require(len(histories) == len(ends) == 2047 and len({h.profile for h in histories}) == 1,
            "expected a complete single-profile roster")
    missing = False
    for h, e in zip(histories, ends, strict=True):
        if e is None:
            missing = True
        else:
            require(not missing and h.wire == e["request_sha256"], "wrong delivery prefix")
    rows = [Trial(h, e) for h, e in zip(histories, ends, strict=True) if h.primary]
    require(len(rows) == 360, "primary sample")
    return {"profile": rows[0].h.profile, **overlap(rows, partial=True)}


def decisions(trials):
    letters = Counter(t.y for t in trials)
    n = len(trials)
    wins = ties = credit = 0
    for t in trials:
        b = t.h.active.bit_count()
        a = 10 - b
        ties += a == b
        value = {"A": a, "B": b, None: 0}[t.y]
        credit += value
        wins += value > 5
    return {"n": n, "A": letters["A"], "B": letters["B"], "invalid": letters[None],
            "eligible": n - ties, "ties": ties, "lower_risk": wins,
            "expected_correct_numerator": credit, "expected_correct_denominator": 10 * n}


def transitions(pairs):
    cells = dict.fromkeys(("AA", "AB", "BA", "BB", "invalid"), 0)
    for left, right in pairs:
        cells["invalid" if None in (left.y, right.y) else left.y + right.y] += 1
    return {**cells, "n": sum(cells.values()), "net": cells["AB"] - cells["BA"]}


def controls(views):
    """Pair positions and complements as integer coordinates, most significant bit first."""
    layers = [[x for x in range(1024) if x.bit_count() == j] for j in range(11)]
    curves, balanced, contrasts, positions = {}, {}, {}, {}
    effects = {}
    for arm, table in views.items():
        curves[arm] = {}
        proportions = []
        for q, masks in enumerate(layers):
            group = [table[m] for m in masks]
            cell = decisions(group)
            pairs = transitions(combinations(group, 2))
            cell["within_q"] = {"same": pairs["AA"] + pairs["BB"],
                                "different": pairs["AB"] + pairs["BA"], "invalid": pairs["invalid"]}
            curves[arm][str(q)] = cell
            proportions.append(Fraction(cell["B"], cell["n"]))
        low, high = sum(proportions[:5]) / 5, sum(proportions[-5:]) / 5
        effects[arm] = high - low
        balanced[arm] = {"low": str(low), "high": str(high), "high_minus_low": str(high - low)}

        def complements(indices):
            return transitions((table[m], table[1023 - m]) for m in indices)

        contrasts[arm] = {
            "non_ties": complements(m for m in table if m.bit_count() < 5),
            "ties": complements(m for m in layers[5] if m < 512),
            "by_low_q": {str(q): complements(layers[q]) for q in range(5)}}
        positions[arm] = {}
        for j in range(10):
            bit = 512 >> j
            pairs = ((table[m], table[m + bit]) for m in table if not m & bit)
            positions[arm][str(j + 1)] = transitions(pairs)
    balanced["active_minus_unrelated"] = str(effects["active"] - effects["unrelated"])
    equal = {str(q): transitions((views["unrelated"][m], views["active"][m]) for m in layer)
             for q, layer in enumerate(layers)}
    net = contrasts["active"]["non_ties"]["net"] - contrasts["unrelated"]["non_ties"]["net"]
    return {"curves": curves, "equal_q_B": balanced, "equal_mask": equal,
            "active_minus_unrelated_net": net, "complements": contrasts, "by_position": positions}


def timing(trials):
    ends = [t.end for t in trials]
    return {"calls": len(trials), "invalid": sum(t.y is None for t in trials),
            "length": sum(e["finish"] == "length" for e in ends),
            "input_tokens": sum(e["input_tokens"] for e in ends),
            "output_tokens": sum(e["output_tokens"] for e in ends),
            "reaches_context": sum(e["input_tokens"] + e["output_tokens"] >= 2048 for e in ends),
            "client_us": sum(round(Decimal(str(e["seconds"])) * 1000000) for e in ends),
            "first_start": ends[0]["started_utc"], "last_finish": ends[-1]["finished_utc"]}


def summarize(histories, receipts):
    trials = [Trial(h, end) for h, end in zip(histories, receipts, strict=True)]
    require(len(trials) == 2047 and all(t.end is not None for t in trials), "incomplete deliveries")
    anchor, = [t for t in trials if t.h.anchor]
    views = {arm: {getattr(t.h, arm): t for t in trials if t.h.arm == arm} for arm in ARMS}
    views["unrelated"][anchor.h.unrelated] = anchor
    require(all(set(v) == set(range(1024)) for v in views.values()), "incomplete coordinate table")
    active = list(views["active"].values())
    original = [t for t in active if t.h.original is not None]
    primary = [t for t in active if t.h.primary]
    require(len(original) == 60 and len(primary) == 360, "bad primary denominator")
    focus = overlap(primary)
    focus.update(decisions=decisions(primary), strictly_better=focus["simple_minus_constant"]["net"] > 0,
                 exact=focus["simple"] == len(primary),
                 by_q={str(q): overlap([t for t in primary if t.h.active.bit_count() == q]) for q in (4, 6)},
                 otherwise=overlap([t for t in primary if t.pred["constant"] == t.pred["simple"]]),
                 on_trigger=overlap([t for t in primary if t.pred["constant"] != t.pred["simple"]]))
    groups = {"physical": trials, "active": active, "original": original,
              "unrelated": list(views["unrelated"].values()),
              "other_q": [t for t in active if t.h.active.bit_count() not in (4, 6)]}
    usage = {"total": timing(trials), "by_round": [timing(trials[i:i+128]) for i in range(0, 2047, 128)],
             "by_dispatch_arm": {a: timing([t for t in trials if t.h.arm == a]) for a in ARMS}}
    return {"primary": focus, "agreement": {k: overlap(v) for k, v in groups.items()},
            "physical": decisions(trials), "arm_rates": {a: decisions(groups[a]) for a in ARMS},
            "anchor": {"answer": anchor.y, "active_mask": f"{anchor.h.active:010b}",
                       "unrelated_mask": f"{anchor.h.unrelated:010b}"},
            "usage": usage, **controls(views)}


def repeat_counts(pairs):
    rows = list(pairs)
    letters = [(answer(a), answer(b)) for a, b in rows]
    valid = [(a, b) for a, b in letters if None not in (a, b)]
    return {"n": len(rows), "distinct": len({a["request_sha256"] for a, _ in rows}),
            "valid": len(valid), "invalid": len(rows) - len(valid),
            "same_letter": sum(a == b for a, b in valid),
            "different_letter": sum(a != b for a, b in valid),
            "same_text": sum(a["response"].encode() == b["response"].encode() for a, b in rows),
            "same_input_tokens": sum(a["input_tokens"] == b["input_tokens"] for a, b in rows)}


def repeats(study, replies, p):
    current = {h.wire: (h, e) for h, e in zip(study.histories[p], replies["rows_" + p], strict=True)}
    grouped = defaultdict(list)
    distinct, main, all_pairs = {}, [], []
    for wave, roster in study.references.items():
        if not wave.endswith("_" + p):
            continue
        for row, old in zip(roster.rows, replies[wave], strict=True):
            wire = row["request_sha256"]
            if wire not in current:
                continue
            h, recent = current[wire]
            pair = (old, recent)
            arm = row["meta"].get("arm", "reissue")
            grouped[wave + "." + arm].append(pair)
            all_pairs.append(pair)
            if wave == "panel_" + p:
                if h.original is None:
                    distinct.setdefault(wire, pair)
                elif arm == "raw":
                    require(row["meta"]["row"] == h.original, "panel assignment mismatch")
                    main.append(pair)
    require(len(main) == 60 and len(distinct) == 7 and len(all_pairs) == {"g": 154, "t": 132}[p],
            "repeat coverage")
    return {"original": repeat_counts(main), "other_distinct": repeat_counts(distinct.values()),
            "all_occurrences": repeat_counts(all_pairs),
            "by_source": {k: repeat_counts(v) for k, v in grouped.items()}}
