"""Recount the clarification policy replay using exact arithmetic and no study imports."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
OFFERS = {
    "open": (8, 20),
    "cheap": (8, 5),
    "standard": (8, 20),
    "expensive": (8, 45),
    "unavailable": (0, 20),
}
ACTIONS = ("ask", "keep", "switch")  # Priority on equal losses
STATES = ("R", "K", "F")


def require(condition, description):
    if not condition:
        raise ValueError(description)


class Case(NamedTuple):
    faulty: Q
    timely: Q
    fee: Q


def cases(offer):
    rate, price = OFFERS[offer]
    return tuple(Case(Q(n, 10), Q(rate, 10), Q(price, 100)) for n in (1, 4, 5, 6, 9))


@cache
def branch(row, action, state):
    """Integrate a fixed action over the goal and the independent deadline draw."""
    b, a, c = row
    asked = action == "ask"
    total = Counter()
    for faulty, arrives in product((False, True), repeat=2):
        weight = (b if faulty else 1 - b) * (a if arrives else 1 - a)
        timely = asked and arrives
        demand = action == "switch" or (timely and faulty)
        delivered = state if demand else "K"
        preserved = not faulty and delivered == "K"
        repaired = faulty and delivered == "R"
        failed = not (preserved or repaired)
        for key, value in dict(
            n=1, faulty=faulty, working=not faulty, ask=asked, timely=timely,
            switch=action == "switch", keep=action == "keep", demand=demand,
            repaired=repaired, preserved=preserved, fee=c * asked,
            loss=failed + c * asked,
        ).items():
            total[key] += weight * value
    return total


@cache
def choose(row, repair, damage):
    """Compute the Bayes rule directly from the three possible deliveries."""
    require(0 <= repair <= damage <= 1, "incoherent ticket estimates")
    prior = {"R": repair, "K": 1 - damage, "F": damage - repair}
    loss = {
        act: sum(prior[s] * branch(row, act, s)["loss"] for s in STATES)
        for act in ACTIONS
    }
    b, a, c = row
    strict = a * repair > 0 and c / (a * repair) < b < (damage - c) / (damage + (1 - a) * repair)
    require(strict == (loss["ask"] < min(loss["keep"], loss["switch"])), "ASK interval")
    return min(ACTIONS, key=loss.get)


@cache
def regrets(row):
    result = {act: {} for act in ACTIONS}
    for state in STATES:
        loss = {act: branch(row, act, state)["loss"] for act in ACTIONS}
        for act in ACTIONS:
            result[act][state] = loss[act] - min(loss.values())
    return result


class Plan(NamedTuple):
    actions: tuple
    intercept: Q
    slope: Q

    def at(self, t):
        return self.intercept + self.slope * t


class Game(NamedTuple):
    value: Q
    t: Q
    lotteries: tuple


def solve(rows, *, unique=True):
    """Generate deterministic plans until two of them certify the exact value."""
    tables = [regrets(row) for row in rows]

    def support(t):
        # A pure plan minimizes expected regret at fixed odds of R versus F.
        for table in tables:
            costs = {act: t * x["R"] + (1 - t) * x["F"] for act, x in table.items()}
            best = min(costs.values())
            yield tuple(act for act in ACTIONS if costs[act] == best)

    def response(t):
        actions = tuple(active[0] for active in support(t))
        outcomes = [table[act] for table, act in zip(tables, actions, strict=True)]
        return Plan(actions, sum(x["F"] for x in outcomes), sum(x["R"] - x["F"] for x in outcomes))

    left, right = response(Q(0)), response(Q(1))
    require(left.slope >= 0 >= right.slope, "invalid endpoint slopes")
    if left.slope == 0 or right.slope == 0:
        t = Q(0 if left.slope == 0 else 1)
        left = right = response(t)
    else:
        seen = set()
        while True:
            t = (right.intercept - left.intercept) / (left.slope - right.slope)
            require(0 < t < 1 and (left, right) not in seen, "no progress in plan search")
            seen.add((left, right))
            plan = response(t)
            if plan.at(t) == left.at(t):
                break
            require(plan.at(t) < left.at(t), "invalid best response")
            if plan.slope == 0:
                left = right = plan
                break
            if plan.slope > 0:
                left = plan
            else:
                right = plan

    # A tie in more than one distinct row could change empirical action totals.
    # The pooled objective uses only its bound and needs no unique optimizer.
    if unique:
        ties = [(table, acts) for table, acts in zip(tables, support(t), strict=True) if len(acts) > 1]
        if ties:
            require(0 < t < 1 and len(ties) == 1 and len(ties[0][1]) == 2, "ambiguous minimax plan")
            table, acts = ties[0]
            require(len({table[act]["R"] - table[act]["F"] for act in acts}) == 2,
                    "indistinguishable regret lines")
    weight = Q(1) if left == right else -right.slope / (left.slope - right.slope)
    require(0 <= weight <= 1, "invalid mixing weight")
    lotteries = tuple(
        {act: weight * (act == x) + (1 - weight) * (act == y) for act in ACTIONS}
        for x, y in zip(left.actions, right.actions, strict=True)
    )
    worst = max(
        sum(mix[act] * table[act][s] for mix, table in zip(lotteries, tables, strict=True) for act in ACTIONS)
        for s in STATES
    )
    lower = response(t).at(t)
    require(worst == lower, "primal and dual regret differ")
    return Game(worst / len(rows), t, lotteries)


class Ticket(NamedTuple):
    trial: str
    uid: str
    start: int
    owner: str
    state: str


def switches(records, owners):
    expected = set(product(owners, (0, 1), (0, 1)))
    out, trials = [], set()
    for row in records:
        uid, start, goal, trial = (row[k] for k in ("uid", "start", "goal", "trial_id"))
        require(type(start) is type(goal) is int and (uid, start, goal) in expected, "unexpected ticket")
        expected.remove((uid, start, goal))
        require(isinstance(trial, str) and trial and trial not in trials, "invalid ticket ID")
        trials.add(trial)
        valid, strict, guarded = (row[k] for k in ("valid", "strict", "guarded"))
        require(type(valid) is bool and (strict is None or (valid and type(strict) is int and strict in (0, 1))),
                "invalid strict ticket grade")
        actual = strict if valid else start
        require(type(actual) is type(guarded) and actual == guarded, "guarded ticket mismatch")
        if start != goal:
            state = {start: "K", goal: "R", None: "F"}[actual]
            out.append(Ticket(trial, uid, start, owners[uid], state))
    require(not expected, "missing ticket")
    return out


def calibrate(tickets):
    """Remove a whole owner, then normalize within each remaining owner."""
    counts = defaultdict(Counter)
    for x in tickets:
        counts[x.owner][x.state] += 1
    folds = {}
    for held in counts:
        train = [c for owner, c in counts.items() if owner != held]
        p = sum(Q(c["R"], c.total()) for c in train) / len(train)
        d = 1 - sum(Q(c["K"], c.total()) for c in train) / len(train)
        folds[held] = (p, d)
    return folds


def replay(tickets, games):
    folds = calibrate(tickets)
    panels, by_owner = {}, {}
    for offer in OFFERS:
        singles, shared = games[offer]
        by_policy = defaultdict(lambda: defaultdict(Counter))
        for i, row in enumerate(cases(offer)):
            for ticket in tickets:
                state = ticket.state
                best = choose(row, Q(state == "R"), Q(state != "K"))
                decisions = {
                    "keep": {"keep": Q(1)},
                    "ideal_rule": {choose(row, Q(1), Q(1)): Q(1)},
                    "other_owners": {choose(row, *folds[ticket.owner]): Q(1)},
                    "oracle": {best: Q(1)},
                    "minimax": singles[i].lotteries[0],
                    "shared": shared.lotteries[i],
                }
                for policy, lottery in decisions.items():
                    totals = by_policy[policy][ticket.owner]
                    for act, mass in lottery.items():
                        if mass:
                            # The two producers give each posterior twice per ticket.
                            for key, value in branch(row, act, state).items():
                                totals[key] += 2 * mass * value
        panels[offer] = {}
        by_owner[offer] = {owner: {} for owner in folds}
        for policy, owner_totals in by_policy.items():
            total = Counter()
            for owner, scores in owner_totals.items():
                total.update(scores)
                by_owner[offer][owner][policy] = 100 * scores["loss"] / scores["n"]
            require(total["n"] == 200 and total["faulty"] == total["working"] == 100,
                    "unbalanced decisions")
            require(total["n"] == total["ask"] + total["keep"] + total["switch"], "invalid action mass")
            require(total["loss"] == 200 - total["repaired"] - total["preserved"] + total["fee"],
                    "loss accounting")
            total["mean_points"] = 100 * total["loss"] / total["n"]
            total["owner_points"] = 100 * sum(x["loss"] / x["n"] for x in owner_totals.values()) / len(folds)
            panels[offer][policy] = total
        oracle = panels[offer]["oracle"]["loss"]
        for scores in panels[offer].values():
            scores["excess"] = scores["loss"] - oracle
            require(scores["excess"] >= 0, "policy beats oracle")
        require(panels[offer]["minimax"]["excess"] <= 40 * sum(x.value for x in singles),
                "individual regret exceeded")
        require(panels[offer]["shared"]["excess"] <= 200 * shared.value, "shared regret exceeded")
    require(panels["open"] == panels["standard"], "display affected replay")
    return folds, panels, by_owner


def design():
    # Published predictions in clarify/README.md and query_audit/README.md.
    # Columns are ideal asks, ideal points, separate and shared regret in points, and dual t.
    references = {
        "open": (120, 22, Q(137, 18), Q(31, 5), Q(1, 2)),
        "cheap": (160, Q(62, 5), Q(1277, 288), Q(31, 8), Q(5, 32)),
        "standard": (120, 22, Q(137, 18), Q(31, 5), Q(1, 2)),
        "expensive": (0, 30, Q(40, 9), Q(10, 3), Q(2, 3)),
        "unavailable": (0, 30, Q(40, 9), Q(10, 3), Q(2, 3)),
    }
    games = {}
    for offer in OFFERS:
        rows = cases(offer)
        ideal = [branch(row, choose(row, Q(1), Q(1)), "R") for row in rows]
        singles = tuple(solve([row]) for row in rows)
        shared = solve(rows)
        actual = (40 * sum(x["ask"] for x in ideal), 20 * sum(x["loss"] for x in ideal),
                  20 * sum(game.value for game in singles), 100 * shared.value, shared.t)
        require(actual == references[offer], f"design check for {offer} failed with {actual}")
        games[offer] = singles, shared
    pooled = solve([row for offer in OFFERS for row in cases(offer)], unique=False)
    require((pooled.value * 100, pooled.t) == (Q(106, 25), Q(1, 2)), "pooled game")
    return games


def synthetic(games):
    # Exact indifference at either end of the ASK interval, then a direct tie.
    for b in (Q(1, 4), Q(2, 3)):
        require(choose(Case(b, Q(4, 5), Q(1, 5)), Q(1), Q(1)) == "ask", "fee tie")
    require(choose(cases("unavailable")[2], Q(1), Q(1)) == "keep", "direct tie")
    for price, action in ((15, "ask"), (16, "ask"), (17, "keep")):
        at_peak = Case(Q(4, 5), Q(4, 5), Q(price, 100))
        require(choose(at_peak, Q(1, 4), Q(1)) == action, "maximum fee with imperfect execution")
    row = cases("standard")[3]
    require(choose(row, Q(1, 4), Q(1)) == "keep", "fallible ticket")
    require(solve([row]).lotteries[0]["ask"] == Q(7, 12), "one-row lottery")

    # Two projects of the same owner repair, one other fails both suites, seven
    # retain through valid and invalid deliveries. All preservation controls fail.
    owners = {i: max(i, 1) for i in range(10)}
    records = []
    for i, start, goal in product(owners, (0, 1), (0, 1)):
        valid = start == goal or i <= 2 or start == 0
        strict = None
        if start != goal and valid and i != 2:
            strict = goal if i < 2 else start
        records.append(dict(uid=i, trial_id=str(len(records)), start=start, goal=goal, valid=valid,
                            strict=strict, guarded=strict if valid else start))
    tickets = switches(records, owners)
    require(Counter(x.state for x in tickets) == dict(R=4, F=2, K=14), "ticket classification")
    folds, panels, by_owner = replay(tickets, games)
    require(folds[1] == (0, Q(1, 8)) and folds[2] == (Q(1, 8), Q(1, 8))
            and folds[3] == (Q(1, 8), Q(1, 4)), "owner exclusion or weighting")
    standard = panels["standard"]
    require(standard["ideal_rule"]["mean_points"] == Q(271, 5) and standard["ideal_rule"]["demand"] == 88,
            "synthetic ideal execution")
    require(standard["other_owners"]["switch"] == 36 and standard["other_owners"]["mean_points"] == 51,
            "synthetic calibrated policy")
    require(by_owner["standard"][1]["oracle"] == 22, "synthetic two-project owner")
    require(standard["oracle"]["mean_points"] == Q(222, 5) and standard["oracle"]["owner_points"] == Q(422, 9),
            "synthetic owner means")
    for bad in (records[:-1], records + records[:1], records[:-1] + [dict(records[-1], guarded=0)]):
        try:
            switches(bad, owners)
        except ValueError:
            continue
        raise ValueError("bad synthetic roster accepted")


def profile(records, owners, games):
    """Convert the independent counts to the published field names and units."""
    tickets = switches(records, owners)
    counts = Counter(x.state for x in tickets)
    folds, panels, owners_by_offer = replay(tickets, games)
    arms = {}
    for offer, policies in panels.items():
        shared = games[offer][1]
        totals = {}
        for policy, c in policies.items():
            totals[policy] = dict(
                n=int(c["n"]), working=c["working"], faulty=c["faulty"],
                questions=c["ask"], informative=c["timely"], orders=c["demand"],
                kept=c["preserved"], repaired=c["repaired"], fee=c["fee"],
                loss=c["loss"], excess=c["excess"], mean_points=c["mean_points"],
            )
        arms[offer] = dict(
            totals=totals,
            by_owner_points=owners_by_offer[offer],
            equal_owner_points={name: c["owner_points"] for name, c in policies.items()},
            minimax_per_ticket=dict(
                bound=shared.value, dual=shared.t,
                policy=[[x["keep"], x["switch"], x["ask"]] for x in shared.lotteries],
            ),
        )
    return dict(arms=arms, calibration=folds,
                switch_tickets=dict(repair=counts["R"], retain=counts["K"], fail=counts["F"]))


def compare(expected, actual, path="query_value"):
    if isinstance(expected, Q):
        expected = str(expected)
    if isinstance(expected, tuple):
        expected = list(expected)
    require(type(expected) is type(actual), f"{path} has wrong type")
    if isinstance(expected, dict):
        require(expected.keys() == actual.keys(), f"{path} has different keys {expected.keys() ^ actual.keys()}")
        for key in expected:
            compare(expected[key], actual[key], f"{path}.{key}")
    elif isinstance(expected, list):
        require(len(expected) == len(actual), f"{path} has wrong length")
        for i, (x, y) in enumerate(zip(expected, actual, strict=True)):
            compare(x, y, f"{path}[{i}]")
    else:
        require(expected == actual, f"{path} recount gives {expected!r}, report gives {actual!r}")


def read(relative):
    def unique_keys(pairs):
        result = dict(pairs)
        require(len(pairs) == len(result), f"duplicate key in {relative}")
        return result

    return json.loads((ROOT / relative).read_bytes(), object_pairs_hook=unique_keys)


def sealed(games):
    roster = read("upstream/provenance.json")
    owners = {uid: item["repository"].split("/")[0].lower() for uid, item in roster.items()}
    require(set(owners) == {f"U{i:02}" for i in range(1, 11)} and len(set(owners.values())) == 9,
            "unexpected project roster")
    audit = read("ticket_audit/results.json")
    require(audit["discrepancies"] == 0 and set(audit["profiles"]) == {"t", "g"}, "ticket audit incomplete")
    profiles = {p: profile(data["tickets"], owners, games) for p, data in audit["profiles"].items()}
    expected = dict(profiles=profiles, owners=owners, clarification_sha256=audit["clarification_results_sha256"])
    compare(expected, read("query_value/results.json"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sealed", action="store_true", help="Also verify both saved policy replays")
    args = parser.parse_args()
    try:
        games = design()
        synthetic(games)
        print("Verified synthetic tickets, five offers and the pooled minimax bound.")
        if args.sealed:
            sealed(games)
            print("Matched 60 policy totals, 540 owner means, 18 calibration pairs and every other report field.")
    except (OSError, ValueError, KeyError, TypeError, IndexError) as error:
        raise SystemExit(f"Query recount failed at {error}") from error


if __name__ == "__main__":
    main()
