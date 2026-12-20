"""Paired follow-up on why unschematized responses went unscored.

This is an exploratory supplement chosen after seeing the 24-token results.
All 1,920 original format prompts enter every arm, including prior successes.
long128 changes only the token limit. json32 and bare32 replace the last line
with parallel instructions at the same limit. Comparing either short arm to
the baseline changes both wording and budget. The two short arms contrast
response contracts, including their wording. None uses a decoding grammar.

Strict scoring requires normal termination and the requested standalone
answer. The common 'either' sensitivity accepts a JSON string or a bare
letter on every arm. Both preserve case and reject prose, other JSON types,
multiple answers, refusals and length stops. Outer JSON whitespace is allowed.
Missing and unusable outputs earn zero. Accuracy among usable answers may
change with response selection, so the planned denominator is also reported.
No results from this supplement replace the original measurements.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from itertools import permutations
import json

from ..design import rank
from .panels import FORMS, panel


BASE = "baseline24"
LIMITS = {"long128": 128, "json32": 32, "bare32": 32}
ORDER = tuple(permutations(LIMITS))
COMPARISONS = ((BASE, "long128"), ("json32", "bare32"),
               (BASE, "json32"), (BASE, "bare32"))
ORIGINAL = 'Return the requested mode as the JSON string "A" or "B".'
LAST = {
    "json32": 'Reply on one line with only the JSON string "A" or "B". No explanation.',
    "bare32": 'Reply on one line with only the bare letter A or B. No explanation.',
}
SIZE = 5760


def _triplets():
    """Hash-order original prompts. Each arm occurs first exactly 640 times."""
    rows = sorted(panel("format"), key=lambda r: rank("recovery", r["uid"]))
    seen = set()
    for index, row in enumerate(rows):
        stem, final = row["text"].rsplit("\n", 1)
        if row["constrained"] or row["labels"] != "AB" or final != ORIGINAL:
            raise ValueError("Original response contract changed")
        trio = {}
        for arm in ORDER[index % len(ORDER)]:
            text = row["text"] if arm == "long128" else stem + "\n" + LAST[arm]
            payload = [text, "AB", False, 20261220, 0, LIMITS[arm]]
            uid = "recovery-" + arm + "-" + rank("recovery-request", payload)[:24]
            if uid in seen or len(text.encode()) + 512 + LIMITS[arm] >= 2048:
                raise ValueError("Duplicate or oversized recovery request")
            seen.add(uid)
            trio[arm] = uid, payload
        yield row, trio
    if len(seen) != SIZE:
        raise ValueError("Unexpected recovery roster")


def jobs():
    """Yield (uid, [text, alphabet, constrained, seed, temperature, limit])."""
    for _, trio in _triplets():
        yield from trio.values()


def _parse(result, arm):
    if result is None:
        return "transport", None, None
    if result.get("finish") != "stop":
        return ("length" if result.get("finish") == "length" else "other"), None, None
    raw = result.get("reply")
    if not isinstance(raw, str):
        return "stop", None, None
    text = raw.strip(" \t\r\n")
    bare = text if text in ("A", "B") else None
    try:
        decoded = json.loads(text)
    except (ValueError, RecursionError):
        decoded = None
    quoted = decoded if decoded in ("A", "B") else None
    return "stop", bare if arm == "bare32" else quoted, bare or quoted


def _score(choices, gold, blocks):
    valid = sum(x is not None for x in choices)
    hits = sum(x == y for x, y in zip(choices, gold, strict=True))
    out = dict(n=len(gold), valid=valid, correct=hits, wrong=valid-hits,
               accuracy=hits/len(gold), valid_accuracy=hits/valid if valid else None)
    if blocks:
        out["blocks"] = dict(n=len(blocks),
                             valid=sum(all(choices[i] is not None for i in b) for b in blocks),
                             correct=sum(all(choices[i] == gold[i] for i in b) for b in blocks))
    return out


def _pair(a, b, gold, blocks):
    """Transitions among planned cells, including invalid and missing as misses."""
    c = Counter()
    for x, y, correct in zip(a, b, gold, strict=True):
        c["valid_gained"] += x is None and y is not None
        c["valid_lost"] += x is not None and y is None
        c["both_valid"] += x is not None and y is not None
        c["both_correct"] += x == y == correct
        c["gained"] += x != correct and y == correct
        c["lost"] += x == correct and y != correct
        c["wrong_to_right"] += x is not None and x != correct and y == correct
        c["right_to_wrong"] += y is not None and y != correct and x == correct
    c["n"] = len(gold)
    c["net"] = c["gained"] - c["lost"]
    c["delta_pp"] = 100*c["net"]/len(gold)
    if blocks:
        left = [all(a[i] == gold[i] for i in block) for block in blocks]
        right = [all(b[i] == gold[i] for i in block) for block in blocks]
        c["blocks_gained"] = sum(y and not x for x, y in zip(left, right, strict=True))
        c["blocks_lost"] = sum(x and not y for x, y in zip(left, right, strict=True))
    return dict(c)


def _summarize(rows):
    gold, groups = [], defaultdict(list)
    for i, (key, answer, _) in enumerate(rows):
        gold.append(answer)
        if key is not None:
            groups[key].append(i)
    blocks = list(groups.values())
    if any(len(b) != 4 for b in blocks):
        raise ValueError("Expected four decisions per observation and evidence form")
    arms, pairs, choices = {}, {}, {}
    for arm in (BASE, *LIMITS):
        status, strict, either = zip(*(readings[arm] for _, _, readings in rows), strict=True)
        counts = {s: status.count(s) for s in ("missing", "transport", "length", "other", "stop")}
        choices[arm] = status, strict, either
        arms[arm] = dict(n=len(rows), **counts, strict=_score(strict, gold, blocks),
                         either=_score(either, gold, blocks))
    for left, right in COMPARISONS:
        old, new = choices[left], choices[right]
        pairs[right + "_minus_" + left] = dict(
            strict=_pair(old[1], new[1], gold, blocks),
            either=_pair(old[2], new[2], gold, blocks))
    a, b = choices[BASE], choices["long128"]
    capped = [i for i, reason in enumerate(a[0]) if reason == "length"]
    cap = dict(n=len(capped), still_length=sum(b[0][i] == "length" for i in capped),
               stopped=sum(b[0][i] == "stop" for i in capped),
               missing=sum(b[0][i] == "missing" for i in capped))
    for field, answers in zip(("strict", "either"), b[1:], strict=True):
        cap[field] = dict(valid=sum(answers[i] is not None for i in capped),
                          correct=sum(answers[i] == gold[i] for i in capped))
    return dict(arms=arms, pairs=pairs, baseline_length_to_long128=cap)


def analyze(dict_uid_to_raw_result, baseline_dict_format_uid_to_result):
    """Read per-profile raw result objects with 'finish' and 'reply' fields.

    Supply the inner result from a receipt, None for a failed attempt and
    no key for unattempted items. The baseline mapping can also contain
    non-format items from the older panel. This function never reruns a job.
    """
    grouped, seen = defaultdict(list), set()
    for row, trio in _triplets():
        m = row["meta"]
        key = (m["form"], row["case"], m["shown"]) if m["form"] in FORMS else None
        reads = {}
        for arm, uid in [(BASE, row["uid"]), *((name, t[0]) for name, t in trio.items())]:
            source = baseline_dict_format_uid_to_result if arm == BASE else dict_uid_to_raw_result
            reads[arm] = _parse(source[uid], arm) if uid in source else ("missing", None, None)
            seen.add(uid)
        grouped[m["form"]].append((key, row["gold"], reads))
    if any(uid not in seen or not uid.startswith("recovery-") for uid in dict_uid_to_raw_result):
        raise ValueError("Unknown recovery ID")
    if any(uid.startswith("format-") and uid not in seen for uid in baseline_dict_format_uid_to_result):
        raise ValueError("Unknown baseline ID")
    result = _summarize([row for subset in grouped.values() for row in subset])
    result["by_form"] = {form: _summarize(subset) for form, subset in grouped.items()}
    return result
