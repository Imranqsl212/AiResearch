"""Exploratory diagnostics for one model profile at a time.

These summaries leave the planned decision rules unchanged. The two studies
have different denominators. Aid keeps all assigned decisions, including
misses. Recovery compares strict outcomes on matched launches and separately
bounds what could be observed over the full roster. No model calls or I/O
beyond reading the original experimental design are required.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass

from ..followup import panel_results as scores, recovery
from ..followup.panels import FORMS


def _aid_contrast(pairs):
    """Report the original all-assigned score and corrections among usable pairs."""
    result = scores._contrast(pairs, "numbers", "posterior")
    result["wrong_to_right"] = sum(x.valid and not x.correct and y.correct for x, y in pairs)
    result["right_to_wrong"] = sum(x.correct and y.valid and not y.correct for x, y in pairs)
    return result


def block_diagnostics(answers):
    """Describe the 9/10 and 1/10 aid trials. Values are decoded letters or None.

    A histogram index is the number of correct decisions in a quartet, from
    zero to four. Rows of hit_transition index the numerical condition and
    columns index the posterior condition. The unit for a paired item is one
    fixed site, observation, menu, assignment and rate. A block holds the
    first three fixed and requires success on all four assignment × rate cells.
    Per-case item counts have no prefix. Block counts use the block_ prefix.
    The resampling and deletion summaries describe sensitivity to namespace
    composition for the item contrast, using the original panel method.
    """
    groups = {form: defaultdict(dict) for form in FORMS}
    metadata = {}
    for x in scores._choices("aid", answers):
        m = x.meta
        if m["strength"] != 9:
            continue
        metadata[x.case] = m
        key = x.case, m["shown"], m["menu"]
        slot = m["flip"], m["rate"]
        cells = groups[m["form"]][key]
        if slot in cells or slot not in ((0, 1), (0, 9), (1, 1), (1, 9)):
            raise ValueError("Unexpected aid cell")
        cells[slot] = x.score

    keys = sorted(groups["numbers"])
    if len(keys) != 240 or any(set(group) != set(keys) for group in groups.values()):
        raise ValueError("Unmatched aid blocks")
    histograms = {form: [0] * 5 for form in FORMS}
    valid_histograms = {form: [0] * 5 for form in FORMS}
    transitions = [[0] * 5 for _ in range(5)]
    by_item = defaultdict(list)
    by_block = defaultdict(list)
    for key in keys:
        hits = {}
        blocks = {}
        for form, group in groups.items():
            cells = tuple(group[key].values())
            if len(cells) != 4:
                raise ValueError("Incomplete aid design")
            hits[form] = sum(s.correct for s in cells)
            histograms[form][hits[form]] += 1
            valid = all(s.valid for s in cells)
            if valid:
                valid_histograms[form][hits[form]] += 1
            blocks[form] = scores.Score(hits[form] == 4, valid,
                                        all(s.attempted for s in cells),
                                        all(s.possible for s in cells))
        transitions[hits["numbers"]][hits["posterior"]] += 1
        by_item[key[0]].extend(scores._matched(groups["numbers"][key], groups["posterior"][key]))
        by_block[key[0]].append((blocks["numbers"], blocks["posterior"]))

    cases = []
    for case, m in sorted(metadata.items()):
        if len(by_item[case]) != 16 or len(by_block[case]) != 4:
            raise ValueError("Unexpected site denominator")
        row = dict(case=case, project=m["project"], namespace=m["namespace"],
                   **_aid_contrast(by_item[case]))
        row.update({"block_" + k: v for k, v in _aid_contrast(by_block[case]).items()})
        cases.append(row)
    items = _aid_contrast([p for group in by_item.values() for p in group])
    blocks = _aid_contrast([p for group in by_block.values() for p in group])
    if len(cases) != 60 or items["n"] != 960 or blocks["n"] != 240:
        raise ValueError("Unexpected aid coverage")
    for form in ("numbers", "posterior"):
        counts = histograms[form]
        if sum(k * n for k, n in enumerate(counts)) != items[form] or counts[4] != blocks[form]:
            raise ValueError("Histogram and paired totals disagree")
    return dict(histograms=histograms, valid_histograms=valid_histograms,
                hit_transition=transitions, items=items, blocks=blocks, by_case=cases,
                cases_gained=sum(x["net"] > 0 for x in cases),
                cases_equal=sum(x["net"] == 0 for x in cases),
                cases_lost=sum(x["net"] < 0 for x in cases),
                sensitivity=scores._sensitivity(cases) if items["complete"] else None)


@dataclass(frozen=True, slots=True)
class _Status:
    launched: bool
    valid: bool
    correct: bool


def _status(source, uid, arm, gold):
    if uid not in source:
        return _Status(False, False, False)
    _, letter, _ = recovery._parse(source[uid], arm)
    return _Status(True, letter is not None, letter == gold)


def _transition(planned, matched, field):
    """Right minus left, with sharp marginal bounds for unlaunched cells.

    The worst completion gives every missing left cell a success and every
    missing right cell a failure. The best completion reverses the roles.
    Observed one-sided outcomes contribute to the bounds. They do not enter
    matched transitions. Bounds for validity and correctness are separate.
    """
    left = sum(getattr(x, field) for x, _ in matched)
    right = sum(getattr(y, field) for _, y in matched)
    both = sum(getattr(x, field) and getattr(y, field) for x, y in matched)
    observed = sum(getattr(y, field) - getattr(x, field) for x, y in planned)
    lo = observed - sum(not x.launched for x, _ in planned)
    hi = observed + sum(not y.launched for _, y in planned)
    return dict(n=len(matched), left=left, right=right, both=both, gained=right-both,
                lost=left-both, neither=len(matched)-left-right+both, net=right-left,
                delta_pp=scores._pp(right-left, len(matched)), min_net=lo, max_net=hi,
                min_pp=scores._pp(lo, len(planned)), max_pp=scores._pp(hi, len(planned)))


def _recovery_pairs(rows):
    result = {}
    for left, right in recovery.COMPARISONS:
        planned = [(r[left], r[right]) for r in rows]
        matched = [(x, y) for x, y in planned if x.launched and y.launched]
        result[right + "_minus_" + left] = dict(
            n=len(matched), n_plan=len(planned),
            left_only=sum(x.launched and not y.launched for x, y in planned),
            right_only=sum(not x.launched and y.launched for x, y in planned),
            neither_launched=sum(not x.launched and not y.launched for x, y in planned),
            valid=_transition(planned, matched, "valid"),
            correct=_transition(planned, matched, "correct"),
            wrong_to_right=sum(x.valid and not x.correct and y.correct for x, y in matched),
            right_to_wrong=sum(x.correct and y.valid and not y.correct for x, y in matched))
    return result


def recovery_diagnostics(extra, baseline):
    """Compare the four strict response contracts from raw result mappings.

    Use the same inputs as recovery.analyze. A present None records a failed
    launch and remains a miss. Only an absent key is unattempted. For each
    contrast, n gives the number of matched launches, while min_net, max_net
    and their percentage-point counterparts use n_plan as denominator.
    No response is reinterpreted from a fragment or an explanation.

    triplet_sizes[k] counts original prompts with k of the three new arms
    launched. complete_triplets counts all three, regardless of usability.
    triplet_pairs uses the common subset with those three launches plus the
    original baseline. No prefix is assumed, including for split profiles.
    """
    rows, common = [], []
    seen, original = set(), set()
    sizes = [0] * 4
    for row, trio in recovery._triplets():
        uid, gold = row["uid"], row["gold"]
        original.add(uid)
        states = {recovery.BASE: _status(baseline, uid, recovery.BASE, gold)}
        for arm, (key, _) in trio.items():
            seen.add(key)
            states[arm] = _status(extra, key, arm, gold)
        k = sum(states[arm].launched for arm in recovery.LIMITS)
        sizes[k] += 1
        rows.append(states)
        if k == 3 and states[recovery.BASE].launched:
            common.append(states)
    if any(uid not in seen for uid in extra):
        raise ValueError("Unexpected recovery ID")
    if any(uid.startswith("format-") and uid not in original for uid in baseline):
        raise ValueError("Unexpected baseline ID")
    if len(rows) != 1920 or len(original) != 1920 or len(seen) != recovery.SIZE:
        raise ValueError("Unexpected recovery design")
    return dict(n=len(rows), complete_triplets=sizes[3], triplet_sizes=sizes,
                complete_with_baseline=len(common), pairs=_recovery_pairs(rows),
                triplet_pairs=_recovery_pairs(common))
