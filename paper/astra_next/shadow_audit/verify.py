"""Enumerate the paid, independent-draw and selective policies from sealed inputs."""

import argparse
from collections import Counter
import gzip
import hashlib
import itertools
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MASS = 10 ** 3  # goal, independent goal, arrival
TENTHS = MASS // 100  # 100 points per mistake
OFFERS = {
    "open": (20, 8, "raw"),
    "cheap": (5, 8, "posterior"),
    "standard": (20, 8, "posterior"),
    "expensive": (45, 8, "posterior"),
    "unavailable": (20, 0, "posterior"),
}
ENDPOINTS = {"perfect": "selection", "implemented": "implementation"}
POLICIES = ("observed", "full", "selective")
PROJECTS = tuple(f"U{i:02d}" for i in range(1, 11))
BINARY = (0, 1)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def index_by_id(rows):
    items = {r["trial_id"]: r for r in rows}
    check(len(items) == len(rows), "duplicate trial identifier")
    return items


def correct_mass(score, endpoint):
    return score[endpoint, "preserved"] + score[endpoint, "repaired"]


def enumerate_case(meta, action, ticket_result):
    """Compress the 1,000 equally likely triples into eight weighted worlds."""
    start, producer = meta["start"], meta["producer"]
    n, a, price = meta["n"], meta["availability"], meta["price"]
    check(action in ("ASK", "LOG", "A", "B"), "unrecognized decision")
    check(ticket_result in (0, 1, None), "unrecognized ticket result")
    goals = ((producer, n), (1 - producer, 10 - n))
    arrival = ((True, a), (False, 10 - a))
    paid = Counter(ask=int(action == "ASK"), log=int(action == "LOG"))
    free = Counter()
    paid["fees"] = price * (paid["ask"] + paid["log"])
    for (goal, g), (other, h), (timely, k) in itertools.product(goals, goals, arrival):
        weight = g * h * k
        if action in ("A", "B"):
            order = shadow = meta["labels"].index(action)
        elif action == "ASK" and timely:
            order, shadow = goal, other
        else:
            order = shadow = start
        for score, requested in ((paid, order), (free, shadow)):
            switch = requested != start
            deployed = ticket_result if switch else start
            score["switches"] += weight * switch
            score["working" if goal == start else "faulty"] += weight
            outcome = "preserved" if goal == start else "repaired"
            score["perfect", outcome] += weight * (requested == goal)
            score["implemented", outcome] += weight * (deployed == goal)
    check(paid["working"] + paid["faulty"] == MASS, "incorrect probability mass")
    check(paid["switches"] == free["switches"], "switch probability changed")
    gross = {e: correct_mass(paid, e) - correct_mass(free, e) for e in ENDPOINTS}
    check(0 <= gross["implemented"] <= gross["perfect"], "unexpected information value")
    waive = action == "LOG" or (action == "ASK" and gross["perfect"] < price * TENTHS)
    return {"observed": paid, "full": free, "selective": free if waive else paid}


def summarize(scores):
    base = scores["observed"]
    result = {}
    for policy, totals in scores.items():
        saved = base["fees"] - totals["fees"]
        block = {
            "switches": totals["switches"],
            "fees": totals["fees"],
            "waived_fees": saved,
            "waived_ask": base["ask"] - totals["ask"],
            "waived_log": base["log"] - totals["log"],
        }
        for e in ENDPOINTS:
            value = {k: totals[e, k] for k in ("preserved", "repaired")}
            mistakes = totals["working"] + totals["faulty"] - correct_mass(totals, e)
            value["loss_tenths"] = mistakes + TENTHS * totals["fees"]
            if policy != "observed":
                for k in ("preserved", "repaired"):
                    value["gross_" + k] = base[e, k] - value[k]
                value["gross_tenths"] = value["gross_preserved"] + value["gross_repaired"]
                value["net_tenths"] = value["gross_tenths"] - TENTHS * saved
                difference = value["loss_tenths"] - result["observed"][e]["loss_tenths"]
                check(value["net_tenths"] == difference, "cost decomposition failed")
                if policy == "selective":
                    check(difference <= 0, "selective waiver increased loss")
            block[e] = value
        result[policy] = block
    return result


