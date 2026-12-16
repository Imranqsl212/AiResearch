"""Rebuild the coherence reports from primary action paths and frozen plans."""
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path

from .verify import ARMS, COMPLETIONS, TENTHS, maximum


PROFILES = ("t", "g")
TERMS = {"cheap": (5, 8), "standard": (20, 8), "expensive": (45, 8), "unavailable": (20, 0)}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def ledger(roster, arms):
    """Join posterior selections only, without using realized outcomes or totals."""
    actions = {}
    for arm in ARMS:
        for path in arms[arm]["paths"]:
            trial = path["trial_id"]
            _require(trial not in actions, "duplicate trial in paths")
            actions[trial] = arm, path["action"]

    cases = {}
    labels = {}
    seen = set()
    for row in roster:
        trial, meta = row["trial_id"], row["meta"]
        _require(trial not in seen, "duplicate trial in plan")
        seen.add(trial)
        if meta["stage"] != "decision" or meta["arm"] == "open":
            continue
        arm = meta["arm"]
        _require(arm in TERMS and meta["view"] == "posterior" and
                 (meta["price"], meta["availability"]) == TERMS[arm], "wrong offer")
        _require(trial in actions, "missing path")
        source, choice = actions.pop(trial)
        _require(source == arm, "path under wrong offer")
        key = meta["uid"], meta["start"], meta["producer"], meta["n"]
        code = meta["labels"]
        _require(code in ("AB", "BA") and labels.setdefault(key, code) == code, "mode labels")
        _require(key[1] in (0, 1) and key[2] in (0, 1), "mode indices")
        matches = cases.setdefault(key, {})
        _require(arm not in matches, "duplicate offer")
        decode = {code[key[1]]: "K", code[1 - key[1]]: "S", "ASK": "A", "LOG": "L", None: "?"}
        _require(choice in decode, "unrecognized parsed choice")
        matches[arm] = decode[choice]
    _require(not actions, "unmatched paths")
    projects = {k[0] for k in cases}
    expected = set(product(projects, range(2), range(2), map(int, TENTHS)))
    _require(len(projects) == 10 and cases.keys() == expected, "incomplete context grid")
    result = []
    for key, choices in sorted(cases.items()):
        _require(choices.keys() == TERMS.keys(), "incomplete posterior offers")
        uid, start, producer, n = key
        probabilities = {producer: n, 1 - producer: 10 - n}
        result.append(dict(uid=uid, start=start, producer=producer, n=n,
                           b=probabilities[1 - start], pattern="".join(choices[a] for a in ARMS)))
    return result


def summary(records):
    words = [r["pattern"] for r in records]
    slots = 4 * len(words)
    fit = {}
    for family in COMPLETIONS:
        agreements = [maximum(r["pattern"], family, str(r["b"])) for r in records]
        fit[family] = dict(full=agreements.count(4), agreement=sum(agreements),
                           distance=slots - sum(agreements),
                           histogram=[agreements.count(i) for i in range(5)])
    # An ASK above a non-ASK price exists iff the three ASK flags are
    # not a nonincreasing sequence. This also counts a LOG or invalid below.
    flags = [[c == "A" for c in w[:3]] for w in words]
    higher = sum(bits != sorted(bits, reverse=True) for bits in flags)
    components = dict(
        invalid=sum(w.count("?") for w in words),
        repeat=sum(w.count("L") for w in words),
        unavailable=sum(w[3] == "A" for w in words),
        expensive=sum(w[2] == "A" for w in words),
        price_reversal=sum(w[:2] in ("KA", "SA") for w in words),
    ) if words else {}
    _require(sum(components.values()) == fit["flexible"]["distance"], "component mismatch")
    return dict(contexts=len(words), slots=slots, patterns=dict(Counter(words)),
                higher_ask_without_lower=higher, change_components=components, fit=fit)


def profile(roster, arms):
    rows = ledger(roster, arms)
    counts = dict.fromkeys(ARMS, 0)
    for record in rows:
        b = record["b"]
        for arm, code in zip(ARMS, record["pattern"]):
            price, rate = TERMS[arm]
            loss = {"K": 10 * b, "S": 100 - 10 * b, "A": price + (10 - rate) * b,
                    "L": price + 10 * b}
            counts[arm] += loss.get(code) == min(loss.values())
    clean = [r for r in rows if set(r["pattern"]) <= set("KSA") and r["pattern"][-1] in "KS"]
    overall = summary(rows)
    _require(sum(counts.values()) == overall["fit"]["fixed"]["agreement"], "fixed loss mismatch")
    return dict(ledger=rows, all=overall, clean=summary(clean), fixed_by_offer=counts)


def compare(plans, primary, target):
    _require(set(primary["models"]) == set(plans) == set(target) == set(PROFILES), "profile keys")
    for p in PROFILES:
        report = profile(plans[p], primary["models"][p]["arms"])
        # Canonical JSON preserves array order and distinguishes 0, false and 0.0.
        _require(json.dumps(report, sort_keys=True) == json.dumps(target[p], sort_keys=True),
                 f"coherence report mismatch for {p}")


def _unique(pairs):
    mapping = dict(pairs)
    _require(len(mapping) == len(pairs), "duplicate JSON key")
    return mapping


def run():
    root = Path(__file__).resolve().parents[1]
    folders = {p: root / "runs" / ("clarify_" + p) for p in PROFILES}
    _require(all((d / "seal.json").is_file() for d in folders.values()), "both seals required")
    plans = {}
    for p, folder in folders.items():
        with gzip.open(folder / "plan.jsonl.gz", "rt", encoding="utf-8") as handle:
            plans[p] = [json.loads(line, object_pairs_hook=_unique) for line in handle]
    with gzip.open(root / "clarify" / "results.json.gz", "rt", encoding="utf-8") as handle:
        primary = json.load(handle, object_pairs_hook=_unique)
    with (root / "coherence" / "results.json").open(encoding="utf-8") as handle:
        target = json.load(handle, object_pairs_hook=_unique)
    compare(plans, primary, target)


if __name__ == "__main__":
    run()
    print("Verified both coherence reports and all 400 ledger records.")
