"""Offline check of the paired-client lower bound for U03 through U10."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
# Zero-based option positions from the eight release signatures.
POSITIONS = {
    "U03": ("uppercase_first_letter", 1), "U04": ("strict", 3),
    "U05": ("preserve_none", 2), "U06": ("base", 2),
    "U07": ("all", 1), "U08": ("force_long", 1),
    "U09": ("word_boundary", 2), "U10": ("groups", 2),
}
# Reference module index, then intended output indices for legacy and new.
POLICIES = {
    "keep": (0, (0, 0)), "global": (1, (1, 1)),
    "optin": (0, (0, 1)), "compat": (1, (0, 1)),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False)


def unique_object(items):
    result = dict(items)
    require(len(result) == len(items), "Repeated JSON object member")
    return result


def read(path):
    return json.loads((BASE / path).read_bytes(), object_pairs_hook=unique_object)


def observations(case, name, values, holdout, witnesses):
    for example in case["examples"]:
        # smart_truncate takes text and length. Other arrays are one argument.
        args = example["input"] if case["id"] == "U09" else [example["input"]]
        outputs = example["outputs"]
        yield args, {}, outputs
        for value, output in zip(values, outputs, strict=True):
            yield args, {name: value}, [output, output]
    for row in holdout:
        yield row["args"], row["kwargs"], row["outputs"]
    yield from witnesses.values()


def reconstruct(case, provenance, holdout, witnesses):
    key = case["id"]
    kinds = [variant["kind"] for variant in provenance["variants"]]
    require(kinds == ["exact", "counterfactual_default"], f"{key} variant order")
    name, position = POSITIONS[key]
    option = provenance["option"]
    values = option["values"]
    require(name == option["name"] and len(values) == 2
            and canonical(values[0]) != canonical(values[1]), f"{key} option")
    require(len(case["examples"]) == 13 and len(holdout) == 24 and witnesses,
            f"{key} incomplete sources")
    unique = {}
    for args, kwargs, outputs in observations(case, name, values, holdout, witnesses):
        require(isinstance(args, list) and isinstance(kwargs, dict)
                and isinstance(outputs, list) and len(outputs) == 2,
                f"{key} malformed observation")
        pair = tuple(map(canonical, outputs))
        unset = name not in kwargs and len(args) <= position
        require(unset or pair[0] == pair[1], f"{key} bound option changes output")
        call = canonical([args, kwargs])
        record = (pair, unset)
        require(unique.setdefault(call, record) == record, f"{key} conflicting labels")
    calls = {hashlib.sha256(call.encode("ascii")).hexdigest(): record
             for call, record in unique.items()}
    require(len(calls) == len(unique), f"{key} repeated digest")
    return calls


def tally(key, calls, references):
    require(len(references) == 2 and all(r["status"] == "ok" for r in references),
            f"{key} incomplete test runs")
    release, alternative = (r["tests"] for r in references)
    require(release and release.keys() == alternative.keys(), f"{key} unpaired tests")
    require(all(v["result"] == "passed" for v in release.values()) and
            all(v["result"] in ("passed", "failed") for v in alternative.values()),
            f"{key} unexpected test result")
    conflicts = sum(old != new for (old, new), _ in calls.values())
    return {
        "calls": len(calls),
        "distinguishing": conflicts,
        "unset": sum(unset for _, unset in calls.values()),
        "paired_calls": 2 * len(calls),
        "minimum_errors": conflicts,
        "selected_tests": len(release),
        "lost_tests": sum(v["result"] == "failed" for v in alternative.values()),
    }


def check_run(run, calls, references):
    module, targets = POLICIES[run["policy"]]
    reference = references[module]
    label = f'{run["uid"]} {run["policy"]} order {run["order"]}'
    for field in ("module", "status", "tests"):
        require(canonical(run[field]) == canonical(reference[field]), f"{label} {field}")
    require(run["pairs"].keys() == calls.keys(), f"{label} call IDs")
    errors = [0, 0]
    for digest, (outputs, unset) in calls.items():
        pair = run["pairs"][digest]
        require(isinstance(pair, list) and len(pair) == 2, f"{label} {digest} pair")
        for client, target in enumerate(targets):
            result = pair[client]
            where = f"{label} {digest} client {client}"
            require(result["status"] == "ok", f"{where} status")
            require(result["added"] is (unset and target != module), f"{where} added")
            actual = canonical(result["output"])
            require(actual == outputs[target], f"{where} policy output")
            errors[client] += actual != outputs[client]
    passed = all(test["result"] == "passed" for test in run["tests"].values())
    return errors[0], errors[1], int(passed and not any(errors))


def check_seal(calls, references):
    with gzip.open(BASE / "optin/executions.json.gz", "rb") as stream:
        runs = json.load(stream, object_pairs_hook=unique_object)
    pending = {(k, p, o) for k in calls for p in POLICIES for o in (0, 1)}
    require(isinstance(runs, list) and len(runs) == len(pending), "Receipt count")
    totals = {p: dict(legacy_errors=0, new_errors=0, joint_projects=0) for p in POLICIES}
    for run in runs:
        key, policy, order = identity = run["uid"], run["policy"], run["order"]
        require(type(order) is int and identity in pending, f"Unexpected run {identity}")
        pending.remove(identity)
        legacy, new, joint = check_run(run, calls[key], references[key + "-0"])
        if order == 0:  # Both orders are checked, each project counts once.
            totals[policy]["legacy_errors"] += legacy
            totals[policy]["new_errors"] += new
            totals[policy]["joint_projects"] += joint
    require(not pending, "Missing run")
    return totals


def recompute(sealed=False):
    source = read("upstream/cases.json")
    index = {row["id"]: row for row in source}
    require(len(index) == len(source), "Duplicate case")
    provenance = read("upstream/provenance.json")
    holdout = read("independent/holdout.json")
    witnesses = read("suite_strength/witnesses.json")
    references = read("trees/references.json")
    calls = {k: reconstruct(index[k], provenance[k], holdout[k], witnesses[k])
             for k in POSITIONS}
    cases = {k: tally(k, rows, references[k + "-0"]) for k, rows in calls.items()}
    totals = {field: sum(row[field] for row in cases.values()) for field in cases["U03"]}
    result = {"cases": cases, "totals": totals}
    if sealed:
        result["policies"] = check_seal(calls, references)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", action="store_true", help="also check execution receipts")
    print(canonical(recompute(parser.parse_args().sealed)))
