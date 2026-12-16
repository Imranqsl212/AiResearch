"""Recount frozen wording plans or, explicitly, compare closed evidence with the published table."""

import argparse
import gzip
import json

from .archive import baseline, drift, evaluate, final_archives
from .contrasts import summarize
from .plans import ROOT, WAVES, audit_plans, check, decode, frozen
from .receipts import Evidence, References
from .reconcile import reconcile


def reconstruct(root):
    checks, plans, tickets = audit_plans(root)
    headers = {wave: frozen(root, wave)[0] for wave in WAVES}
    refs = References(root, headers["wording_t"])
    logs, usage, status = final_archives(root, headers, plans)
    if status == "absent":
        check(not any((root / "wording" / name).exists() for name in ("executions.json.gz", "results.json.gz")),
              "products without dispatches")
        return dict(checks=checks, status=status, usage=usage, absent=True, complete=False)
    records = decode(gzip.decompress((root / "wording/executions.json.gz").read_bytes()))
    profiles, grades, executions = evaluate(plans, logs, Evidence(refs, records))
    analysis = summarize(profiles)
    previous = baseline(root, refs, tickets, root / "clarify/ticket_checks.json.gz")
    analysis["absent"] = False
    return dict(checks=checks, status=status, logs=logs, usage=usage, profiles=profiles, grades=grades,
                executions=executions, drift=drift(profiles, previous), **analysis)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", action="store_true", help="open sealed archives and compare with final results")
    parser.add_argument("--details", action="store_true", help="include all strata, cells, contrasts and drift keys")
    args = parser.parse_args()
    if not args.sealed:
        print(json.dumps(audit_plans()[0], indent=2))
        return
    data = reconstruct(ROOT)
    if data["absent"]:
        print(json.dumps(dict(absent=True, usage=data["usage"]), indent=2))
        return
    # Open the scorer output only after all classifications and contrasts have been determined.
    report = decode(gzip.decompress((ROOT / "wording/results.json.gz").read_bytes()))
    reconcile(data, report)
    fields = ["status", "complete", "primary", "usage", "executions"]
    if args.details:
        fields.extend(["groups", "drift"])
    print(json.dumps(dict(reconciled=True, **{field: data[field] for field in fields}), indent=2))


if __name__ == "__main__":
    run()
