"""Score records supplied by a caller after validation. This module opens no outcomes."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import json

if __package__:
    from . import design as d
else:
    import design as d


def parse(end, labels):
    if end["finish"] != "stop":
        return None
    try:
        fields = json.loads(end["response"].strip(), object_pairs_hook=list)
    except (ValueError, RecursionError):
        return None
    return next((i for i, letter in enumerate(labels) if fields == [("answer", letter)]), None)


def items(blocks):
    for block in blocks.values():
        yield from block.items.values()


def counts(blocks, action):
    values = list(items(blocks))
    delivered = [i for i in values if action[i.trial] is not None]
    totals = dict(blocks=len(blocks), perfect=sum(all(action[i.trial] == i.target
                for i in b.items.values()) for b in blocks.values()),
                n=len(values), valid=len(delivered), invalid=len(values)-len(delivered),
                correct=sum(action[i.trial] == i.target for i in delivered),
                keep=sum(action[i.trial] == i.x.start for i in delivered),
                follow=sum(action[i.trial] == i.x.producer for i in delivered),
                A=sum(i.x.labels[action[i.trial]] == "A" for i in delivered))
    if all(b.favored is not None for b in blocks.values()):
        scores = [sum(action[b.items[name, *p].trial] == b.items[name, *p].target
                      for p in d.CORNERS) for b in blocks.values() for name in d.NAMES]
        totals.update(cubes=len(scores), perfect_cubes=scores.count(8),
                      above_six=sum(c > 6 for c in scores))
    return totals


def transitions(blocks, actions, new):
    stats = defaultdict(Counter)
    for key, block in blocks.items():
        for axis, a, b in d.edges(block, new):
            u, v = actions[a.trial], actions[b.trial]
            target = "flip" if a.target != b.target else "stable"
            for scope in ("all", key[1]):
                c = stats[f"{scope}/{axis}/{target}"]
                c["n"] += 1
                if u is None or v is None:
                    c["invalid"] += 1
                    continue
                c["same" if u == v else "different"] += 1
                c[f"target{b.target-a.target:+d}_observed{v-u:+d}"] += 1
                outcome = ("both" if u == a.target else "second") if v == b.target else (
                           "first" if u == a.target else "reversed")
                c[outcome] += 1
    return {k: dict(v, signed=str(F(v["both"]-v["reversed"], v["n"]))) for k, v in stats.items()}


def compare(blocks, actions, new):
    d.check(set(actions) == {i.trial for i in items(blocks)}, "action inventory")
    result = dict(total=counts(blocks, actions), edges=transitions(blocks, actions, new))
    for name, axis in (("project", 0), ("family", 1), ("installation", 2)):
        result[name] = {str(g): counts({k: b for k, b in blocks.items() if k[axis] == g}, actions)
                        for g in sorted({k[axis] for k in blocks})}
    if not new:
        losses = [F(0)]*4
        for item in items(blocks):
            u = actions[item.trial]
            costs = item.x.risks()
            lo, hi = (min(costs), max(costs)) if u is None else (costs[u], costs[u])
            for i, x in enumerate((lo, hi, lo-min(costs), hi-min(costs))):
                losses[i] += x
        result["mean_loss_regret_bounds"] = [str(x/len(actions)) for x in losses]
        return result
    result["favored"] = {name: counts({k: b for k, b in blocks.items()
                        if (b.favored == k[2]) == agrees}, actions)
                        for agrees, name in ((True, "installed"), (False, "alternative"))}
    cubes, arms = {}, defaultdict(Counter)
    for (uid, family, start), block in blocks.items():
        for name in d.NAMES:
            valid = mask = correct = 0
            for j, pt in enumerate(d.CORNERS):
                item = block.items[name, *pt]
                choice = actions[item.trial]
                which = "responsive" if pt[0] == int(family == "prior") else "constant"
                arms[which]["n"] += 1
                arms[which]["valid"] += choice is not None
                arms[which]["correct"] += choice == item.target
                if choice is not None:
                    valid |= 1 << j
                    mask |= choice << j
                    correct += choice == item.target
            cubes[f"{uid}/{family}/{start}/{name}"] = dict(valid=valid.bit_count(),
                         correct=correct, distance=d.distance(mask, valid))
    result["cubes"] = cubes
    result["arms"] = dict(arms)
    result["total"]["min_errors"] = sum(v["distance"] for v in cubes.values())
    return result


def baselines(blocks):
    choices = defaultdict(dict)
    for block in blocks.values():
        for i in block.items.values():
            x = i.x
            predictions = dict(keep=x.start, A=x.labels.index("A"), B=x.labels.index("B"),
                               eight=x.shortcut, producer=x.producer,
                               sign=x.producer ^ int(x.matches < 5), C=block.favored)
            for policy, action in predictions.items():
                choices[policy][i.trial] = action
    return {p: counts(blocks, act) for p, act in choices.items()}


def prefix(panel, pairs):
    """Bounds for a validated prefix. An observed invalid response is incorrect."""
    rows, blocks, _ = panel
    index = {item.trial: item for item in items(blocks)}
    d.check(len(pairs) <= len(rows), "too many trials")
    actions = {}
    for expected, (row, end) in zip(rows[:len(pairs)], pairs, strict=True):
        t = row["trial_id"]
        d.check(row == expected and end["trial_id"] == t and end["status"] == "received", "trial order")
        actions[t] = parse(end, index[t].x.labels)
    bounds = [sum(all((actions[i.trial] == i.target if i.trial in actions else fill)
                       for i in block.items.values()) for block in blocks.values())
              for fill in (False, True)]
    return actions, dict(received=len(actions), missing=len(rows)-len(actions),
                         invalid=sum(v is None for v in actions.values()), perfect_range=bounds)


def audit(sealed):
    """Input is {wave: (validated_header, ordered_(row,end)_pairs)} for all four waves."""
    d.check(set(sealed) == set(d.PINS), "four sealed waves required")
    design = d.load()
    for wave, (header, pairs) in sealed.items():
        d.check(header["wave"] == wave and header["count"] == len(pairs) == len(design[wave][0])
                and header["plan_sha256"] == d.PINS[wave], "incomplete or wrong roster")
    reports = {}
    for wave, (_, pairs) in sealed.items():
        panel = design[wave]
        actions, coverage = prefix(panel, pairs)
        new = wave.startswith("pivot_")
        report = compare(panel[1], actions, new)
        d.check(coverage["perfect_range"] == [report["total"]["perfect"]]*2, "perfect bounds")
        if new:
            report["baselines"] = baselines(panel[1])
        reports[wave] = report
    return reports
