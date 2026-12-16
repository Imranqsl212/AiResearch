"""Independent exact price audit. CLI checks public assignments only."""
from collections import defaultdict
from fractions import Fraction as F
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re


BASE = Path(__file__).resolve().parents[1]
PINS = {
    "transfer_g": "9c4e23dc20f69027c45966e2101f8d6fead75cd77482aff2d13380fb55c6b011",
    "transfer_t": "e09b9b00ee9367330b27bd7fb2948b297cbab6c61366e9be89d91aeaeeb82253",
    "forecast_g": "e9589b79098d8ddeb70dae1775c9c4274d41d755211aa89e374bbc680941f552",
    "forecast_t": "f0446d1bcbef3e5e43379cd0698766a162a780479d57d030f4e806875e47352a",
}
VIEWS = ("raw", "count")
RATES = (1, 4, 5, 6, 9)
GRID = tuple(map(str, range(11)))
PENALTY = " Each mistake costs one."
MARKER = "Client confirmation: ?\n"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(raw):
    return sha256(raw).hexdigest()


def identity(row, case):
    """Read the label permutation, installation, producer, runner and tally from text."""
    text = row["prompt"]
    m = row["meta"]
    modes = {v: k for k, v in re.findall(r"^Mode ([AB]): (.+)$", text, re.M)}
    labels = "".join(modes[c] for c in case["contracts"])
    installed = re.search(r"^The installed mode is ([AB])\.", text, re.M)[1]
    start = labels.index(installed)
    require("\n" + case["files"][start].rstrip() + "\nBefore the run " in text, "installation")
    runner, output = re.search(r"^Today (\w+) ran a mode\. Its true output \(JSON\) was (.+)\.$",
                               text, re.M).groups()
    options = [json.dumps(x, ensure_ascii=False, separators=(",", ":"))
               for x in case["examples"][0]["outputs"]]
    producer = options.index(output)
    history = re.findall(rf"^{runner} (?:requested|executed): +([AB ]+)$", text, re.M)
    a, b = [line.split() for line in history]
    n = sum(x == y for x, y in zip(a, b, strict=True))
    tally = re.search(rf"^{runner} matches out of 10: ([?0-9]+)$", text, re.M)[1]
    view = "raw" if tally == "?" else "count"
    require(len(a) == 10 and tally in ("?", str(n)) and n in RATES, "runner evidence")
    key = (case["id"], start, producer, n)
    require((*key, labels, view) == tuple(m[k] for k in
            ("uid", "start", "producer", "n", "labels", "view")), "metadata")
    require(text.count(MARKER) == 1 and text.count(PENALTY) == int("mode" in m), "prefix")
    prefix = text.split(MARKER)[0].replace(PENALTY, "") + MARKER
    fault = n if installed != labels[producer] else 10 - n
    return key, view, prefix, installed, fault


def design():
    """Read only the four frozen plans, freezes and public U cases."""
    data = (BASE / "upstream/cases.json").read_bytes()
    cases = {c["id"]: c for c in json.loads(data)}
    plans, selected = {}, {}
    for wave, pin in PINS.items():
        path = BASE / "runs" / wave
        header = (path / "freeze.json").read_bytes()
        h = json.loads(header)
        raw = gzip.decompress((path / "plan.jsonl.gz").read_bytes())
        require(digest(header) == pin and digest(raw) == h["plan_sha256"] and
                digest(data) == h["sources"]["upstream/cases.json"], "frozen inputs")
        rows = list(map(json.loads, raw.splitlines()))
        plans[wave] = (h, rows)
        chosen = selected[wave] = {}
        for row in rows:
            m = row["meta"]
            if m.get("mode", "one") != "one" or m["view"] not in VIEWS:
                continue
            enum = GRID if wave.startswith("forecast_") else ("A", "B")
            require(tuple(row["schema"]["properties"]["answer"]["enum"]) == enum, "answer schema")
            key, view, prefix, installed, fault = identity(row, cases[m["uid"]])
            require((key, view) not in chosen, "duplicate")
            chosen[key, view] = (prefix, installed, fault, row["trial_id"])
        keys = product(cases, range(2), range(2), RATES)
        require(set(chosen) == set(product(keys, VIEWS)) and len(chosen) == 400, "inventory")
    panels = {}
    for profile in "gt":
        forecast, one = (selected[k + "_" + profile] for k in ("forecast", "transfer"))
        matched = panels[profile] = defaultdict(dict)
        for (key, view), (prefix, installed, b, fid) in forecast.items():
            other = one[key, view]
            require(other[:3] == (prefix, installed, b), "forecast / One mismatch")
            matched[key][view] = (installed, b, fid, other[3])
        for key, pair in matched.items():
            x, y = (forecast[key, v][0] for v in VIEWS)
            require(x == y.replace(f"matches out of 10: {key[-1]}\n", "matches out of 10: ?\n"),
                    "Raw / Count mismatch")
    return plans, panels


