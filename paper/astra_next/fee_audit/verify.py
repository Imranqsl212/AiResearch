"""Post hoc fee-only substitutions. No model calls, file execution or sampling."""

import argparse
import gzip
import hashlib
import json
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OFFERS = {"open": (20, 8), "cheap": (5, 8), "standard": (20, 8),
          "expensive": (45, 8), "unavailable": (20, 0)}
STATES = tuple(product((False, True), "RKF"))  # faulty, effect of the switch ticket
PROJECTS = tuple(f"U{i:02}" for i in range(1, 11))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


class Outcome(NamedTuple):
    loss: int       # points
    kept: int       # remaining fields in hundredths of a decision
    repaired: int
    orders: int


def conditional(action, price, availability, installed, faulty, ticket, replace=None):
    """Within a fixed state, integrate the deadline or the direct lottery exactly.

    replace=None executes the original action. An integer is a switch percentage.
    Availability uses the roster's tenths.
    """
    if replace is not None:
        charge, orders = 0, replace
    else:
        charge = price if action in ("ASK", "LOG") else 0
        if action == "ASK":
            orders = 10 * availability if faulty else 0
        else:
            orders = 100 if action in ("A", "B") and action != installed else 0
    correct = (100 - orders) * int(not faulty)
    if ticket == ("R" if faulty else "K"):
        correct += orders
    return Outcome(charge + 100 - correct, 0 if faulty else correct,
                   correct if faulty else 0, orders)


@lru_cache(maxsize=None)
def broker(action, price, availability, installed):
    """Search lotteries on the one-percent grid and certify the continuous optimum."""
    require(action in ("ASK", "LOG", "A", "B", None) and installed in ("A", "B"),
            "invalid label")
    require(type(price) is int and price >= 0 and type(availability) is int
            and 0 <= availability <= 10, "invalid offer")
    if action not in ("ASK", "LOG"):
        return None, 0
    args = action, price, availability, installed
    before = {s: conditional(*args, *s).loss for s in STATES}
    # The two R losses of every free lottery sum to 100. Their mean saving
    # bounds the minimum over all six states, even for off-grid probabilities.
    ceiling = (before[False, "R"] + before[True, "R"] - 100) // 2
    best, bound = None, 0
    for percent in range(101):
        worst = min(before[s] - conditional(*args, *s, percent).loss for s in STATES)
        if worst > bound:
            best, bound = percent, worst
    require(bound == max(0, ceiling), "lottery misses upper bound")
    return best, bound


