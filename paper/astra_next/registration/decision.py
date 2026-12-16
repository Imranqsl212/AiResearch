"""Offline draft. Read a frozen roster and a rectangular table of adjudicated labels."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
from itertools import product
import json
import math
from pathlib import Path
import re
import sys


ROSTER = ("pool", "owner", "lineage", "task", "layout")
RATES = (1, 4, 5, 6, 9)
HEADER = ("owner", "task", "start", "producer", "raw1", "raw4", "raw5",
          "raw6", "raw9", "masked", "confirm_keep", "confirm_change")
LABELS = ("K", "S", "P", "R", "F", "I", "?")
ENDPOINTS = ("preservation", "repair")
ARMS = ("raw", "masked", "confirmed")


def rows(data, header):
    reader = csv.reader(io.StringIO(data.decode("utf-8"), newline=""), strict=True)
    if tuple(next(reader, ())) != header:
        raise ValueError(f"expected header {','.join(header)}")
    for row in reader:
        if len(row) != len(header):
            raise ValueError(f"wrong field count on line {reader.line_num}")
        yield tuple(row)


def roster(data):
    records = list(rows(data, ROSTER))
    if len(records) < 2 or len(records) % 2:
        raise ValueError("need an even roster of at least two independent groups")
    for i, name in enumerate(ROSTER[:4]):
        ids = {row[i] for row in records}
        if len(ids) != len(records) or any(not re.fullmatch("[a-z0-9-]{1,64}", s) for s in ids):
            raise ValueError(f"duplicate or invalid {name}")
    counts = Counter(row[4] for row in records)
    for bits, n in counts.items():
        if not re.fullmatch("[01]{4}", bits) or counts[bits.translate(str.maketrans("01", "10"))] != n:
            raise ValueError("expected complementary four-bit layouts")
    return {owner: task for _, owner, _, task, _ in records}


def keys(owners):
    for owner, task in owners.items():
        for start, producer in product("01", repeat=2):
            yield owner, task, start, producer


def template(owners, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(HEADER)
    for key in keys(owners):
        writer.writerow((*key, *("?",) * 8))


def read_labels(data, owners):
    labels = {}
    pending = set(keys(owners))
    for row in rows(data, HEADER):
        key, values = row[:4], row[4:]
        if key not in pending or any(s not in LABELS for s in values):
            raise ValueError(f"unknown or repeated context or invalid grade at {key}")
        pending.remove(key)
        labels[key] = values
    if pending:
        raise ValueError("incomplete table, use ? for every missing assignment")
    return labels


def critical(n):
    """Student .975 quantile for even n and n-1 degrees of freedom."""
    # Substitute t = sqrt(df) tan(theta) and integrate cos(theta) ** (n-2).
    def integral(theta):
        total = theta
        s, c = math.sin(theta), math.cos(theta)
        for k in range(2, n, 2):
            total = ((k - 1) * total + s * c ** (k - 1)) / k
        return total

    target = .95 * integral(math.pi / 2)
    lo, hi = 0., 16.
    for _ in range(56):
        mid = (lo + hi) / 2
        if integral(math.atan(mid / math.sqrt(n - 1))) < target:
            lo = mid
        else:
            hi = mid
    return hi


def component(values, null, quantile):
    """Inputs in integer percentage points. Compare products exactly."""
    n, total = len(values), sum(values)
    spread = n * sum(x * x for x in values) - total ** 2
    mean = total / (100 * n)
    half = quantile * math.sqrt(spread / (n - 1)) / (100 * n)
    interval = [mean - half, mean + half] if spread else None
    t_pass = bool(spread and interval[0] > null / 100)
    product_pass = math.prod(200 + x - null for x in values) > 40 * 200 ** n
    return dict(mean=mean, null=null / 100, t_interval=interval, t_pass=t_pass,
                product_pass=product_pass, passed=t_pass and product_pass)


def grid(owner, task, labels, counts):
    """Return status masses. Every arm has 100 points per conditional endpoint."""
    masses = {arm: [Counter(), Counter()] for arm in ARMS}
    for key in keys({owner: task}):
        same = key[2] == key[3]
        weights = [q if same else 10 - q for q in RATES]
        schedule = [("raw", w, 10 - w) for w in weights]
        schedule.extend([("masked", 25, 25), ("confirmed", 25, 0), ("confirmed", 0, 25)])
        for (arm, p, r), status in zip(schedule, labels[key], strict=True):
            counts[arm][status] += 1
            masses[arm][0][status] += p
            masses[arm][1][status] += r
    return masses


def bounds(mass, i):
    valid = sum(mass[s] for s in ("K", "S", "P")) if i == 0 else mass["R"]
    kept = valid + (mass["I"] if i == 0 else 0)
    missing = mass["?"]
    return {"guarded": (kept, kept + missing), "strict": (valid, valid + missing),
            "invalid_and_missing_free": (valid, valid + missing + mass["I"])}


def report(roster_data, outcome_data, n, digest, floor_bp):
    owners = roster(roster_data)
    if type(n) is not int or len(owners) != n or sha256(roster_data).hexdigest() != digest:
        raise ValueError("roster differs from prespecified size or digest")
    if type(floor_bp) is not int or not 1 <= floor_bp <= 10000:
        raise ValueError("set the absolute repair floor in 1 to 10000 basis points")
    labels = read_labels(outcome_data, owners)
    counts = {arm: Counter() for arm in ARMS}
    totals = {arm: [Counter(), Counter()] for arm in ARMS}
    pairs = {}
    for owner, task in owners.items():
        masses = grid(owner, task, labels, counts)
        for arm in ARMS:
            for i in range(2):
                totals[arm][i].update(masses[arm][i])
        if not any(masses[arm][0]["?"] for arm in ("raw", "masked")):
            pairs[owner] = [bounds(masses["raw"][i], i)["guarded"][0] -
                            bounds(masses["masked"][i], i)["guarded"][0] for i in range(2)]

    scale = 100 * n
    limits = {}
    for i, endpoint in enumerate(ENDPOINTS):
        limits[endpoint] = {}
        for arm in ARMS:
            for policy, interval in bounds(totals[arm][i], i).items():
                limits[endpoint].setdefault(policy, {})[arm] = interval
        for arms in limits[endpoint].values():
            a, b = arms["raw"], arms["masked"]
            arms["difference"] = (a[0] - b[1], a[1] - b[0])
            for name, (low, high) in arms.items():
                arms[name] = [low / scale, high / scale]

    result = dict(owners=n, roster_sha256=digest, grades_sha256=sha256(outcome_data).hexdigest(),
                  repair_floor_bp=floor_bp, counts=counts, bounds=limits,
                  complete_primary_pairs_in_points=pairs, decision=None)
    if len(pairs) == n:
        q = critical(n)
        p, r = zip(*pairs.values())
        pres, repair = component(p, 0, q), component(r, -5, q)
        joint = pres["passed"] and repair["passed"]
        floor_met = totals["raw"][1]["R"] * 100 >= floor_bp * n
        point_met = sum(p) >= 5 * n
        result["decision"] = dict(preservation=pres, repair=repair, joint=joint,
                                  preservation_estimate_at_least_five_points=point_met,
                                  raw_repair_estimate_meets_floor=floor_met,
                                  controls_complete=not counts["confirmed"]["?"])
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roster", type=Path)
    parser.add_argument("grades", type=Path, nargs="?", help="omit to print a blank CSV")
    parser.add_argument("--owners", type=int)
    parser.add_argument("--roster-sha256")
    parser.add_argument("--repair-floor-bp", type=int)
    args = parser.parse_args()
    try:
        data = args.roster.read_bytes()
        if args.grades is None:
            owners = roster(data)
            print(len(owners), sha256(data).hexdigest(), file=sys.stderr)
            template(owners, sys.stdout)
        else:
            if None in (args.owners, args.roster_sha256, args.repair_floor_bp):
                parser.error("scoring requires --owners, --roster-sha256 and --repair-floor-bp")
            result = report(data, args.grades.read_bytes(), args.owners,
                            args.roster_sha256, args.repair_floor_bp)
            print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
