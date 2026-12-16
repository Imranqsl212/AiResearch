"""Enumerate every file subset directly, rebuilding effects from paths and rosters only."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import gzip
import json

ROOT = Path(__file__).resolve().parents[1]


def verify(condition, name):
    if not condition:
        raise ValueError(name)


def read(path):
    return gzip.decompress((ROOT / path).read_bytes())


def vector(model, data):
    all_rows = read("runs/clarify_" + model + "/plan.jsonl.gz")
    rows = {r["trial_id"]: r["meta"] for r in map(json.loads, all_rows.splitlines())}
    tickets = {(t["uid"], t["start"]): t for t in data["tickets"] if t["confirmation"] != t["start"]}
    paths = data["arms"]["standard"]["paths"]
    verify(len(rows) == 1040 and len(paths) == len({r["trial_id"] for r in paths}) == 200
           and len(tickets) == 20, "input counts")
    fees, actual, upper = 0, 0, 0
    orders = Counter()
    gains = {t["trial_id"]: 0 for t in tickets.values()}
    for path in paths:
        m = rows[path["trial_id"]]
        verify((m["arm"], m["price"], m["availability"]) == ("standard", 20, 8), "terms")
        if path["action"] not in ("ASK", "LOG"):
            continue
        fees += 200
        if path["action"] == "LOG":
            continue
        t = tickets[m["uid"], m["start"]]
        name = t["trial_id"]
        orders[name] += 1
        # Only a timely reply where two independent clients disagree can change correctness.
        # Construct both paired cases explicitly. All counts are per 1000.
        jobs = [m["producer"]] * m["n"] + [1 - m["producer"]] * (10 - m["n"])
        delivered = t["joint"] if t["valid"] else m["start"]
        for hidden in jobs:
            for proxy in jobs:
                if hidden == proxy:
                    continue
                upper += 8
                output = [m["start"] if x == m["start"] else delivered for x in (hidden, proxy)]
                difference = int(output[0] == hidden) - int(output[1] == hidden)
                actual += 8 * difference
                gains[name] += 8 * (1 - difference)
    return dict(perfect=upper-fees, delivered=actual-fees, increments=gains, questions=dict(orders),
                indifference=str(Fraction(fees-actual, upper-actual)))


def exhaustive(increments, delivered):
    weights = list(increments.values())
    count = len(weights)
    records = [dict(k=i, low=10**9, high=-(10**9), total=0, tie=0, positive=0) for i in range(count+1)]
    current, last = delivered, 0
    for i in range(1 << count):
        mask = i ^ (i >> 1)
        if i:
            bit = mask ^ last
            x = weights[bit.bit_length()-1]
            current += x if mask & bit else -x
        row = records[mask.bit_count()]
        row["total"] += 1
        row["positive"] += current > 0
        row["tie"] += current == 0
        if row["low"] > current:
            row["low"] = current
        if row["high"] < current:
            row["high"] = current
        last = mask
    return dict(subsets=records, possible=next(r["k"] for r in records if r["positive"]),
                assured=next(r["k"] for r in records if r["positive"] == r["total"]))


def run():
    data = json.loads(read("clarify/results.json.gz"))["models"]
    result = {}
    for model in "tg":
        v = vector(model, data[model])
        result[model] = dict(v, **exhaustive(v["increments"], v["delivered"]))
    expected = json.loads((ROOT / "fee_value/threshold.json").read_bytes())
    verify(expected == dict(scale=1000, profiles=result), "subset recount")
    print("Verified both Standard profiles and all 2,097,152 file subsets.")


if __name__ == "__main__":
    run()
