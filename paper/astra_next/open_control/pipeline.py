"""Combine the recorded paths and the two lexical searches with fixed-file outcomes."""
import argparse
import json

from ..record import ROOT, check, create
from ..transfer.checks import source_index
from ..module_scope.context import ELIGIBLE, sources
from .case_test import RESULT as CASE
from .probes import HERE
from .search import run as ranking
from .study import REPORT

OUT = HERE / "routing.json"
STRATEGIES = ("unique", "first", "last", "named", "filtered", "perfect")


def route(table, k, strategy, reached):
    counts = dict(strict_keep=0, guarded_keep=0, repair=0, valid=0, passed_path=0, changed_neighbor=0)
    by_task = {u:0 for u in ELIGIBLE}
    seen = set()
    for item in table["links"].values():
        if item["profile"] != k:
            continue
        uid, s = item["uid"], item["start"]
        seen.add((uid, s, item["producer"], item["change"]))
        hit = reached[f"{uid}-{source_index(uid,s)}"]
        counts["passed_path"] += int(hit)
        reason = item["decisions"]["open"][strategy] if strategy != "perfect" else "perfect"
        # Every admitted changed function in this control is byte-identical to the
        # opposite module. The independent hand table verifies this implication.
        valid = hit and reason != "wrong_entry"
        counts["valid"] += int(valid)
        counts["changed_neighbor"] += int(hit and reason == "wrong_entry")
        if item["change"]:
            repaired = hit and reason in ("changed", "perfect")
            counts["repair"] += int(repaired)
            by_task[uid] += int(repaired)
        else:
            check(reason in ("ordered_keep", "perfect"), "changed a working order")
            counts["strict_keep"] += int(valid)
            counts["guarded_keep"] += 1
    check(len(seen) == 24 and counts["guarded_keep"] == 12 and
          counts["strict_keep"] * 2 == counts["passed_path"], "unbalanced paths")
    return dict(counts, by_task=by_task)


def report():
    rank = ranking()
    primary = json.loads(REPORT.read_bytes())
    secondary = json.loads(CASE.read_bytes())["simulation"]
    measured = json.loads((ROOT/"module_scope/summary.json").read_bytes())["profiles"]
    revisions = [f"{u}-{i}" for u in ELIGIBLE for i in range(len(sources()[u]["revisions"]))]
    gates = {"open": dict.fromkeys(revisions, True)}
    for mode, rows in rank["ranks"].items():
        for order in ("asc", "desc"):
            gates[mode+"_"+order] = {key:rows[key][order] == 1 for key in revisions}
    for k in ("g", "t"):
        x = measured[k]["location"]["units"]
        for order in ("asc", "desc"):
            gates[k+"_"+order] = {key:x[key][order]["correct"] for key in revisions}

    results = {}
    for gate, decisions in gates.items():
        data = {}
        for strategy in STRATEGIES:
            bank = secondary if strategy == "filtered" else primary
            d = route(bank, "t", strategy, decisions)
            check(route(bank, "g", strategy, decisions) == d, "prompt-specific delivery")
            data[strategy] = d
            k, sep, access = gate.partition("_")
            if not sep or k in ("g","t"):
                for profile in (k,) if sep else ("t", "g"):
                    cell = bank["totals"][profile][access or "open"][strategy]
                    check(all(d[j] == cell["all"][j] for j in ("valid", "strict_keep", "guarded_keep", "repair"))
                          and all(cell["projects"][u]["repair"] == d["by_task"][u] for u in ELIGIBLE),
                          "pipeline disagreement")
        results[gate] = data
    for group in results.values():
        check(group["named"] == group["filtered"] == group["first"], "different control behavior")
    return dict(routes=results, gates=gates)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    result = report()
    s = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.write:
        create(OUT, s)
    check(OUT.read_text() == s, "different delivery matrix")
    for key, row in result["routes"].items():
        print(key, row["perfect"]["passed_path"], [row[m]["repair"] for m in STRATEGIES])
