"""Exact finite-panel accounting. No collection, model, tests of candidates or external imports."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product

P, M, I = "previous", "merged", "invalid"
W, S = "withheld", "shown"
ARMS = (W, S)
LAYOUTS = ("00", "01", "10", "11")
AXES = {"relabel": ((0, 3), (1, 2)), "order": ((0, 1), (2, 3))}
METRICS = (
    "withheld_minus_shown", "previous_minus_shown", "merged_minus_shown",
    "uniform_minus_shown", "withheld_loss", "shown_loss",
    "previous_loss", "merged_loss", "uniform_loss",
)
PRIMARY = METRICS[0]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(outcomes, choices):
    require(type(outcomes) in (tuple, list) and len(outcomes) == 2 and
            all(x is None or type(x) is int and x in (0, 1) for x in outcomes),
            "expected two binary or unknown file verdicts")
    require(type(choices) is dict and set(choices) == set(ARMS), "require both arms")
    for arm in ARMS:
        row = choices[arm]
        require(type(row) in (tuple, list) and len(row) == 4 and
                all(x is None or type(x) is str and x in (P, M, I) for x in row),
                "four physical decisions in layout order required")


def _file_states(outcomes):
    return product(*((0, 1) if v is None else (v,) for v in outcomes))


def _totals(row, p, m):
    """Distinct (loss, number choosing merged, number invalid) counts among completions."""
    cost = {P: p, M: m, I: 1}
    totals = {(0, 0, 0)}
    for choice in row:
        allowed = (P, M, I) if choice is None else (choice,)
        totals = {(n + cost[a], q + int(a == M), v + int(a == I))
                  for n, q, v in totals for a in allowed}
    return totals


def _possibilities(outcomes, choices):
    # A single completion fixes both physical verdicts for the entire task.
    for p, m in _file_states(outcomes):
        for (w, qw, vw), (s, qs, vs) in product(*(_totals(choices[a], p, m) for a in ARMS)):
            require(w - s == (qs - qw) * (p - m) - (vs - vw) * (1 - p),
                    "paired gain identity")
            # All units here are quarter-points of loss.
            yield (w - s, 4*p - s, 4*m - s, 2*(p + m) - s, w, s, 4*p, 4*m, 2*(p + m))


def _metrics(outcomes, choices):
    values = set(_possibilities(outcomes, choices))
    bounds = {name: (F(min(arr), 4), F(max(arr), 4))
              for name, arr in zip(METRICS, zip(*values), strict=True)}
    signs = sorted({(row[0] > 0) - (row[0] < 0) for row in values})
    return bounds, tuple(signs)


def bounds(outcomes, choices):
    """Sharp endpoints in loss units, including the two arms and all comparators."""
    validate(outcomes, choices)
    return _metrics(outcomes, choices)[0]


def _state(x):
    return "unknown" if x is None else x


def _display(choice, layout):
    # 0 is A or the first position. All candidate labels are decoded before scoring.
    letter = int(choice == M) ^ int(layout[0])
    return letter, letter ^ int(layout[1])


def _pairs(outcomes, comparisons):
    """Raw matched counts only. Preserve separate denominators and missing states."""
    keys = ("planned", "unknown_decision", "invalid_involved", "both_valid",
            "same_file", "same_passing", "same_failing", "same_unknown",
            "switch", "previous_to_merged", "merged_to_previous",
            "letter_change", "position_change", "switch_help", "switch_harm",
            "switch_tie", "switch_unknown", "help", "harm", "tie", "loss_unknown")
    result = Counter(dict.fromkeys(keys, 0))
    for a, b in product((P, M, I, None), repeat=2):
        result["actions/" + _state(a) + "/" + _state(b)] = 0
    for a, left, b, right in comparisons:
        result["planned"] += 1
        result["actions/" + _state(a) + "/" + _state(b)] += 1
        if a is None or b is None:
            result["unknown_decision"] += 1
        elif I in (a, b):
            result["invalid_involved"] += 1
        else:
            result["both_valid"] += 1
            result["same_file" if a == b else "switch"] += 1
            if a != b:
                result["previous_to_merged" if a == P else "merged_to_previous"] += 1
            else:
                verdict = outcomes[int(a == M)]
                result[{0: "same_passing", 1: "same_failing", None: "same_unknown"}[verdict]] += 1
            l1, p1 = _display(a, left)
            l2, p2 = _display(b, right)
            result["letter_change"] += int(l1 != l2)
            result["position_change"] += int(p1 != p2)
        # File outcomes remain shared even when the action is repeated.
        differences = set()
        for p, m in _file_states(outcomes):
            losses = {P: (p,), M: (m,), I: (1,), None: (p, m, 1)}
            differences.update(x - y for x, y in product(losses[a], losses[b]))
        change = ({1: "help", -1: "harm", 0: "tie"}[next(iter(differences))]
                  if len(differences) == 1 else "loss_unknown")
        result[change] += 1
        if a in (P, M) and b in (P, M) and a != b:
            result["switch_" + ("unknown" if change == "loss_unknown" else change)] += 1
    return dict(result)


def _counts(outcomes, choices):
    reports = {}
    reports["matched"] = _pairs(outcomes, (
        (choices[W][k], layout, choices[S][k], layout)
        for k, layout in enumerate(LAYOUTS)))
    for arm in ARMS:
        row = choices[arm]
        counts = {_state(x): row.count(x) for x in (P, M, I, None)}
        complete = all(x in (P, M) for x in row)
        counts["all_valid"] = int(complete)
        counts["all_same_file"] = int(complete and len(set(row)) == 1)
        counts["all_same_failing"] = int(counts["all_same_file"] and
                                         outcomes[int(row[0] == M)] == 1)
        reports[arm] = counts
        for axis, edges in AXES.items():
            reports[arm + "/" + axis] = _pairs(outcomes, (
                (row[a], LAYOUTS[a], row[b], LAYOUTS[b]) for a, b in edges))
    return reports


def task(outcomes, choices):
    validate(outcomes, choices)
    limits, signs = _metrics(outcomes, choices)
    facts = _counts(outcomes, choices)
    # When both decisions and verdicts are known the matched signs reconstruct the gain.
    matched = facts["matched"]
    if not matched["loss_unknown"]:
        exact = F(matched["help"] - matched["harm"], 4)
        require(limits[PRIMARY] == (exact, exact), "matched gain disagreement")
    return dict(outcomes=tuple(outcomes), choices={arm: tuple(choices[arm]) for arm in ARMS},
                bounds=limits, signs=signs, counts=facts)


def _average(rows):
    """Equal positive weights. Independent missingness across tasks, never within one."""
    if not rows:
        return None
    return {name: tuple(sum(row[name][side] for row in rows) / len(rows)
                        for side in range(2)) for name in METRICS}


def _panel_counts(tasks):
    template = _counts((None, None), {arm: (None,)*4 for arm in ARMS})
    aggregate = {group: dict.fromkeys(row, 0) for group, row in template.items()}
    cells = dict.fromkeys(("pass_pass", "pass_fail", "fail_pass", "fail_fail", "unknown"), 0)
    wtl = {(0, 0, 0)}
    for result in tasks.values():
        for group, row in result["counts"].items():
            for key, count in row.items():
                aggregate[group][key] += count
        p, m = result["outcomes"]
        key = "unknown" if None in (p, m) else "_".join(("pass", "fail")[x] for x in (p, m))
        cells[key] += 1
        wtl = {(w + int(s > 0), t + int(s == 0), l + int(s < 0))
               for w, t, l in wtl for s in result["signs"]}
    return aggregate, cells, tuple(sorted(wtl)) if tasks else ()


def reduce_panel(locked, outcomes, choices):
    """Analyze one locked partition of at most 30 tasks. Empty estimands are None."""
    require(all(type(v) is dict for v in (locked, outcomes, choices)) and
            locked.keys() == outcomes.keys() == choices.keys() and len(locked) <= 30,
            "preserve every selected task")
    tasks, repos, groups = {}, {}, defaultdict(list)
    for key, pair in locked.items():
        require(type(key) is str and key.strip() and type(pair) in (list, tuple) and
                len(pair) == 2, "task or membership")
        repo, group = pair
        require(type(repo) is int and repo > 0 and repo not in repos and
                type(group) is str and group.strip(), "one task per repository and a component")
        tasks[key] = task(outcomes[key], choices[key])
        repos[repo] = tasks[key]["bounds"]
        groups[group].append(repo)
    counts, cells, wtl = _panel_counts(tasks)
    means = {g: _average([repos[r] for r in members]) for g, members in groups.items()}
    def omit(members):
        return _average([row for r, row in repos.items() if r not in members])
    return dict(n=len(tasks), tasks=tasks, panel=_average(list(repos.values())),
                counts=counts, file_cells=cells, feasible_win_tie_loss=wtl,
                members={g: tuple(sorted(rows)) for g, rows in groups.items()},
                component_means=means, equal_components=_average(list(means.values())),
                omit_repo={r: omit({r}) for r in repos},
                omit_component={g: omit(set(members)) for g, members in groups.items()})