def score_cell(roster, paths, tickets, primary, audit):
    actions = Counter()
    totals = {k: Counter() for k in POLICIES}
    demand = Counter()
    ids = index_by_id(paths)
    check(ids.keys() == roster.keys(), "decision roster mismatch")
    for trial_id, meta in roster.items():
        action = ids[trial_id]["action"]  # never use realized goals, replies or outcomes
        actions[action] += 1
        ticket = tickets[meta["uid"], meta["start"]]
        outcomes = enumerate_case(meta, action, ticket["strict"])
        for policy, score in outcomes.items():
            totals[policy].update(score)
        if outcomes["observed"]["switches"]:
            demand[ticket["trial_id"]] += outcomes["observed"]["switches"]

    check(actions == audit["actions"] == primary["actions"], "action totals disagree")
    base = totals["observed"]
    check(base["working"] == base["faulty"] == 100 * MASS, "unbalanced starts")
    reuse = audit["expected_reuse"]
    check(reuse["units_per_decision"] == 100, "unexpected ticket demand units")
    expected = {key: v * 10 for key, v in reuse["demand_by_ticket"].items()}
    check(dict(demand) == expected, "ticket-level demand disagrees")
    report = summarize(totals)
    for e, original in ENDPOINTS.items():
        ref = audit[original]["observed"]
        check(ref == primary[original]["observed"], "primary and ticket audit disagree")
        for key, measured in {
            "price": base["fees"] * 10,
            "orders": base["switches"],
            "kept": base[e, "preserved"],
            "repaired": base[e, "repaired"],
            "working": base["working"],
            "faulty": base["faulty"],
            "loss": report["observed"][e]["loss_tenths"],
        }.items():
            check(ref[key] * 10 == measured, f"observed {e} {key} disagrees")
    return {
        "rows": len(ids), "actions": dict(actions),
        "working": base["working"], "faulty": base["faulty"],
        **report,
    }


def unpack(path, digest):
    data = gzip.decompress((ROOT / path).read_bytes())
    check(hashlib.sha256(data).hexdigest() == digest, f"digest mismatch in {path}")
    return data


def score_profile(name, primary, audit):
    plan = unpack(f"runs/clarify_{name}/plan.jsonl.gz", audit["plan_sha256"])
    assignments = index_by_id([json.loads(line) for line in plan.splitlines()])
    originals = index_by_id(primary["tickets"])
    checked = index_by_id(audit["tickets"])
    decisions = {arm: {} for arm in OFFERS}
    tickets = {}
    ticket_keys = set()
    for trial_id, row in assignments.items():
        meta = row["meta"]
        check(meta["labels"] in ("AB", "BA"), "unrecognized presentation")
        uid, start = meta["uid"], meta["start"]
        if meta["stage"] == "ticket":
            original, ticket = originals[trial_id], checked[trial_id]
            key = uid, start, meta["confirmation"]
            check(key == (ticket["uid"], ticket["start"], ticket["goal"]), "ticket key")
            check(key == (original["uid"], original["start"], original["confirmation"]),
                  "primary ticket key")
            check(ticket["strict"] == ticket["guarded"] == original["joint"],
                  "ticket outcome mismatch")
            ticket_keys.add(key)
            if meta["confirmation"] != start:
                tickets[uid, start] = ticket
        else:
            check(meta["stage"] == "decision", "unrecognized stage")
            arm = meta["arm"]
            offer = meta["price"], meta["availability"], meta["view"]
            check(offer == OFFERS[arm], "offer mismatch")
            decisions[arm][trial_id] = meta

    check(len(assignments) == 1040 and len(checked) == len(originals) == 40,
          "incomplete profile")
    check(ticket_keys == set(itertools.product(PROJECTS, BINARY, BINARY)), "ticket grid")
    grid = set(itertools.product(PROJECTS, BINARY, BINARY, (1, 4, 5, 6, 9)))
    cells = {}
    for arm, roster in decisions.items():
        keys = {(r["uid"], r["start"], r["producer"], r["n"]) for r in roster.values()}
        check(keys == grid and len(roster) == len(grid), "decision grid")
        source = primary["arms"][arm]
        cells[arm] = {
            "price": OFFERS[arm][0],
            "availability_tenths": OFFERS[arm][1],
            **score_cell(roster, source["paths"], tickets, source["all"], audit["arms"][arm]),
        }
    return cells


