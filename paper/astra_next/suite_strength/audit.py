"""Recompute typed outputs of a fixed edit inventory and audit the source-test receipt."""

import argparse
import ast
from collections import Counter, namedtuple
from copy import deepcopy
from itertools import combinations
import json

from .fixtures import HERE, PINS, canonical, digest, fixtures, require
from .integration import RECEIPT, acceptance

REPORT = HERE / "audit.json"
SUPPLEMENT = HERE / "supplement.json"
SUPPLEMENT_SHA = "084922bf4c1a0a668a9a24834043294100d7ba2e2cba9ae702c8c7daf21c676f"
INTEGRATION_SHA = "35b3582c852c4126ddad3338ee0931e8ae02764d47e2b322fdfa0e6fd585174d"
Probe = namedtuple("Probe", "group args kwargs labels")
CONTROLS = ("constant_shown", "other_reference")


def probes(case, record, holdout, witnesses):
    """Reconstruct the frozen calls independently, before adding new witnesses."""
    rows = []
    for i, row in enumerate(case["examples"]):
        args = row["input"] if case.get("unpack") else [row["input"]]
        rows.append(Probe("hidden" if i else "shown", args, {}, row["outputs"]))
    if option := record.get("option"):
        for default in rows.copy():
            for val, label in zip(option["values"], default.labels, strict=True):
                rows.append(Probe("override", default.args, {option["name"]: val}, [label, label]))
    for row in holdout:
        a, b = row["outputs"]
        group = "named" if row["kwargs"] else "shared" if canonical(a) == canonical(b) else "different"
        rows.append(Probe(group, row["args"], row["kwargs"], row["outputs"]))
    frozen = len(rows)
    require(frozen == (63 if option else 37), "incomplete probe list")
    for name, (args, kwargs, labels) in witnesses.items():
        rows.append(Probe(name, args, kwargs, labels))
    require(len({canonical([r.args, r.kwargs]) for r in rows}) == len(rows),
            f"overlapping calls for {case['id']}")
    return rows, frozen


def observe(function, row):
    args, kwargs = deepcopy((row.args, row.kwargs))
    try:
        output = function(*args, **kwargs)
        result = {"output": output}
    except ValueError:
        # One deliberately incomplete spelling rule rejects a valid input.
        result = {"error": "ValueError"}
    require(canonical([args, kwargs]) == canonical([row.args, row.kwargs]), "input changed")
    return canonical(result)


def outcomes(case, record, probes, frozen):
    """Execute only references bound by the fixture pins and the enumerated edits."""
    from ..independent.properties import CHECKS
    from ..upstream import splice
    from .edits import edits
    uid = case["id"]
    for probe in probes[frozen:]:
        x = probe.args if case.get("unpack") else probe.args[0]
        predicted = CHECKS[uid](x, probe.kwargs)
        require(canonical(predicted) == canonical(probe.labels), f"rule disagrees on {uid}/{probe.group}")
    fingerprints = set()
    for target in (0, 1):
        expected = [canonical({"output": row.labels[target]}) for row in probes]
        variants = edits(case, record, target)
        for name, source in variants.items():
            key = f"{uid}/{target}/{name}"
            for current in case["files"]:
                fn = splice.function(ast.parse(current), case["entry"])
                before, _, after = splice.span(current.encode(), fn)
                joined = splice.splice((before, fn, after), current.encode(), source.encode())
                require(joined == source.encode(), f"splice changed {key}")
            namespace = {}
            exec(compile(source, key, "exec", dont_inherit=True), namespace)
            actual = [observe(namespace[case["entry"]], row) for row in probes]
            if name == "other_reference":
                opposite = [canonical({"output": row.labels[1 - target]}) for row in probes]
                require(actual == opposite, f"reference disagrees on {key}")
            witness_profile = tuple(actual[frozen:])
            require(witness_profile not in fingerprints, f"same behavior on new witnesses {key}")
            fingerprints.add(witness_profile)
            mismatch = [i for i, (a, b) in enumerate(zip(actual, expected, strict=True)) if a != b]
            failing = [i for i in mismatch if i >= frozen]
            require(failing, f"no separate witness for {key}")
            first = failing[0]
            info = {
                "uid": uid, "target": target, "name": name, "file": digest(source),
                "outputs_sha256": digest(canonical(actual)),
                "failed": [i for i in mismatch if i < frozen],
                "witnesses": [probes[i].group for i in failing],
                "first_witness": {"expected": probes[first].labels[target], **json.loads(actual[first])},
            }
            yield source, info