def answer(receipt, allowed):
    if receipt["finish"] == "stop":
        try:
            obj = json.loads(receipt["response"].strip(), object_pairs_hook=list)
            return next((v for v in allowed if obj == [("answer", v)]), None)
        except (ValueError, RecursionError):
            pass
    return None


def decode(pair, receipts):
    row = {}
    for view in VIEWS:
        installed, b, fid, oid = pair[view]
        forecast = answer(receipts[fid], GRID)
        choice = answer(receipts[oid], ("A", "B"))
        f = None if forecast is None else int(forecast) if installed == "B" else 10 - int(forecast)
        row[view] = (b, f, None if choice is None else int(choice != installed))
    return row


def curve(rows):
    """Tenths in. Return each interval's two limiting costs, then the cost at one."""
    points = []
    n = len(rows)
    for j in range(11):
        regressed = sum(10 - b for b, f in rows if f > j)
        missed = sum(b for b, f in rows if f <= j)
        for t in ((j, j + 1) if j < 10 else (10,)):
            points.append(F(t * regressed + (10 - t) * missed, 100 * n))
    return points


def brier(rows):
    total = sum(b * (10 - f)**2 + (10 - b) * f**2 for b, f in rows)
    value = F(total, 1000 * len(rows))
    require(value == sum(curve(rows)[:-1]) / 10, "integrated risk")
    return value


def signs(gap):
    """Return exact winning lengths, point winners and immediate right-hand winners."""
    lengths = dict(raw=F(0), count=F(0), tie=F(0))
    points = []

    def winner(v):
        return "count" if v > 0 else "raw" if v < 0 else "tie"

    for i in range(10):
        x, y = gap[2*i:2*i+2]
        a, b = F(i, 10), F(i+1, 10)
        points.append([a, winner(x), winner(x or y)])
        if x * y < 0:
            root = a + (b - a) * x / (x - y)
            points.append([root, "tie", winner(y)])
            lengths[winner(x)] += root - a
            a = root
        lengths[winner(y or x)] += b - a
    points.append([F(1), winner(gap[-1]), None])
    require(sum(lengths.values()) == 1, "price partition")
    return dict(length=lengths, at_right=points)


def errors(rows):
    """Working, faulty, regressed and missed masses in tenths, then equal-price cost."""
    if not rows:
        return None
    bad = sum(b for b, _ in rows)
    regressed = sum(10 - b for b, switch in rows if switch)
    missed = sum(b for b, switch in rows if not switch)
    return [10 * len(rows) - bad, bad, regressed, missed, F(regressed + missed, 20 * len(rows))]


