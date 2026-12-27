"""Pure projections for the proposed GitHub study. No collection or human data.

Supply the verified, locked schedule and ONE final disposition per UID.
This module cannot establish the truth of a terminal event, ensure masking,
obtain consent, adjudicate or import any private reviewer packet.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import re

if __package__:
    from . import protocol as p
else:
    import protocol as p

# A final ledger distinguishes unsent requests from all incomplete attempts.
STATES = ("unsent", "launched", "interrupted", "unresolved", "valid", "invalid")
ABSENT = ("abstain", "missing", "unassigned")
CODES = {
    "clarity": ("single", "multiple", "contradictory", "unclear"),
    "eligibility": ("assessable", "unresolved", "outside_scope"),
    "decision": ("accept", "revise", "unresolved"),
    "comparison": ("same", "representation_only", "caller_value_or_type",
                   "failed_operation", "indeterminate"),
    "left_contract": ("required", "permitted", "violates", "unresolved"),
    "right_contract": ("required", "permitted", "violates", "unresolved"),
}


def operator_handles(tasks, private_map):
    """Return just the operator's private list in schedule order.

    A custodian must ensure independent sampling and conceal the map. No
    handles, IDs or schedules are for release during the blind.
    """
    ids = tuple(tasks)
    order = p.order(ids) if ids else []
    p.require(type(private_map) is dict and private_map.keys() == set(order),
              "private routing map incomplete")
    codes = tuple(private_map[k] for k in order)
    p.require(all(type(code) is str and re.fullmatch("[0-9a-f]{32}", code) for code in codes)
              and len(set(codes)) == len(codes) and not set(codes).intersection(ids),
              "ambiguous or identifiable handle")
    return codes


def dispositions(tasks, journal, *, unavailable=()):
    """Validate (uid, state, terminal content) in committed order.

    Non-terminal evidence and provenance are retained in a separate journal.
    Here an explicit non-terminal status with no verified content maps to
    unknown. A verified invalid terminal, even with null content, costs one.
    """
    ids, skipped = tuple(tasks), tuple(unavailable)
    expected = p.order(ids) if ids else []
    p.require(len(set(skipped)) == len(skipped) and set(skipped) <= set(ids),
              "unavailable task mismatch")
    counts = Counter(dict.fromkeys(STATES, 0))
    choices = {}
    stopped = False
    for uid, row in zip(expected, journal, strict=True):
        p.require(type(row) in (list, tuple) and len(row) == 3 and row[0] == uid,
                  "incorrect, repeated or reordered request")
        _, status, content = row
        p.require(status in STATES, "unknown ledger disposition")
        if uid[:-3] in skipped or stopped:
            p.require(status == "unsent", "unavailable task or request after stop")
        elif status not in ("valid", "invalid"):
            stopped = True
        completed = status in ("valid", "invalid")
        p.require(completed or content is None, "unverified content in terminal projection")
        choice = p.category(content, uid[-2:], completed=completed)
        p.require((choice == p.I) == (status == "invalid"), "status and content disagree")
        counts[status] += 1
        choices[uid] = choice
    return choices, dict(counts)


def component_partitions(repositories, relationships):
    """Project a complete pair census onto two connected-component scenarios.

    One row per pair of numeric repository IDs in increasing order. Use 1 for a
    documented link, 0 for established absence and None for unresolved linkage.
    Absence of an entry is an error. Neither scenario is an extremum over all
    possible graphs for the effect estimate.
    """
    p.require(type(repositories) is dict and type(relationships) is dict, "expected maps")
    if repositories:
        p.order(repositories)
    ids = tuple(repositories.values())
    p.require(all(type(i) is int and i > 0 for i in ids) and len(set(ids)) == len(ids),
              "invalid repository IDs")
    pairs = set(combinations(sorted(ids), 2))
    p.require(set(relationships) == pairs and all(
        all(type(i) is int for i in edge) and (v is None or type(v) is int and v in (0, 1))
        for edge, v in relationships.items()), "need explicit status for every pair")

    def lock(include_unknown):
        groups = {i: i for i in ids}
        for (a, b), state in sorted(relationships.items()):
            if state == 1 or (include_unknown and state is None):
                linked = {groups[a], groups[b]}
                for i in groups:
                    if groups[i] in linked:
                        groups[i] = min(linked)
        return {code: (i, str(groups[i])) for code, i in repositories.items()}

    return {"known": lock(False), "with_unknown": lock(True)}


def agreement(field, units, assignments, returns):
    """Two-rater table BEFORE adjudication, one categorical field at a time.

    units is a frozen list of eligible review units for one role and question.
    Contract review includes screened-out cases. Oracle reviews must be split
    by primary/boundary/invariant. Keys must also distinguish observations.
    A role assignment is an ordered pair of opaque reviewer codes or None.
    The input returns is an iterable of (unit, reviewer, original code).
    Missing and unassigned are derived exclusively from the assignment ledger.
    """
    p.require(field in CODES, "unsupported categorical field")
    unique = tuple(units)
    p.require(all(type(u) is str and u.strip() for u in unique)
              and len(set(unique)) == len(unique)
              and set(unique) == set(assignments), "review unit mismatch")
    allowed = CODES[field]
    cells = dict.fromkeys(product(allowed + ABSENT, repeat=2), 0)
    ratings = {}
    for unit in unique:
        ids = assignments[unit]
        p.require(type(ids) in (list, tuple) and len(ids) == 2
                  and all(x is None or (type(x) is str and x and x.strip() == x) for x in ids)
                  and (ids[0] is None or ids[0] != ids[1]), "non-independent positions")
    for unit, who, code in returns:
        p.require(unit in assignments and who is not None and who in assignments[unit],
                  "unassigned rating")
        p.require(code in allowed + ("abstain",), "unknown rating")
        p.require((unit, who) not in ratings, "repeated initial form")
        ratings[unit, who] = code
    for unit, ids in assignments.items():
        pair = tuple("unassigned" if i is None else ratings.get((unit, i), "missing")
                     for i in ids)
        cells[pair] += 1
    coverage = sum(cells[x, y] for x, y in product(allowed, repeat=2))
    equal = sum(cells[x, x] for x in allowed)
    margins = {state: sum(k.count(state)*v for k, v in cells.items()) for state in ABSENT}
    p.require(sum(cells.values()) == len(unique) and
              len(ratings) + margins["missing"] + margins["unassigned"] == 2*len(unique),
              "unreconciled review ledger")
    return dict(cells=cells, units=len(unique), slots=2*len(unique), returned=len(ratings),
                incomplete_slots=margins, paired=coverage, equal=equal,
                agreement=Fraction(equal, coverage) if coverage else None)