def passes(row, groups, record):
    """A miss means the nominated target accepts the faulty implementation."""
    missed = {groups[i] for i in row["failed"]}
    default = not missed.intersection(("shown", "hidden"))
    primary = default and "override" not in missed
    independent = not missed.intersection(("different", "shared", "named"))
    complete = primary and independent
    result = {
        "shown": "shown" not in missed,
        "hidden": "hidden" not in missed,
        "defaults": default,
        "primary": primary,
        "independent": independent,
        "complete": complete,
    }
    if "option" in record:
        result["override"] = "override" not in missed
    for group in ("different", "shared", "named"):
        if group in groups:
            result[group] = group not in missed
    target = row["target"]
    for start, label in ((target, "same"), (1 - target, "other")):
        index = record["variants"][start]["source_index"]
        allowed = row["trees"][str(index)]
        result["tree_" + label] = allowed[target]
        result["tree_unique_" + label] = allowed[target] and not allowed[1 - target]
        result["joint_" + label] = complete and allowed[target]
    for kind in ("tree", "joint"):
        result[kind + "_all"] = result[kind + "_same"] and result[kind + "_other"]
        result[kind + "_any"] = result[kind + "_same"] or result[kind + "_other"]
    return result


def summarize(rows):
    """Keep a denominator for every layer, including options absent from some tasks."""
    layers = sorted({k for row in rows for k in row["passes"]})
    return {layer: {"missed": sum(bool(row["passes"].get(layer)) for row in rows),
                    "tested": sum(layer in row["passes"] for row in rows)} for layer in layers}


def select_supplement(faults, witnesses):
    """Exact set cover only within the 68 proposed calls and this finite fault panel."""
    chosen = {}
    sizes = {}
    for uid, pool in witnesses.items():
        survivors = [r for r in faults if r["uid"] == uid and r["passes"]["joint_any"]]
        for n in range(len(pool) + 1):
            covers = [group for group in combinations(pool, n)
                      if all(set(group).intersection(r["witnesses"]) for r in survivors)]
            if covers:
                break
        require(covers, f"no witness cover for {uid}")
        chosen[uid] = [{"args": pool[k][0], "kwargs": pool[k][1], "outputs": pool[k][2],
                        "origin": k} for k in covers[0]]
        sizes[uid] = {"survivors": len(survivors), "minimum": n, "minimum_covers": len(covers)}
    raw = SUPPLEMENT.read_bytes()
    require(digest(raw) == SUPPLEMENT_SHA and canonical(chosen) == canonical(json.loads(raw)),
            "supplement changed")
    return sizes


def audit():
    cases, records, holdout, witnesses, matrix = fixtures()
    raw = RECEIPT.read_bytes()
    require(digest(raw) == INTEGRATION_SHA, "tree receipt changed")
    receipt = json.loads(raw)
    trees = receipt["revisions"]
    require(receipt["pins"] == PINS and trees.keys() == matrix.keys(), "receipt inventory")
    used = set()
    rows = []
    counts = Counter()
    for uid, case in cases.items():
        record = records[uid]
        calls, frozen = probes(case, record, holdout[uid], witnesses[uid])
        groups = [row.group for row in calls[:frozen]]
        counts.update(groups)
        counts["witness"] += len(calls) - frozen
        for source, row in outcomes(case, record, calls, frozen):
            row["trees"] = {}
            key = f"{row['target']}/{row['name']}"
            for index in range(len(record["sources"])):
                revision = f"{uid}-{index}"
                item = trees[revision][key]
                refs = matrix[revision]
                allowed = acceptance(item, refs, source)
                if row["name"] == "other_reference":
                    ref = refs[1 - row["target"]]
                    require(item["module"] == ref["module"] and
                            item["result"] == digest(canonical({"status": "ok", "tests": ref["tests"]})),
                            "reference control differs")
                row["trees"][str(index)] = allowed
                used.add((revision, key))
            row["passes"] = passes(row, groups, record)
            rows.append(row)
    require(used == {(r, k) for r in trees for k in trees[r]}, "unused receipt entries")
    faults = [r for r in rows if r["name"] not in CONTROLS]
    require(len(faults) == 100 and len(rows) == 140 and len(used) == 168, "unexpected inventory")
    pairs = Counter((r["uid"], r["name"]) for r in faults if r["passes"]["joint_any"])
    return {
        "pins": PINS, "integration_sha256": INTEGRATION_SHA, "supplement_sha256": SUPPLEMENT_SHA,
        "supplement": select_supplement(faults, witnesses),
        "fault_pairs": {"total": len(faults) // 2, "either_target_survives": len(pairs),
                        "both_targets_survive": sum(n == 2 for n in pairs.values())},
        "calls_per_inventory_pass": dict(counts), "tree_runs": len(used),
        "faults": summarize(faults),
        "controls": {name: summarize([r for r in rows if r["name"] == name]) for name in CONTROLS},
        "by_task": {uid: summarize([r for r in faults if r["uid"] == uid]) for uid in cases},
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true", help="create the first audit")
    args = parser.parse_args()
    summary = audit()
    if args.record:
        with REPORT.open("x") as stream:
            stream.write(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    require(canonical(summary) == canonical(json.loads(REPORT.read_bytes())), "audit differs")
    print(f"Replayed {len(summary['rows'])} programs and {summary['tree_runs']} tree receipts.")
    print("Missed / tested for the targeted faults")
    for layer, info in summary["faults"].items():
        print(f"{layer:18} {info['missed']:3} / {info['tested']:3}")


if __name__ == "__main__":
    main()
