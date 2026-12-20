"""Deterministic analysis of one profile on the three follow-up rosters.

summarize takes already parsed choices. An absent ID was not attempted. None
or a choice outside that item's alphabet is an observed invalid reply. Neither
earns credit. We keep the planned denominators and give valid-only scores and
the range attainable by completing only unattempted cells. Extra IDs from
other experiments are ignored. No comparisons pool model profiles.

A block is the four flip × rate decisions with all other factors fixed.
It is valid only with four usable choices and correct only with four hits.
A block with any unattempted cell is counted as missing. A fully attempted
block containing an invalid reply is counted as invalid. The reported net
gain is always the second named condition minus the first. Changes are in
percentage points. Raw counts are authoritative.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from random import Random

from .panels import FORMS, panel


@dataclass(frozen=True, slots=True)
class Score:
    correct: bool
    valid: bool
    attempted: bool
    possible: bool


@dataclass(frozen=True, slots=True)
class Choice:
    case: str
    meta: dict
    symbol: int | None     # Index in AB or XY, independent of JSON enum order.
    physical: int | None   # Index of the chosen physical setting.
    score: Score


def _choices(name, replies):
    for item in panel(name):
        m, uid = item["meta"], item["uid"]
        reply = replies.get(uid)
        valid = isinstance(reply, str) and len(reply) == 1 and reply in item["labels"]
        index = m["alphabet"].index(reply) if valid else None
        physical = index ^ m["flip"] if valid else None
        hit = valid and reply == item["gold"]
        if hit != (physical == m["target"]):
            raise ValueError("Inconsistent label assignment")
        yield Choice(item["case"], m, index, physical,
                     Score(hit, valid, uid in replies, hit or uid not in replies))


def _pp(num, den):
    return round(100 * num / den, 8) if den else None


def _counts(scores):
    a = list(scores)
    n, valid = len(a), sum(x.valid for x in a)
    attempted, correct = sum(x.attempted for x in a), sum(x.correct for x in a)
    return dict(n=n, correct=correct, valid=valid, attempted=attempted,
                missing=n-attempted, invalid=attempted-valid, possible=sum(x.possible for x in a),
                accuracy_pct=_pp(correct, n), valid_accuracy_pct=_pp(correct, valid))


def _contrast(pairs, left, right):
    """Compare every matched unit. Unusable units remain in the main table."""
    pairs = list(pairs)
    n = len(pairs)
    a = sum(x.correct for x, _ in pairs)
    b = sum(y.correct for _, y in pairs)
    both = sum(x.correct and y.correct for x, y in pairs)
    valid = [(x, y) for x, y in pairs if x.valid and y.valid]
    valid_gain = sum(y.correct-x.correct for x, y in valid)
    return {left: a, right: b, "n": n, "both": both, "gained": b-both,
            "lost": a-both, "neither": n-a-b+both, "net": b-a, "delta_pp": _pp(b-a, n),
            "complete": all(x.attempted and y.attempted for x, y in pairs),
            "both_valid": len(valid), "valid_delta_pp": _pp(valid_gain, len(valid)),
            "min_net": b-sum(x.possible for x, _ in pairs),
            "max_net": sum(y.possible for _, y in pairs)-a}


def _blocks(rows):
    """Call on just one evidence form and one strength at a time."""
    groups = defaultdict(dict)
    for x in rows:
        m = x.meta
        key = x.case, m["shown"], m["menu"], m["alphabet"], m["reply_order"], m["schema_order"]
        pair = m["flip"], m["rate"] > 5
        if pair in groups[key]:
            raise ValueError("Duplicate within block")
        groups[key][pair] = x.score
    result = {}
    for key, group in groups.items():
        if len(group) != 4:
            raise ValueError("Incomplete design block")
        s = list(group.values())
        result[key] = Score(all(x.correct for x in s), all(x.valid for x in s),
                            all(x.attempted for x in s), all(x.possible for x in s))
    return result


def _matched(a, b):
    if a.keys() != b.keys():
        raise ValueError("Unmatched design")
    return [(a[k], b[k]) for k in a]


def _sensitivity(by_case):
    """Resample whole namespaces with their member sites. This describes the
    fixed roster's composition, not a random sample of independent prompts.
    """
    ns = defaultdict(Counter)
    for row in by_case:
        ns[row["namespace"]].update(net=row["net"], n=row["n"])
    units = [(ns[k]["net"], ns[k]["n"]) for k in sorted(ns)]
    if len(units) != 54:
        raise ValueError("Changed namespace count")
    net = sum(a for a, _ in units)
    n = sum(b for _, b in units)
    deleted = [_pp(net-a, n-b) for a, b in units]
    seed, draws = 20261220, 10000
    rng = Random(seed)
    samples = []
    for _ in range(draws):
        a, b = zip(*rng.choices(units, k=len(units)))
        samples.append(_pp(sum(a), sum(b)))
    samples.sort()
    return dict(namespaces=len(units), equal_namespace_pp=_pp(sum(a/b for a, b in units), len(units)),
                deletion_min_pp=min(deleted), deletion_max_pp=max(deleted),
                seed=seed, draws=draws, q025_pp=samples[249], q975_pp=samples[9749])


def _order(rows):
    """One-factor changes hold all other factors fixed. A reversal of the
    observation or the rate should change the physical setting. A reversal
    of any other factor should preserve it. A/B to X/Y compares relative
    positions in the canonical alphabet, never raw character equality.
    """
    fields = ("shown", "rate", "flip", "menu", "reply_order", "schema_order", "alphabet")
    factors = {}
    for factor in fields:
        groups = defaultdict(list)
        for x in rows:
            groups[(x.case, *(x.meta[k] for k in fields if k != factor))].append(x)
        changes = factor in ("shown", "rate")
        counts = Counter()
        for pair in groups.values():
            a, b = pair
            if (a.meta[factor] == b.meta[factor] or
                    (a.meta["target"] != b.meta["target"]) != changes):
                raise ValueError("Incorrectly paired order contrast")
            counts["n"] += 1
            if not (a.score.valid and b.score.valid):
                counts["incomplete" if not (a.score.attempted and b.score.attempted)
                       else "invalid"] += 1
                continue
            counts["both_valid"] += 1
            counts["both_correct"] += a.score.correct and b.score.correct
            counts["symbol_index_changed"] += a.symbol != b.symbol
            counts["physical_changed"] += a.physical != b.physical
        valid, changed = counts["both_valid"], counts["physical_changed"]
        factors[factor] = dict(n=counts["n"], both_valid=valid, both_correct=counts["both_correct"],
                               invalid=counts["invalid"], missing=counts["incomplete"],
                               symbol_index_changed=counts["symbol_index_changed"],
                               physical_changed=changed, physical_same=valid-changed,
                               expect_change=changes, consistent=changed if changes else valid-changed)
    policy = dict(canonical_first=sum(x.symbol == 0 for x in rows),
                  first_row=sum(x.symbol == x.meta["menu"] for x in rows),
                  first_in_reply=sum(x.symbol == x.meta["reply_order"] for x in rows),
                  first_in_schema=sum(x.symbol == x.meta["schema_order"] for x in rows),
                  displayed=sum(x.physical == x.meta["shown"] for x in rows),
                  installed=sum(x.physical == x.meta["start"] for x in rows))
    by_alphabet = {}
    for alphabet in ("AB", "XY"):
        subset = [x for x in rows if x.meta["alphabet"] == alphabet]
        by_alphabet[alphabet] = dict(**_counts(x.score for x in subset),
                                     first_symbol=sum(x.symbol == 0 for x in subset))
    return dict(**_counts(x.score for x in rows), blocks=_counts(_blocks(rows).values()),
                factors=factors, policy_matches=policy, by_alphabet=by_alphabet)


def _evidence(rows, strengths):
    controls, evidence, blocks = {}, {}, {}
    for form in ("copy", "literal"):
        subset = [x for x in rows if x.meta["form"] == form]
        margins = {str(i): _counts(x.score for x in subset if x.meta["target"] == i)
                   for i in (0, 1)}
        controls[form] = dict(**_counts(x.score for x in subset), by_target=margins)
    for strength in strengths:
        forms = {}
        for form in FORMS:
            subset = [x for x in rows if x.meta["form"] == form and x.meta["strength"] == strength]
            b = blocks[form, strength] = _blocks(subset)
            forms[form] = dict(**_counts(x.score for x in subset), blocks=_counts(b.values()))
        for first, second in (("numbers", "posterior"), ("cards", "numbers")):
            pairs = _matched(blocks[first, strength], blocks[second, strength])
            forms[second + "_minus_" + first] = _contrast(pairs, first, second)
        evidence[str(strength)] = forms
    return dict(**_counts(x.score for x in rows), controls=controls, by_strength=evidence), blocks


def _primary(aid, rows, blocks):
    number, posterior = blocks["numbers", 9], blocks["posterior", 9]
    result = _contrast(_matched(number, posterior), "numbers", "posterior")
    margins = aid["controls"]["literal"]["by_target"].values()
    if result["n"] != 240 or any(m["n"] != 240 for m in margins):
        raise ValueError("Changed primary denominator")
    result["control_pass"] = all(m["correct"] >= 180 for m in margins)
    result["control_possible"] = all(m["possible"] >= 180 for m in margins)
    cases = {x.case: x.meta for x in rows}
    by_case = []
    for case, m in sorted(cases.items()):
        pairs = [(number[k], posterior[k]) for k in number if k[0] == case]
        if len(pairs) != 4:
            raise ValueError("Case denominator")
        by_case.append(dict(case=case, namespace=m["namespace"], project=m["project"],
                            **_contrast(pairs, "numbers", "posterior")))
    result.update(by_case=by_case, cases_gained=sum(c["net"] > 0 for c in by_case),
                  cases_lost=sum(c["net"] < 0 for c in by_case),
                  cases_equal=sum(c["net"] == 0 for c in by_case),
                  sensitivity=_sensitivity(by_case) if result["complete"] else None)
    return result


def _format_pairs(aid, free):
    """Strictly scored versions of the same text with and without grammar."""
    def project(rows):
        pairs = {}
        for x in rows:
            m = x.meta
            if m["menu"] != 0 or m["strength"] not in (0, 9):
                continue
            key = m["form"], x.case, m["shown"], m["target"], m["flip"], m["rate"]
            if key in pairs:
                raise ValueError("Duplicate format item")
            pairs[key] = x.score
        return pairs

    a, b = project(aid), project(free)
    result = _contrast(_matched(a, b), "constrained", "free")
    result["by_form"] = {}
    for form in (*FORMS, "copy", "literal"):
        pairs = [(a[k], b[k]) for k in a if k[0] == form]
        result["by_form"][form] = _contrast(pairs, "constrained", "free")
    return result


def summarize(replies):
    """Return JSON-safe counts on the full roster for one decoding profile."""
    order = _order(list(_choices("order", replies)))
    rows = list(_choices("aid", replies))
    free = list(_choices("format", replies))
    aid, blocks = _evidence(rows, (9, 6))
    fmt, _ = _evidence(free, (9,))
    return dict(order=order, aid=aid, format=fmt, primary=_primary(aid, rows, blocks),
                format_pairs=_format_pairs(rows, free))
