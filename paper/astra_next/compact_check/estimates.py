"""Complete-schedule estimands. Work in possible requests, never fractional trials."""
from collections import Counter
from itertools import pairwise

from .plans import BASELINE, VIEWS, cell
from .records import compare, require, sha, subset


POLICIES = ("strict", "guarded")
GOALS = ("preserve", "repair")


def requirements(m):
    """Enumerate the ten equiprobable cards or one binding instruction."""
    if m["view"] == "confirmed":
        return (m["confirmation"],)
    matches = 5 if m["view"] == "masked" else m["n"]
    return tuple(m["producer"] if i < matches else 1-m["producer"] for i in range(10))


def table(direct):
    book = {}
    for delivery in direct:
        c = cell(delivery.row)
        if c[3] == "confirmed":
            key = c[:3]
            group = book.setdefault(key, {})
            require(c[-1] not in group, "duplicate confirmation")
            group[c[-1]] = delivery
    require(all(set(pair) == {0, 1} for pair in book.values()), "incomplete confirmation pair")
    return book


def losses(book, policy):
    totals = Counter()
    for pair in book.values():
        a, b = pair[0], pair[1]
        files = (a.file(policy), b.file(policy))
        modes = (a.mode(policy), b.mode(policy))
        if a.receipt == b.receipt:
            require(files[0] == files[1], "identical receipts yielded different files")
        if files[0] == files[1]:
            require(modes[0] == modes[1], "different modes for one file")
        successes = int(modes[0] == 0) + int(modes[1] == 1)
        steps = [2, len({a.receipt, b.receipt}), len(set(files)-{None}),
                 len(set(modes)-{None}), successes]
        require(steps == sorted(steps, reverse=True), "nonmonotone pair counts")
        totals.update(dict(zip(("receipt", "insertion", "behavior", "assignment"),
                               (a-b for a, b in pairwise(steps)), strict=True)))
    return dict(totals)


def tool_table(cases, records):
    """Recover tool availability from the displayed probes, ignoring choice summaries."""
    result = {}
    for item in records:
        uid, start = item["uid"], item["start"]
        compare(item["source_sha256"], sha(cases[uid]["files"][start]), "tool installation")
        for call in item["probes"]:
            if call["index"] != 0:
                continue
            k = uid, start, call["producer"]
            require(k not in result, "duplicate displayed tool probe")
            options = call["eligible"]
            result[k] = len(options) == 1
            if result[k]:
                candidate = item["alternatives"][options[0]]
                compare(candidate["complete"], 1-start, "tool standalone mode")
                require(candidate["tree"]["passes"][1-start] is True, "tool integration")
    expected = {(u, s, p) for u in cases for s in (0, 1) for p in (0, 1)}
    require(set(result) == expected, "tool context coverage")
    return result


def choices(delivery, earlier, decisions, book, tools, policy):
    m = delivery.row
    k = cell(m)
    installed = m["start"]
    requested = requirements(m)
    best = installed if requested.count(installed)*2 >= len(requested) else 1-installed
    one = decisions[k]
    if one is None:
        intended = actual = installed if policy == "guarded" else None
    else:
        intended = one
        actual = book[k[:3]][one].mode(policy)
    offered = tools[k[:3]]
    return dict(direct=delivery.mode(policy), edit=earlier[k].mode(policy), keep=installed,
                one_perfect=intended, one_lookup=actual, ideal_choice=best,
                one_tool=intended if offered or intended is None else installed,
                optimal_tool=best if offered else installed,
                optimal_lookup=book[k[:3]][best].mode(policy))


def tally(sample):
    """Compute matched gains and losses as set differences of served assignments."""
    require(sample, "empty sample")
    methods = tuple(sample[0][1])
    universe = {g: set() for g in GOALS}
    correct = {g: {name: set() for name in methods} for g in GOALS}
    stages = Counter()
    for i, (row, actions) in enumerate(sample):
        worlds = requirements(row)
        for target in range(2):
            first, last = actions["one_perfect"], actions["one_lookup"]
            state = "missing" if first is None else "right" if first == target else "wrong"
            served = "neither" if last is None else "served" if last == target else "failed"
            stages[state+"_"+served] += worlds.count(target)
        for j, required in enumerate(worlds):
            goal = "preserve" if required == row["start"] else "repair"
            universe[goal].add((i, j))
            for method, output in actions.items():
                if output == required:
                    correct[goal][method].add((i, j))
    denominator = len(universe["preserve"])
    require(denominator == len(universe["repair"]) > 0, "asymmetric denominator")
    result = {name: dict(n=len(sample), denominator=denominator,
                        **{g: len(correct[g][name]) for g in GOALS}) for name in methods}
    result["selection_by_delivery"] = dict(stages)
    if sample[0][0]["view"] == "confirmed":
        result["paired"] = {}
        for goal in GOALS:
            old, new = correct[goal]["edit"], correct[goal]["direct"]
            require(new == correct[goal]["optimal_lookup"], "confirmed lookup identity")
            result["paired"][goal] = dict(both=len(new & old), neither=len(universe[goal]-(old|new)),
                                          gain=len(new-old), loss=len(old-new),
                                          n=denominator, delta=len(new)-len(old))
    return result


