"""Count worlds independently of the closed-form implementation scorer."""

from collections import Counter
from itertools import product

from ..consistency_edit.trace import require
from ..recount_aux.cards import context, tenths, OFFERS, RATES
from ..recount_aux.clarify import costs
from ..recount_aux.common import PROJECTS, BITS


POLICIES = ("observed", "always", "never", "threshold", "keep")


def delivery(ticket):
    return ticket["joint"] if ticket["valid"] else ticket["start"]


def choose(m):
    fee = costs(m)
    installed = m["labels"][m["start"]]
    opposite = m["labels"][1-m["start"]]
    direct = installed if fee[installed] <= fee[opposite] else opposite
    threshold = "ASK" if fee["ASK"] <= fee[direct] else direct
    return dict(observed=m["action"], always="ASK", never=direct, threshold=threshold, keep=installed)


def optimal(m):
    loss = costs(m)
    return loss.get(m["action"]) == min(loss.values())


def path(m, action, target, arrives, tickets, client=None):
    start = m["start"]
    asked = action in ("ASK", "LOG")
    timely = asked and arrives
    informative = timely and action == "ASK"
    if action in ("A", "B"):
        selected = m["labels"].index(action)
    else:
        selected = target if informative else start
    job = None if selected == start else tickets[m["uid"], start, selected]
    actual = start if job is None else delivery(job)
    reply = None
    if timely and client is not None:
        reply = client["ask_reply" if informative else "log_reply"]
    price = m["price"] if asked else 0
    return dict(trial_id=m["trial_id"], action=action, asked=asked, timely=timely, reply=reply,
                informative=informative, target=target, working=start == target,
                selected=selected, delivered=actual, ticket=job["trial_id"] if job else None,
                price=price, selection_ok=selected == target, success=actual == target,
                ideal_loss=price+100*(selected != target), implemented_loss=price+100*(actual != target))


def worlds(m, action, tickets):
    for target, available in product(BITS, (True, False)):
        arrival = m["availability"] if available else 10-m["availability"]
        mass = arrival * tenths(m, m["labels"][target])
        if mass:
            yield mass, path(m, action, target, available, tickets)


def integrated(paths, field):
    require(sum(w for w, _ in paths) == 100, "probability mass")
    ok = sum(w for w, r in paths if r[field])
    working = sum(w for w, r in paths if r["working"])
    kept = sum(w for w, r in paths if r["working"] and r[field])
    price, remainder = divmod(sum(w*r["price"] for w, r in paths), 100)
    require(not remainder, "action fee varied after the request")
    return dict(working=working, faulty=100-working, kept=kept, repaired=ok-kept,
                informative=sum(w for w, r in paths if r["informative"]),
                orders=sum(w for w, r in paths if r["ticket"] is not None),
                price=price, loss=price+100-ok)


def evaluate(m, tickets, clients):
    x = clients[context(m)]
    realized = path(m, m["action"], x["target"], x["slot"] < m["availability"], tickets, x)
    branches = {k: list(worlds(m, a, tickets)) for k, a in choose(m).items()}
    return dict(menu=m, realized=realized, expected=branches["observed"],
                selection={k: integrated(v, "selection_ok") for k, v in branches.items()},
                implementation={k: integrated(v, "success") for k, v in branches.items()})


def totals(entries):
    n = len(entries)
    den = n*50
    tally = {field: sum(r[field] for r in entries) for field in entries[0]}
    require(tally["faulty"] == tally["working"] == den, "unbalanced client masses")
    return dict(tally, rows=n, mean_loss=tally["loss"]/n,
                success=(tally["kept"] + tally["repaired"])/(2*den),
                preservation=tally["kept"]/den, repair=tally["repaired"]/den)


def summary(group):
    n = len(group)
    counts = Counter(r["menu"]["action"] or "invalid" for r in group)
    issued = counts["ASK"] + counts["LOG"]
    direct = [r["implementation"]["observed"] for r in group if r["menu"]["action"] in ("A", "B")]
    coverage = (dict(rows=len(direct), correct_mass=sum(i["kept"] + i["repaired"] for i in direct))
                if direct else {})
    result = dict(rows=n, actions=counts, questions=issued, direct_coverage=coverage,
                  optimal=sum(optimal(r["menu"]) for r in group), matched_budget={})
    for field in ("selection", "implementation"):
        values = {k: totals([r[field][k] for r in group]) for k in POLICIES}
        result[field] = values
        result["matched_budget"][field] = {
            k: (issued*values["always"][k] + (n-issued)*values["never"][k])/n
            for k in ("mean_loss", "success", "repair", "preservation")}
    return result


def realized(paths):
    return dict(rows=len(paths), working=sum(p["working"] for p in paths),
                faulty=sum(not p["working"] for p in paths),
                correct=sum(p["success"] for p in paths),
                being_kept=sum(p["working"] and p["success"] for p in paths),
                fixed=sum(not p["working"] and p["success"] for p in paths),
                questions=sum(p["asked"] for p in paths), on_time=sum(p["timely"] for p in paths),
                useful=sum(p["informative"] for p in paths),
                selection=sum(p["selection_ok"] for p in paths),
                **{k: sum(p[k] for p in paths) for k in ("price", "ideal_loss", "implemented_loss")})