def agreement(rows):
    # Rows are missing, keep, tied, switch. Columns are missing, keep, switch.
    table = [[0]*3 for _ in range(4)]
    for b, f, d in rows:
        table[0 if f is None else 1 + (f >= 5) + (f > 5)][0 if d is None else d + 1] += 1
    _, keep, tie, switch = table
    decisive = keep[2] + switch[1]
    disagreements = [sum((f > 5 if f is not None else False) != bool(d) for _, f, d in rows),
                     sum((f >= 5 if f is not None else False) != bool(d) for _, f, d in rows)]
    return dict(table=table, valid_disagree=[decisive, tie[2], tie[1]],
                replay_disagree=disagreements,
                strict=errors([(b, (f or 0) > 5) for b, f, d in rows]),
                switch_tie=errors([(b, (f or 0) >= 5) for b, f, d in rows]),
                direct=errors([(b, d or 0) for b, f, d in rows]),
                direct_valid=errors([(b, d) for b, f, d in rows if d is not None]))


def analysis(rows):
    if not rows:
        return {"n": 0}
    truth = [r["raw"][0] for r in rows]
    require(truth == [r["count"][0] for r in rows], "inconsistent conditional law")
    panels = {v: [r[v] for r in rows] for v in VIEWS}
    predictions = {v: [(b, f or 0) for b, f, _ in panels[v]] for v in VIEWS}
    predictions["oracle"] = [(b, b) for b in truth]
    losses = {v: brier(pairs) for v, pairs in predictions.items()}
    require(losses["oracle"] == F(sum(b*(10-b) for b in truth), 100*len(rows)), "noise")
    # 11 is an action sentinel so always-switch still switches at t = 1.
    for name, flag in (("keep", 0), ("switch", 11), ("half", 5)):
        predictions[name] = [(b, flag) for b in truth]
    costs = {v: curve(pairs) for v, pairs in predictions.items()}
    costs["gap"] = [x - y for x, y in zip(costs["raw"], costs["count"], strict=True)]
    equal = {v: agreement(panels[v]) for v in VIEWS}
    require(all(equal[v]["strict"][-1] == costs[v][10] for v in VIEWS), "equal price")
    return dict(n=len(rows), curves=costs, brier=losses, equal=equal, **signs(costs["gap"]))


def report(rows):
    own = {}
    for view in VIEWS:
        pairs = [(r[view][0], r[view][1]) for r in rows if r[view][1] is not None]
        n = len(pairs)
        total = brier(pairs) * n if n else F(0)
        require((total*100).denominator == 1, "nonintegral Brier tally")
        own[view] = dict(valid=n, invalid=len(rows)-n, hundredths=int(total*100),
                         mean=total/n if n else None, penalty=(total+len(rows)-n)/len(rows))
    common = [r for r in rows if all(r[v][1] is not None for v in VIEWS)]
    return dict(own=own, common=analysis(common), fallback=analysis(rows))


def equal_projects(projects):
    """Average the project curves before dividing the price range by winner."""
    rows = [v["common"] for v in projects.values() if v["common"]["n"]]
    if not rows:
        return {"projects": 0}
    curves = {k: [sum(vals)/len(rows) for vals in zip(*(r["curves"][k] for r in rows), strict=True)]
              for k in rows[0]["curves"]}
    return dict(projects=len(rows), curves=curves, **signs(curves["gap"]))


def audit(sealed):
    """Accept all four validated record.finished() results. Never open a receipt file."""
    plans, panels = design()
    require(set(sealed) == set(PINS), "all four sealed waves required")
    for name, (h, items) in sealed.items():
        require(h == plans[name][0] and len(items) == h["count"], "incomplete wave")
    receipts = {}
    for name, (h, items) in sealed.items():
        for want, (row, end) in zip(plans[name][1], items, strict=True):
            require(row == want and end["trial_id"] == row["trial_id"] and
                    end["status"] == "received", "wrong trial")
            receipts[row["trial_id"]] = end
    results = {}
    for profile, panel in panels.items():
        groups = defaultdict(list)
        for key, pair in panel.items():
            groups[key[0]].append(decode(pair, receipts))
        projects = {k: report(v) for k, v in groups.items()}
        results[profile] = dict(matches=2*len(panel), pooled=report(sum(groups.values(), [])),
                                projects=projects, balanced_common=equal_projects(projects))
    return results


if __name__ == "__main__":
    for key, panel in design()[1].items():
        print(key, len(panel), "pairs,", 2*len(panel), "normalized One matches")
