"""Prospective GitHub study, fields 344-66, 344-71 and 344-81.

A pure reference calculation for already verified, decoded records. No source
acquisition, task execution, model access or I/O. An upstream ledger must
establish selection, execution, unique UIDs and terminal causes before these
dictionaries are formed. An unknown choice alone cannot identify a launch.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product

if __package__:
    from . import protocol
else:
    import protocol


P, M, I = protocol.P, protocol.M, protocol.I
BASELINES = (P, M, "uniform")
PAIRS = ("00", "01", "10", "11", "unresolved")  # P then M, 1 means violation
DECISIONS = (P, M, I, "unknown")
STATUS = ("pass", "both_fail", "alternative_passes", "alternative_unknown",
          "selected_unknown", "invalid", "unknown_decision")


def _validate(locked, outcomes, choices):
    protocol.require(all(type(x) is dict for x in (locked, outcomes, choices)),
                     "expected dictionaries")
    uids = set(protocol.order(locked)) if locked else set()
    protocol.require(outcomes.keys() == locked.keys() and choices.keys() == uids
                     and all(type(k) is str for k in (*outcomes, *choices)),
                     "supply one outcome pair and all four UIDs per locked task")
    seen = set()
    for code, row in locked.items():
        protocol.require(type(row) in (tuple, list) and len(row) == 2, "membership pair")
        repo, component = row
        protocol.require(type(repo) is int and repo > 0 and repo not in seen,
                         "one task per positive repository ID")
        seen.add(repo)
        protocol.require(type(component) is str and component.strip(), "component ID")
        pair = outcomes[code]
        protocol.require(type(pair) in (tuple, list) and len(pair) == 2
                         and all(b is None or type(b) is int and b in (0, 1) for b in pair),
                         "previous and merged verdicts")
    protocol.require(all(c is None or type(c) is str and c in (P, M, I)
                         for c in choices.values()), "decoded choices")


def _values(bit):
    return (0, 1) if bit is None else (bit,)


def _status(previous, merged, choice):
    if choice is None:
        return "unknown_decision"
    if choice == I:
        return "invalid"
    selected, other = (previous, merged) if choice == P else (merged, previous)
    if selected is None:
        return "selected_unknown"
    if selected == 0:
        return "pass"
    if other is None:
        return "alternative_unknown"
    return "both_fail" if other else "alternative_passes"


def _task(repo, component, previous, merged, displays):
    # Loss is monotone in both binary file outcomes. Set unknown files to
    # the same lower (upper) value for all displays. An unknown decision
    # can choose a lower-loss file or, at the upper limit, be invalid.
    counts = Counter(displays)
    losses = {k: [] for k in (*BASELINES, "decision")}
    for end in (0, 1):
        p = end if previous is None else previous
        m = end if merged is None else merged
        observed = counts[P]*p + counts[M]*m + counts[I]
        missing = counts[None] * (1 if end else min(p, m))
        losses[P].append(F(p))
        losses[M].append(F(m))
        losses["uniform"].append(F(p+m, 2))
        losses["decision"].append(F(observed+missing, 4))

    # Marginal losses cannot be subtracted when the decisions reuse a file.
    gain = protocol.gain_bounds(previous, merged, displays)
    gains = {P: gain[P], M: gain[M], "uniform": gain["balanced"]}

    # A gain interval can straddle zero with no attainable tie. For binary P
    # a tie requires every display loss to equal P, even the invalid ones.
    # An unknown decision can always be completed by selecting P.
    can_tie = any((not counts[M] or m == p) and (not counts[I] or p == 1)
                  for p, m in product(_values(previous), _values(merged)))
    possible = (gains[P][1] > 0, can_tie, gains[P][0] < 0)
    wtl = tuple(sorted(v for v, ok in zip(((1, 0, 0), (0, 1, 0), (0, 0, 1)), possible) if ok))
    pair = "unresolved" if None in (previous, merged) else f"{previous}{merged}"
    status = Counter(_status(previous, merged, c) for c in displays)
    return dict(repository=repo, component=component, outcomes=(previous, merged),
                choices=displays, loss={k: tuple(v) for k, v in losses.items()},
                gain=gains, wtl=wtl, candidate_pairs={k: int(k == pair) for k in PAIRS},
                decisions={k: counts[None if k == "unknown" else k] for k in DECISIONS},
                status={k: status[k] for k in STATUS})


def _summary(rows, *, equal_components=False):
    if not rows:
        return None
    sizes = Counter(row["component"] for row in rows)
    weights = {r["repository"]: F(1, len(sizes)*sizes[r["component"]]
                                  if equal_components else len(rows)) for r in rows}

    # Each repository has its own uncertain outcomes. Endpoint assignments
    # can be combined across repositories, including within a component.
    def mean(field, key):
        return tuple(sum(weights[r["repository"]] * r[field][key][end] for r in rows)
                     for end in (0, 1))

    # Preserve the joint support of the three raw counts, even for the
    # component-weighted mean. There are at most (n+1)(n+2)/2 triples.
    support = {(0, 0, 0)}
    for row in rows:
        support = {(w+x, t+y, l+z) for w, t, l in support for x, y, z in row["wtl"]}
    summary = dict(n=len(rows), repositories=tuple(weights), weights=weights,
                   loss={k: mean("loss", k) for k in (*BASELINES, "decision")},
                   gain={k: mean("gain", k) for k in BASELINES}, wtl=tuple(sorted(support)))
    for field, keys in (("candidate_pairs", PAIRS), ("decisions", DECISIONS), ("status", STATUS)):
        summary[field] = {k: sum(r[field][k] for r in rows) for k in keys}
    return summary


def reduce_panel(locked, outcomes, choices):
    """Compute one fixed partition. Rerun for each prespecified edge scenario.

    locked maps opaque 32-hex task codes to (numeric repository ID, component
    string). outcomes maps exactly those codes to (previous, merged), with
    values 0 for pass, 1 for violation or None. choices maps each code.layout
    to previous, merged, invalid or None. Unknowns require explicit entries.

    tasks preserves outcomes and choices in protocol.LAYOUTS order. All loss
    and gain intervals are exact Fraction endpoints in risk units. A win means
    lower decision loss than previous. wtl lists possible integer triples
    (wins, ties, losses), each without a probability. Different reported
    extrema need not occur in a single completion. Raw candidate counts sum
    to n. Decoded choices and mutually exclusive status counts each sum to 4n.

    panel and omissions weight retained repositories equally. equal_components
    also equalizes component weights. Empty summaries are None. With no
    selected tasks report only the external screening flow and feasibility.
    """
    _validate(locked, outcomes, choices)
    tasks = {}
    for code in sorted(locked, key=lambda k: locked[k][0]):
        displays = tuple(choices[code+"."+layout] for layout in protocol.LAYOUTS)
        tasks[code] = _task(*locked[code], *outcomes[code], displays)
    rows = list(tasks.values())

    def omissions(field):
        return {key: _summary([r for r in rows if r[field] != key])
                for key in sorted({r[field] for r in rows})}

    return dict(tasks=tasks, panel=_summary(rows), equal_components=_summary(rows, equal_components=True),
                omit_repository=omissions("repository"), omit_component=omissions("component"))
