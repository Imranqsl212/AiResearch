"""Pure reduction of four coded repeat observations, one frozen test at a time.

The external codebook defines exact types, exceptions, state and any
contract-required consumer result. Use one common rule for both candidates.
The optional trace is a separate consumer equivalence class. Neither raw
program values nor execution facilities belong in this module.
"""

ORDER = ("previous", "merged", "merged", "previous")
TAGS = ("return", "exception")
UNKNOWN = ("resource", "harness", "setup", "interpretation", "unavailable")


def _code(x):
    return type(x) is str and bool(x.strip())


def _require(condition, label):
    if not condition:
        raise ValueError(label)


def _repeat(first, second, allowed):
    x, y = first[3], second[3]
    trace_reason = "missing" if None in (x, y) else "divergent" if x != y else None
    trace = None if trace_reason else x
    for _, tag, code, _ in (first, second):
        if tag == "unknown":
            return None, code, trace, trace_reason
    a, b = tuple(first[1:3]), tuple(second[1:3])
    if a != b or trace_reason == "divergent":
        return None, "divergent", trace, trace_reason
    return int(a not in allowed), None, trace, trace_reason


def _changed(pair):
    return None if None in pair else pair[0] != pair[1]


def reduce_test(accepted, runs):
    """Use distinct (tag, code) alternatives and four (file, tag, code, trace) rows.

    A return or program exception requires an opaque nonempty code. For
    unknowns use tag 'unknown' and an explicit cause in UNKNOWN. Only an
    interpretation dispute may retain a usable trace among these causes.
    Missing optional traces do not invalidate a complete coded outcome.
    Missing evidence required by the contract must instead be marked unknown.

    Outcomes are 0 pass, 1 violation or None. Pairs follow previous, merged
    order. Keep original evidence for secondary causes. The first explicit
    unknown per file takes precedence. Evaluate upstream checks separately.
    """
    _require(type(accepted) in (list, tuple, set, frozenset) and accepted, "empty oracle")
    allowed = set()
    for pair in accepted:
        _require(type(pair) in (list, tuple) and len(pair) == 2 and _code(pair[0])
                 and pair[0] in TAGS and _code(pair[1]), "oracle alternative")
        _require(tuple(pair) not in allowed, "duplicate alternative")
        allowed.add(tuple(pair))
    _require(type(runs) in (list, tuple) and len(runs) == 4, "four positions required")
    for row, file in zip(runs, ORDER):
        _require(type(row) in (list, tuple) and len(row) == 4, "observation row")
        name, tag, code, trace = row
        _require(_code(name) and name == file, "repeat order")
        _require(_code(tag) and tag in (*TAGS, "unknown") and _code(code), "coded outcome")
        _require(trace is None or _code(trace), "consumer class")
        if tag == "unknown":
            _require(code in UNKNOWN and (trace is None or code == "interpretation"),
                     "unknown reason or unusable trace")

    outcomes, reasons, traces, trace_reasons = zip(_repeat(runs[0], runs[3], allowed),
                                                   _repeat(runs[1], runs[2], allowed))
    return dict(outcomes=outcomes, reasons=reasons, traces=traces, trace_reasons=trace_reasons,
                verdict_changed=_changed(outcomes), caller_changed=_changed(traces))
