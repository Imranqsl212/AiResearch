"""Audit the 21 follow-up ledgers and combine them with the separate S1 estimates."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

from ..followup import batches, pack, recount
from ..guard import check
from ..transport import encode, file_hash
from . import diagnostics

KEYS = ("seven", "large", "small", "repeat", *batches.JOBS)
S1 = Path(__file__).resolve().parents[1] / "results"


def replay(root):
    check(len(set(KEYS)) == 21, "study count")
    ledger = json.loads((root / "budget/queue.json").read_bytes())["jobs"]
    check(set(ledger) == set(KEYS[2:]), "incomplete or unknown batch ledger")
    for k in KEYS:
        check((recount.original(root, k) / "outcome.json").is_file(), "missing group " + k)
    report = recount.analyze(root, KEYS, diagnostics=diagnostics)
    check(set(report["models"]) == set(pack.catalog()), "model roster")
    coverage = []
    for k in KEYS:
        receipt = json.loads((recount.original(root, k) / "outcome.json").read_bytes())
        if k in ("seven", "large", "small", "repeat"):
            per = 16320 if k == "repeat" else 20848
        else:
            _, _, start, end, _ = batches.JOBS[k]
            per = end - start
        for family, counts in report["groups"][k].items():
            lane = receipt["lanes"][family]
            received = lane["responses"]
            check(lane["starts"] == lane["ends"] == received == per-counts["unattempted"], "counts")
            check(received == sum(n for key,n in counts.items() if key.startswith(("fixed_", "free_"))), "validity sum")
            coverage.append(dict(group=k, model=family, assigned=per, received=received,
                                 missing=per-received, valid=counts.get("fixed_valid",0)+counts.get("free_valid",0),
                                 length=counts.get("free_length",0)+counts.get("fixed_length",0),
                                 other_invalid=counts.get("free_invalid",0)+counts.get("fixed_invalid",0),
                                 archive=lane["digest"], study=receipt["study"]))
    check(sum(r["received"] for r in coverage)==520121 and sum(r["assigned"] for r in coverage)==529536, "follow-up counts")
    check({(r["model"],r["received"]) for r in coverage if r["missing"]} == {("mn",1614),("p4",491)}, "interruption pattern")
    for f, m in report["models"].items():
        check(all(k in m for k in ("panels","length","paired_format","prior","block_detail")), "incomplete model")
        check(m["block_detail"]["blocks"]["net"] == m["panels"]["primary"]["net"], "paired blocks")
        good = sum(a["strict"]["valid"] for key,a in m["length"]["arms"].items() if key!="baseline24")
        check(good == sum(row["valid"] for row in coverage if row["model"]==f and row["group"].startswith("length-")), "contract-specific scoring")
    report["coverage"] = coverage
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("out",type=Path)
    args = p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    target = args.out / "verified.json"
    report = replay(args.data)
    tmp = target.with_suffix(".tmp")
    tmp.write_bytes(encode(report)+b"\n")
    tmp.replace(target)
    print("Verified follow-up summary", file_hash(target), flush=True)
    from . import metrics
    metrics.export(report, args.out, S1)


if __name__ == "__main__":
    main()