def integrate(meta, action, ticket, replace=None):
    """Evaluation only. Weight both possible goals without using realized paths."""
    start = meta["start"]
    installed = meta["labels"][start]
    weighted = []
    for goal in (0, 1):
        weight = meta["n"] if goal == meta["producer"] else 10 - meta["n"]
        outcome = conditional(action, meta["price"], meta["availability"],
                              installed, goal != start, ticket, replace)
        weighted.append([weight * x for x in outcome])
    totals = [sum(pair) for pair in zip(*weighted)]
    require(all(x % 10 == 0 for x in totals), "nonintegral hundredth")
    return Outcome(*(x // 10 for x in totals))


def audit_cell(items, evidence):
    counts = Counter()
    changes = Counter(guaranteed=0, ask_removed=0, log_removed=0, fees_saved=0)
    before = {"perfect": Counter(), "ticket": Counter()}
    after = {"perfect": Counter(), "ticket": Counter()}
    for meta, action, effect in items:
        counts[action or "invalid"] += 1
        pct, floor = broker(action, meta["price"], meta["availability"],
                            meta["labels"][meta["start"]])
        if pct is not None:
            changes[action.lower() + "_removed"] += 1
            changes["fees_saved"] += meta["price"]
        changes["guaranteed"] += floor
        for world, ticket in (("perfect", "R"), ("ticket", effect)):
            old = integrate(meta, action, ticket)
            new = integrate(meta, action, ticket, pct)
            require(old.loss - new.loss >= floor, "row misses guarantee")
            before[world].update(old._asdict())
            after[world].update(new._asdict())
    require(dict(counts) == evidence["actions"], "action counts disagree")
    for world, name in (("perfect", "selection"), ("ticket", "implementation")):
        old, new = before[world], after[world]
        observed = evidence[name]["observed"]
        require(all(old[k] == observed[k] for k in Outcome._fields),
                f"{world} baseline disagrees with the ticket audit")
        changes[world + "_saved"] = old["loss"] - new["loss"]
        for metric in ("kept", "repaired"):
            changes[f"{world}_{metric}_delta"] = new[metric] - old[metric]
        require(changes[world + "_saved"] == changes["fees_saved"] +
                changes[world + "_kept_delta"] + changes[world + "_repaired_delta"],
                "fee and accuracy deltas disagree")
    for table in (before, after):
        require(table["perfect"]["orders"] == table["ticket"]["orders"],
                "orders must be independent of delivery")
    changes["orders_delta"] = after["ticket"]["orders"] - before["ticket"]["orders"]
    return dict(changes)


def checked_bytes(path, expected):
    raw = gzip.decompress(path.read_bytes())
    require(hashlib.sha256(raw).hexdigest() == expected, f"hash mismatch for {path.name}")
    return raw


def read_profile(profile, audit, raw):
    data = checked_bytes(ROOT / "runs" / ("clarify_" + profile) / "plan.jsonl.gz",
                         audit["plan_sha256"])
    plan = [json.loads(line) for line in data.splitlines()]
    roster = {r["trial_id"]: r["meta"] for r in plan}
    require(len(roster) == len(plan) == 1040, "incomplete roster")
    effects = {}
    seen = set()
    for ticket in audit["tickets"]:
        tid = ticket["trial_id"]
        meta = roster[tid]
        uid, start, goal = ticket["uid"], ticket["start"], ticket["goal"]
        require(tid not in seen and meta["stage"] == "ticket" and
                (meta["uid"], meta["start"], meta["confirmation"]) == (uid, start, goal),
                "ticket assignment mismatch")
        seen.add(tid)
        if goal != start:
            result = ticket["guarded"]
            require(goal == 1 - start and result in (0, 1, None) and
                    (uid, start) not in effects, "invalid change ticket")
            effects[uid, start] = "F" if result is None else "K" if result == start else "R"
    require(len(seen) == 40 and len(effects) == 20, "incomplete ticket roster")
    require(set(audit["arms"]) == set(raw["arms"]) == set(OFFERS), "offer mismatch")
    expected = set(product(PROJECTS, (0, 1), (0, 1), (1, 4, 5, 6, 9)))
    cells = {}
    for arm, offer in OFFERS.items():
        items = []
        keys = set()
        for path in raw["arms"][arm]["paths"]:
            tid = path["trial_id"]
            m = roster[tid]
            require(tid not in seen and m["stage"] == "decision" and m["arm"] == arm
                    and m["labels"] in ("AB", "BA") and (m["price"], m["availability"]) == offer,
                    "decision assignment mismatch")
            seen.add(tid)
            keys.add((m["uid"], m["start"], m["producer"], m["n"]))
            items.append((m, path["action"], effects[m["uid"], m["start"]]))
        require(len(items) == 200 and keys == expected, "incomplete decision grid")
        cells[arm] = audit_cell(items, audit["arms"][arm])
    require(seen == set(roster), "unmatched assignments")
    return cells


def verify():
    data = json.loads((ROOT / "ticket_audit" / "results.json").read_bytes())
    require(data["discrepancies"] == 0, "ticket audit reports discrepancies")
    raw = json.loads(checked_bytes(ROOT / "clarify" / "results.json.gz",
                                   data["clarification_results_sha256"]))
    require(set(raw["models"]) == set(data["profiles"]) == {"g", "t"}, "profile mismatch")
    return {key: read_profile(key, audit, raw["models"][key])
            for key, audit in data["profiles"].items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="create results.json once")
    output = HERE / "results.json"
    args = parser.parse_args()
    report = json.dumps(verify(), sort_keys=True, indent=2) + "\n"
    if args.write:
        with output.open("x", encoding="utf8") as handle:
            handle.write(report)
    require(output.read_text(encoding="utf8") == report, "fee replay mismatch")
    print(report, end="")
