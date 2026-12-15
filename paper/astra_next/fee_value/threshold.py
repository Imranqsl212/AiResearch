"""At what point could more reliable switch tickets change the sign in Standard?"""
import argparse
from collections import Counter
from fractions import Fraction as F
from math import comb
import json

from .gate import SCALE, mass
from .study import HERE, ROOT, check, create, choices


def budget(changes, current):
    """Count all subsets by size and additional gross value, including zero weights."""
    check(len(changes) > 0 and all(type(v) is int and v >= 0 for v in changes.values()), "weights")
    amounts = sorted(changes.values())
    counts = [Counter({current: 1})]
    for w in amounts:
        counts.append(Counter())
        for j in range(len(counts) - 1, 0, -1):
            counts[j].update({x + w: ways for x, ways in counts[j - 1].items()})
    rows = []
    for k, row in enumerate(counts):
        low = current + sum(amounts[:k])
        high = current + sum(amounts[::-1][:k])
        check(min(row) == low and max(row) == high, "sharp extrema")
        check(sum(row.values()) == comb(len(changes), k), "combinations")
        rows.append(dict(k=k, low=low, high=high, tie=row[0], total=sum(row.values()),
                         positive=sum(ways for x, ways in row.items() if x > 0)))
    return dict(possible=next((r["k"] for r in rows if r["high"] > 0), None),
                assured=next((r["k"] for r in rows if r["low"] > 0), None), subsets=rows)


def compute(p, data, ticket):
    # Preserve one result per (function, start), even if the selector never buys information.
    tickets = {(t["uid"], t["start"]): t for t in ticket["tickets"] if t["start"] != t["goal"]}
    change = {t["trial_id"]: 0 for t in tickets.values()}
    asked = Counter()
    for u, start, arm, menu, effects in choices(p, ticket["tickets"]):
        if arm != "standard" or menu.choice != "A":
            continue
        # Both faulty- and working-start contributions are evaluated on the same file.
        t = tickets[u, start]
        w = menu.fault * (1 - menu.fault) * menu.ontime
        change[t["trial_id"]] += mass(w * (2 - sum(effects)))
        asked[t["trial_id"]] += 1
    pos = -data["selection"]["results"]["matched"]["saved"]
    neg = -data["implementation"]["results"]["matched"]["saved"]
    check(sum(change.values()) == pos - neg and neg < 0 < pos, "endpoints")
    check(sum(asked.values()) == data["selection"]["actions"]["A"], "ASK coverage")
    return dict(perfect=pos, delivered=neg, increments=change, questions=dict(asked),
                indifference=str(F(-neg, pos - neg)), **budget(change, neg))


def run(write=False):
    base = json.loads((HERE / "results.json").read_bytes())["profiles"]
    audit = json.loads((ROOT / "ticket_audit" / "results.json").read_bytes())["profiles"]
    results = dict(scale=SCALE, profiles={p: compute(p, base[p]["standard"], audit[p]) for p in "tg"})
    path = HERE / "threshold.json"
    text = json.dumps(results, sort_keys=True, indent=2) + "\n"
    if write:
        create(path, text)
    check(path.read_text() == text, "upgrade threshold changed")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    for name, z in run(**vars(parser.parse_args()))["profiles"].items():
        print(name, z["indifference"], z["possible"], z["assured"])
