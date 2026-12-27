"""Paired checks on a locked panel. No case loading, launches or testing of candidates."""
from collections import Counter
from itertools import product

if __package__:
    from . import contrast as c
else:
    import contrast as c


BLOCKERS = ("resource", "harness", "setup", "skip", "missing", "uncertain",
            "unverified", "identity", "divergent")
STATES = ("pass", "fail", "unknown")
PAIRS = ("pass_pass", "pass_fail", "fail_pass", "fail_fail", "unknown")


def _table(labels):
    return {x: dict.fromkeys(labels, 0) for x in labels}


def _pair(pair):
    return "unknown" if None in pair else "_".join(STATES[v] for v in pair)


def _blockers(counts, pair, reasons):
    c.require(type(reasons) in (tuple, list) and len(reasons) == 2, "two file reasons")
    for v, reason in zip(pair, reasons, strict=True):
        if v is None:
            c.require(type(reason) is str and reason in BLOCKERS, "unknown file needs a cause")
            counts[reason] += 1
        else:
            c.require(reason is None, "known file cannot have a blocker")


def _switch_limits(primary, old, matched):
    """Reuse each of the four file/check outcomes across all observed switches."""
    possible = []
    for new_pair, old_pair in product(c._file_states(primary), c._file_states(old)):
        help_count = harm_count = 0
        if old_pair == (0, 0) and new_pair[0] != new_pair[1]:
            help_count = matched["previous_to_merged"]
            harm_count = matched["merged_to_previous"]
            if new_pair[0] == 0:
                help_count, harm_count = harm_count, help_count
        possible.append((help_count, harm_count, help_count + harm_count))
    return {key: (min(values), max(values))
            for key, values in zip(("help", "harm", "total"), zip(*possible), strict=True)}


def reduce_panel(locked, outcomes, choices, secondary, *, reasons=None):
    """None means no unchanged test. An unresolved but locked check has a verdict pair."""
    primary = c.reduce_panel(locked, outcomes, choices)
    c.require(type(secondary) is dict and secondary.keys() == locked.keys(),
              "declare unchanged test availability for every task")
    if reasons is not None:
        c.require(type(reasons) is dict and reasons.keys() == locked.keys(),
                  "declare both reason rows for every task")

    present = {k: v for k, v in locked.items() if secondary[k] is not None}
    unchanged = c.reduce_panel(present, {k: secondary[k] for k in present},
                               {k: choices[k] for k in present})
    absent = tuple(k for k in locked if k not in present)
    blockers = {test: dict.fromkeys((*BLOCKERS, "unspecified"), 0)
                for test in ("primary", "unchanged")}
    files, tasks = _table(STATES), _table(PAIRS)
    switches = Counter(dict.fromkeys(("planned", "unknown_decision", "invalid_involved",
                                      "same_file", "switch", "absent", "unknown_both",
                                      "unknown_primary", "unknown_unchanged", "old_failed",
                                      "old_pass_tie", "help", "harm"), 0))
    limits = dict.fromkeys(("help", "harm", "total"), (0, 0))
    for key, result in primary["tasks"].items():
        new = result["outcomes"]
        old = unchanged["tasks"][key]["outcomes"] if key in present else None
        if reasons is not None:
            row = reasons[key]
            c.require(type(row) in (tuple, list) and len(row) == 2, "two reason rows")
            _blockers(blockers["primary"], new, row[0])
            if old is None:
                c.require(row[1] is None, "absent test has no reason row")
            else:
                _blockers(blockers["unchanged"], old, row[1])
        else:
            blockers["primary"]["unspecified"] += new.count(None)
            if old is not None:
                blockers["unchanged"]["unspecified"] += old.count(None)

        matched = result["counts"]["matched"]
        for field in ("planned", "unknown_decision", "invalid_involved", "same_file", "switch"):
            switches[field] += matched[field]
        n = matched["switch"]
        if old is None:
            switches["absent"] += n
            continue
        tasks[_pair(old)][_pair(new)] += 1
        for a, b in zip(old, new, strict=True):
            files[STATES[2 if a is None else a]][STATES[2 if b is None else b]] += 1
        if None in old or None in new:
            missing = ("unknown_both" if None in old and None in new else
                       "unknown_unchanged" if None in old else "unknown_primary")
            switches[missing] += n
        elif old != (0, 0):
            switches["old_failed"] += n
        else:
            for field in ("help", "harm", "tie"):
                switches["old_pass_tie" if field == "tie" else field] += matched["switch_"+field]
        for field, bounds in _switch_limits(new, old, matched).items():
            limits[field] = tuple(a + b for a, b in zip(limits[field], bounds, strict=True))

    return dict(n=len(locked), absent=absent, unchanged=unchanged, paired_files=files,
                paired_tasks=tasks, switches=dict(switches), switch_bounds=limits,
                blockers=blockers)
