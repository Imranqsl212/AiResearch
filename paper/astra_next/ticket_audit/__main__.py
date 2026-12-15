"""Check both sealed clarification archives and their reused implementation tickets."""

import argparse
import gzip
import json
from pathlib import Path
import zlib

from ..consistency_edit.trace import digest, read, require, same
from ..recount_aux.receipts import PINS
from ..recount_transfer import recount as edit
from . import evidence, mass


ROOT = Path(__file__).resolve().parents[1]
REPORT = Path(__file__).with_name("results.json")


def run(root=ROOT):
    paths = {k: root / "runs" / ("clarify_" + k) for k in "tg"}
    require(all((path / "seal.json").is_file() for path in paths.values()), "both clarification seals required")
    db = edit.Fixtures()
    designs = {k: evidence.design(k, db) for k in "tg"}
    a, b = (designs[k][0] for k in "tg")
    require(a["manifest"] != b["manifest"] and a["sources"] == b["sources"], "profile identity")
    execution_bytes = gzip.decompress((root / "clarify/ticket_checks.json.gz").read_bytes())
    bank = evidence.Executions(db, read(execution_bytes), a["sources"])
    profiles, trace, received = {}, {}, {}
    for k, path in paths.items():
        header, rows, panel = designs[k]
        seal = read((path / "seal.json").read_bytes())
        raw = gzip.decompress((path / "events.jsonl.gz").read_bytes())
        ends, decisions = evidence.verified(header, rows, seal, raw)
        records, jobs, usage = evidence.separate(rows, ends, decisions, bank)
        profiles[k], trace[k] = mass.profile(records, jobs, panel, usage)
        trace[k].update(model=header["model"], manifest=header["manifest"], seal=seal,
                        freeze_file_sha256=PINS[header["wave"]], plan_sha256=header["plan_sha256"])
        received[k] = ends
    finished = evidence.rotation(received)
    executions = bank.totals()
    # Comparison starts only after all independent grades and client paths are fixed.
    primary = gzip.decompress((root / "clarify/results.json.gz").read_bytes())
    result = dict(last_reply=finished, models=profiles, executions=executions)
    same(result, read(primary), "clarify")
    return dict(assignments=2080, tickets=80, selectors=2000, preservation_controls=40,
                switch_opportunities=40, last_reply=finished, executions=executions, profiles=trace,
                ticket_checks_sha256=digest(execution_bytes), clarification_results_sha256=digest(primary),
                discrepancies=0)


def save_or_check(report, target, write):
    if write:
        with target.open("x", encoding="utf-8") as handle:
            print(json.dumps(report, sort_keys=True, indent=2, allow_nan=False), file=handle)
    same(report, read(target.read_bytes()), "ticket audit")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Create the first verified report")
    options = parser.parse_args()
    try:
        report = run()
        save_or_check(report, REPORT, options.write)
        for k, scores in report["profiles"].items():
            print(k, scores["controls"])
        print("Matched 80 implementation tickets, 2000 linked decisions and every reported cell.")
    except (ValueError, OSError, EOFError, KeyError, TypeError, IndexError, zlib.error) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
