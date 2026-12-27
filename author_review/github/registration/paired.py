"""Offline reference arithmetic for GitHub draft field 344-83.

summarize(locked, outcomes, choices, traces, upstream) accepts five complete maps.
locked maps an opaque 32-hex task ID to (repository ID, component ID).
outcomes and traces map each task to two entries in previous, merged order.
Primary violations are 0, 1 or None. A trace entry is a nonempty string naming
the caller-visible equivalence class under the frozen consumer rule, or None
when unusable. Classes are comparable within a task only. A permitted exception
may have a class. Operational errors have no class. Never compare raw program
output here, infer the verdict from a class, or treat two missing traces as equal.

upstream maps each task to 'absent' for no applicable upstream check, None for
unresolved applicability, or a pair of binary violations (None if unobserved).
choices must contain each task.layout even when the choice is unknown (None).
The other categories are 'previous', 'merged' and 'invalid'.

Results contain integer counts, Fraction rates (None when undefined), and
pair records without trace contents. Counts reuse files and responses. A layout
pair is neither a new task nor an independent observation. No execution, file
access, scoring of raw traces, reviewer judgments or interpretation of impact.
Verify unique source records and terminal causes before projecting to maps.
"""
from fractions import Fraction
import re


FILES = ("previous", "merged")
LAYOUTS = ("00", "01", "10", "11")
AXES = {"labels": (("00", "11"), ("01", "10")),
        "order": (("00", "01"), ("10", "11"))}
STATES = ("valid", "invalid", "unknown")
VERDICTS = ("pass", "fail", "unknown")


def _require(ok, reason):
    if not ok:
        raise ValueError(reason)


def _pair(value):
    return type(value) in (tuple, list) and len(value) == 2


def _verdicts(value):
    return _pair(value) and all(x is None or type(x) is int and x in (0, 1) for x in value)


def _validate(locked, primary, choices, traces, upstream):
    _require(all(type(m) is dict for m in (locked, primary, choices, traces, upstream)), "maps")
    _require(len(locked) <= 30 and all(type(t) is str and re.fullmatch("[0-9a-f]{32}", t)
                                      for t in locked), "locked tasks")
    _require(all(type(k) is str for m in (primary, choices, traces, upstream) for k in m),
             "record keys")
    _require(primary.keys() == traces.keys() == upstream.keys() == locked.keys(), "task coverage")
    _require(choices.keys() == {t+"."+layout for t in locked for layout in LAYOUTS},
             "explicit record required for each layout")
    _require(all(c is None or type(c) is str and c in (*FILES, "invalid")
                 for c in choices.values()), "decoded choice")
    repos = set()
    for task, row in locked.items():
        _require(_pair(row), "repository and component")
        repo, component = row
        _require(type(repo) is int and repo > 0 and repo not in repos, "repository identity")
        repos.add(repo)
        _require(type(component) is str and component.strip(), "component identity")
        _require(_verdicts(primary[task]), "independent verdicts")
        check = upstream[task]
        _require(check is None or type(check) is str and check == "absent" or _verdicts(check),
                 "upstream check")
        _require(_pair(traces[task]) and all(x is None or type(x) is str and x.strip()
                                             for x in traces[task]), "caller classes")


def _display(layout, choice, primary):
    """Recover the chosen letter and its displayed position, numbered 1 or 2."""
    if choice not in FILES:
        return dict(layout=layout, state="unknown" if choice is None else "invalid",
                    file=None, letter=None, position=None, loss=None if choice is None else 1)
    file = FILES.index(choice)
    label = file ^ int(layout[0])
    return dict(layout=layout, state="valid", file=choice, letter="AB"[label],
                position=1+(label ^ int(layout[1])), loss=primary[file])


def _compare(task, axis, left, right, traces):
    # Always orient comparisons by layout number, never by launch order.
    a, b = left["loss"], right["loss"]
    loss = "unknown" if None in (a, b) else {1:"increase", -1:"decrease", 0:"tie"}[b-a]
    pair = dict(task=task, axis=axis, left=left, right=right, loss=loss,
                caller_changed=None, verdict_changed=None, repeated_wrong=None)
    valid = left["state"] == right["state"] == "valid"
    for key in ("letter", "position", "file"):
        pair[key+"_changed"] = left[key] != right[key] if valid else None
    if valid:
        if not pair["file_changed"] and a is not None:
            pair["repeated_wrong"] = a == 1
        x, y = (traces[FILES.index(side["file"])] for side in (left, right))
        if x is not None and y is not None:
            pair["caller_changed"] = x != y
            if a is not None and b is not None:
                pair["verdict_changed"] = a != b
    return pair