def replay():
    audit = json.loads((ROOT / "ticket_audit/results.json").read_bytes())
    check(audit["discrepancies"] == 0, "unresolved discrepancies in ticket audit")
    data = unpack("clarify/results.json.gz", audit["clarification_results_sha256"])
    primary = json.loads(data)["models"]
    check(set(primary) == set(audit["profiles"]) == {"g", "t"}, "unexpected profiles")
    return {
        "mass_per_decision": MASS,
        "tenths_per_point": TENTHS,
        "profiles": {p: score_profile(p, primary[p], audit["profiles"][p]) for p in "gt"},
    }


def self_test():
    meta = dict(start=0, producer=1, labels="BA", n=5, availability=8, price=40)

    # One fair coin for each goal, a 4/5 arrival chance and a tie at 40 points.
    tie = enumerate_case(meta, "ASK", 1)
    check(tie["selective"] == tie["observed"], "a tie should stay paid")
    outcome = summarize(tie)["full"]
    check(outcome["switches"] == 400 and outcome["waived_fees"] == 40, "tie workload")
    check(outcome["perfect"] == {
        "preserved": 300, "repaired": 200, "gross_preserved": 200,
        "gross_repaired": 200, "gross_tenths": 400, "net_tenths": 0, "loss_tenths": 500,
    }, "fair independent draw")

    # A switch that returns neither contract can still destroy preservation.
    broken = summarize(enumerate_case(dict(meta, price=41), "ASK", None))
    changed = broken["selective"]["implemented"]
    check(changed["gross_preserved"] == 200 and changed["gross_repaired"] == 0
          and changed["net_tenths"] == -210, "failed switch")
    stayed = summarize(enumerate_case(dict(meta, price=5), "ASK", 0))
    check(stayed["full"]["implemented"]["gross_tenths"] == 0 and
          stayed["selective"]["waived_ask"] == 0, "selection used the hidden ticket")

    # Unequal goal weights and reversed labels, including an immediate change.
    skew = dict(meta, start=1, n=9, price=20)
    case = enumerate_case(skew, "ASK", 0)
    check(case["observed"]["switches"] == 80 and case["selective"] == case["full"],
          "unequal weights")
    check(summarize(case)["full"]["perfect"]["gross_tenths"] == 144, "skewed query")
    for action, demand in (("A", 0), ("B", MASS)):
        direct = enumerate_case(skew, action, None)
        check(direct["observed"] == direct["full"] == direct["selective"] and
              direct["observed"]["switches"] == demand, "direct order changed")
    for action, a in (("LOG", 8), ("ASK", 0)):
        silence = summarize(enumerate_case(dict(skew, availability=a), action, 0))
        check(silence["selective"]["switches"] == 0 and
              silence["selective"]["perfect"]["net_tenths"] == -200, "unusable query")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", action="store_true",
                        help="also read the sealed study outputs and emit the replay as JSON")
    args = parser.parse_args()
    self_test()
    if args.sealed:
        print(json.dumps(replay(), indent=2, sort_keys=True))
    else:
        print("Synthetic independent-goal checks passed.")