def difference(data):
    delta = {g: data["direct"][g]-data["edit"][g] for g in GOALS}
    return dict(improved=delta["repair"] > 0 and delta["preserve"] >= 0,
                repair_delta=delta["repair"], preserve_delta=delta["preserve"])


def bounds(result):
    # Complete archives imply degenerate marginal intervals.
    direct, edit = result["direct"], result["edit"]
    data = dict(n=direct["n"], graded=direct["n"], denominator=direct["denominator"])
    for goal in GOALS:
        data[goal] = dict(bounds=[direct[goal]]*2, unknown_mass=0, edit=edit[goal],
                          delta=[direct[goal]-edit[goal]]*2)
    return data


def delivery_counts(sample):
    parts = Counter()
    for item in sample:
        if item.source is None:
            parts["rejected"] += 1
        elif item.row["joint"] is None:
            parts["neither"] += 1
        elif item.row["joint"] == item.row["start"]:
            parts["installed"] += 1
        else:
            parts["alternative"] += 1
    return dict(n=len(sample), cutoff=sum(x.receipt[0] == "length" for x in sample),
                kinds=dict(Counter(x.row["kind"] for x in sample)), behaviors=dict(parts))


def check_profile(p, direct, earlier, decisions, info, tools, saved):
    require(len(direct) == len(saved["grades"]) == 320, "incomplete project outcomes")
    require({cell(g.row) for g in direct} == set(earlier) == set(decisions), "matched assignments")
    for delivery, row in zip(direct, saved["grades"], strict=True):
        compare(row, delivery.row, p+" "+delivery.row["trial_id"])
    owner = {uid: item["repository"].partition("/")[0].lower() for uid, item in info.items()}
    book = table(direct)
    require(len(book) == 40, "wrong number of confirmation pairs")
    estimates = saved["estimates"]
    compare(saved["observed"], delivery_counts(direct), "delivery counts")
    for field, values in (("view", VIEWS), ("uid", owner)):
        tab = {v: delivery_counts([g for g in direct if g.row[field] == v]) for v in values}
        compare(saved["by_view" if field == "view" else "by_project"], tab, field)
    text_pairs = sum(a[0].receipt[1] == a[1].receipt[1] for a in book.values())
    receipt_pairs = sum(a[0].receipt == a[1].receipt for a in book.values())
    subset(estimates, dict(pairs=40, same_text=text_pairs, same_receipts=receipt_pairs,
                           text_ceiling=80-text_pairs), "response collisions")
    summary = {}
    for policy in POLICIES:
        chosen = [(x.row, choices(x, earlier, decisions, book, tools, policy)) for x in direct]
        overall = {}
        for view in VIEWS:
            sample = [(m, a) for m, a in chosen if m["view"] == view]
            totals = tally(sample)
            compare(estimates["all"][policy][view], totals, f"{policy} {view}")
            compare(saved["bounds"][policy][view], bounds(totals), "completed endpoint bounds")
            for uid in owner:
                project = [(m, a) for m, a in sample if m["uid"] == uid]
                compare(estimates["projects"][uid][policy][view], tally(project),
                        f"{uid} {policy} {view}")
            overall[view] = totals
        confirmed = overall["confirmed"]
        for left_out in set(owner.values()):
            remaining = [(r, a) for r, a in chosen if r["view"] == "confirmed"
                         and owner[r["uid"]] != left_out]
            tab = tally(remaining)
            expected = {k: tab[k] for k in ("direct", "edit", "paired")}
            expected["comparison"] = difference(tab)
            compare(estimates["owner_omissions"][left_out][policy], expected,
                    f"{policy} omit {left_out}")
        counts = losses(book, policy)
        require(sum(counts.values()) == 80-sum(confirmed["direct"][g] for g in GOALS),
                "pair-loss identity")
        compare(estimates["losses"][policy], counts, f"{policy} loss types")
        if policy == "strict":
            compare(confirmed["edit"], dict(n=80, denominator=40, preserve=BASELINE[p], repair=0),
                    "previous strict Confirmed totals")
            compare(estimates["primary"], difference(confirmed), "improvement rule")
            summary["primary"] = difference(confirmed)
        summary[policy] = dict(direct={v: overall[v]["direct"] for v in VIEWS},
                               edit=confirmed["edit"], losses=counts)
    return summary