def _behavior(valid):
    usable = [p for p in valid if p["caller_changed"] is not None]
    resolved = [p for p in usable if p["verdict_changed"] is not None]
    changed = sum(p["caller_changed"] for p in usable)
    return dict(valid_pairs=len(valid), trace_pairs=len(usable), trace_unknown=len(valid)-len(usable),
                caller_changes=changed, equal_outcomes=len(usable)-changed,
                verdict_pairs=len(resolved), verdict_unknown=len(usable)-len(resolved),
                verdict_changes=sum(p["verdict_changed"] for p in resolved))


def _axis(rows):
    transitions = {a: dict.fromkeys(STATES, 0) for a in STATES}
    loss = dict.fromkeys(("increase", "decrease", "tie", "unknown"), 0)
    for row in rows:
        transitions[row["left"]["state"]][row["right"]["state"]] += 1
        loss[row["loss"]] += 1
    valid = [p for p in rows if p["file_changed"] is not None]
    switches = [p for p in valid if p["file_changed"]]
    repeated = [p for p in valid if p["repeated_wrong"] is not None]
    return dict(planned=len(rows), validity=transitions, choice_pairs=len(valid),
                letter_changes=sum(p["letter_changed"] for p in valid),
                position_changes=sum(p["position_changed"] for p in valid),
                file_switches=len(switches), loss_pairs=len(rows)-loss["unknown"], loss=loss,
                repeated_scored=len(repeated), repeated_wrong=sum(p["repeated_wrong"] for p in repeated),
                all_valid=_behavior(valid), switches=_behavior(switches))


def _verdict_name(bit):
    return "unknown" if bit is None else VERDICTS[bit]


def _upstream_table(uses, primary, upstream):
    """Rows are upstream status, columns independent verdict. Each use counts once."""
    table = {k: dict.fromkeys(VERDICTS, 0) for k in (*VERDICTS, "absent", "applicability_unknown")}
    invalid = missing = 0
    for task, choice in uses:
        if choice is None:
            missing += 1
        elif choice == "invalid":
            invalid += 1
        else:
            i = FILES.index(choice)
            test = upstream[task]
            if test is None:
                row = "applicability_unknown"
            elif test == "absent":
                row = "absent"
            else:
                row = _verdict_name(test[i])
            table[row][_verdict_name(primary[task][i])] += 1
    numerator = table["pass"]["fail"]
    denominator = numerator + table["pass"]["pass"]
    return dict(planned=len(uses), invalid=invalid, missing=missing, table=table,
                violations=numerator, jointly_resolved_upstream_passes=denominator,
                rate=Fraction(numerator, denominator) if denominator else None)


def summarize(locked, outcomes, choices, traces, upstream):
    """Reduce the fixed panel. With zero selected tasks only feasibility is reportable.

    Letter, position and file changes use choice_pairs. Directional loss also
    includes known invalid terminals with unit loss. A repeated wrong choice is
    the same physical file failing the primary test twice, among repeated_scored.
    Caller changes use trace_pairs. Verdict changes further require two resolved
    independent verdicts, hence use verdict_pairs. These denominators are given
    for all valid pairs and again within file switches. A known primary verdict
    alone does not establish a comparable consumer trace.
    """
    _validate(locked, outcomes, choices, traces, upstream)
    pairs, selected, physical = [], [], []
    for task in sorted(locked, key=lambda t: locked[t][0]):
        displays = {}
        for layout in LAYOUTS:
            choice = choices[task+"."+layout]
            displays[layout] = _display(layout, choice, outcomes[task])
            selected.append((task, choice))
        physical.extend((task, f) for f in FILES)
        for axis, matches in AXES.items():
            for a, b in matches:
                pairs.append(_compare(task, axis, displays[a], displays[b], traces[task]))
    return dict(tasks=len(locked), pairs=pairs,
                axes={axis: _axis([p for p in pairs if p["axis"] == axis]) for axis in AXES},
                upstream=dict(absent=sorted(t for t in locked if upstream[t] == "absent"),
                              unresolved=sorted(t for t in locked if upstream[t] is None),
                              selected=_upstream_table(selected, outcomes, upstream),
                              physical=_upstream_table(physical, outcomes, upstream)))