def reuse(paths, unit, jobs):
    """Attribute the gap to repair losses or preservation gains, retaining ticket reuse."""
    tickets = {r["trial_id"]: r for r in jobs.values() if r["start"] != r["confirmation"]}
    require(len(tickets) == 20, "switch workload")
    demand, gains, losses = Counter(), Counter(), Counter()
    for w, r in paths:
        key = r["ticket"]
        if key is None:
            require(r["selection_ok"] == r["success"], "unissued deployment changed")
            continue
        job = tickets[key]
        condition = ("invalid" if not job["valid"] else "neither" if job["joint"] is None
                     else "stayed" if delivery(job) == job["start"] else "switched")
        demand[key] += w
        if r["selection_ok"] and not r["success"]:
            require(not r["working"], "lost preservation")
            losses[condition] += w
        if r["success"] and not r["selection_ok"]:
            require(r["working"], "additional repair")
            gains[condition] += w
    net = sum(w*(p["success"] - p["selection_ok"]) for w, p in paths)
    require(net == sum(gains.values()) - sum(losses.values()), "credit decomposition")
    return dict(units_per_decision=unit, decisions=sum(w for w, _ in paths)//unit,
                distinct_tickets=len(demand), demand=sum(demand.values()), demand_by_ticket=demand,
                gained_preservation=gains, lost_repair=losses, net_correct=net)


def arm(group, jobs):
    paths = [r["realized"] for r in group]
    details = summary(group)
    result = dict(all=details, realized=realized(paths), paths=paths,
                  by_task={u: summary([r for r in group if r["menu"]["uid"] == u]) for u in PROJECTS},
                  by_rate={str(n): summary([r for r in group if r["menu"]["n"] == n]) for n in RATES})
    expected = reuse([p for r in group for p in r["expected"]], 100, jobs)
    sample = reuse([(1, p) for p in paths], 1, jobs)
    choice = details["selection"]["observed"]
    actual = details["implementation"]["observed"]
    require(actual["orders"] == expected["demand"] and
            actual["kept"] - choice["kept"] == sum(expected["gained_preservation"].values()) and
            choice["repaired"] - actual["repaired"] == sum(expected["lost_repair"].values()) and
            result["realized"]["correct"] - result["realized"]["selection"] == sample["net_correct"],
            "implementation accounting")
    report = dict(expected_reuse=expected, realized_reuse=sample, realized=result["realized"], **details)
    return result, report


def paired(arms):
    indexed = {arm: {context(r["menu"]): r["menu"] for r in rows} for arm, rows in arms.items()}
    out = {}
    for a, b in (("open", "standard"), ("cheap", "standard"), ("standard", "expensive"),
                 ("standard", "unavailable")):
        pairs = [(m, indexed[b][k]) for k, m in indexed[a].items()]
        actions = [(x["action"], y["action"]) for x, y in pairs]
        out[f"{a}_to_{b}"] = dict(pairs=len(pairs),
            became_optimal=sum(not optimal(x) and optimal(y) for x, y in pairs),
            lost_optimal=sum(optimal(x) and not optimal(y) for x, y in pairs),
            added_ask=sum(x != "ASK" and y == "ASK" for x, y in actions),
            removed_ask=sum(x == "ASK" and y != "ASK" for x, y in actions),
            unchanged=sum(x == y for x, y in actions))
    return out


def controls(jobs):
    out = {}
    for label, keep in (("keep", True), ("switch", False)):
        rows = [job for (u, s, t), job in jobs.items() if (s == t) == keep]
        require(len(rows) == 20, "control denominator")
        out[label] = dict(rows=len(rows), valid=sum(r["valid"] for r in rows),
                          strict=sum(r["joint"] == r["confirmation"] for r in rows),
                          guarded=sum(delivery(r) == r["confirmation"] for r in rows))
    return out


def profile(records, jobs, clients, usage):
    arms = {a: [] for a in OFFERS.values()}
    for m in records:
        arms[m["arm"]].append(evaluate(m, jobs, clients))
    require(all(len(g) == len({context(r["menu"]) for r in g}) == 200 for g in arms.values()),
            "unpaired panels")
    tickets = [jobs[key] for key in sorted(jobs)]
    result = dict(usage=usage, tickets=tickets, ticket_controls=controls(jobs),
                  arms={}, comparisons=paired(arms))
    compact = [dict(trial_id=r["trial_id"], uid=r["uid"], start=r["start"], goal=r["confirmation"],
                    kind=r["kind"], valid=r["valid"], strict=r["joint"], guarded=delivery(r),
                    file=r.get("details", {}).get("file")) for r in tickets]
    report = dict(controls=result["ticket_controls"], tickets=compact, usage=usage, arms={})
    for name, group in arms.items():
        result["arms"][name], report["arms"][name] = arm(group, jobs)
    return result, report
