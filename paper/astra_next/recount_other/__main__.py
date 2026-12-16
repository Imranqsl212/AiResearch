"""Audit frozen plans, or explicitly recount complete sealed profiles."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from zlib import error as CompressionError

from . import archive, decode, design, javascript, tally
from .archive import ROOT, WAVES, require, stamp


def audit_wave(root, wave, cases, sealed):
    roster = archive.plan(root, wave)
    if roster.family == "crossed":
        grid = design.crossing(roster, cases)
    elif roster.family == "cycle":
        old = archive.plan(root, "panel_" + wave[-1])
        grid = design.balanced(root, roster, old, cases)
    else:
        grid = design.transfer(roster, cases)
    result = {"plan": roster.summary(), "design": grid.report}
    if not sealed:
        return result, []

    ends, evidence = archive.events(root, roster)
    result["receipts"] = evidence
    if roster.family == "crossed":
        result["outcomes"] = tally.crossed_totals(grid, ends)
    elif roster.family == "cycle":
        prior, prior_info = archive.events(root, old)
        result["panel_receipts"] = prior_info
        result["outcomes"] = tally.cycle_totals(grid, ends, prior)
    else:
        rows, result["evaluator"] = javascript.reconstruct(root, roster, grid, ends, evidence, cases)
        result["outcomes"] = javascript.summarize(rows, cases)
    size = {"cycle": 192, "crossed": 224, "js_transfer": 40}[roster.family]
    intervals = [(stamp(ends[i]["started_utc"]), stamp(ends[i + size - 1]["finished_utc"]),
                  wave, i // size) for i in range(0, len(ends), size)]
    return result, intervals


def rotations(family, intervals, warnings):
    ordered = sorted(intervals)
    batches = defaultdict(list)
    for _, _, wave, block in ordered:
        batches[block].append(wave[-1])
    if [b for _, _, _, b in ordered] != sorted(b for _, _, _, b in ordered):
        warnings.append(f"{family} profile batches cross planned block boundaries")
    order = ["".join(batches[i]) for i in sorted(batches)]
    if family == "js_transfer":
        expected = "gt tg tg tg tg gt tg gt tg gt gt tg gt gt".split()
        if order != expected:
            warnings.append("JS profile order differs from the activation schedule")
    elif family == "crossed" and Counter(order) != {"gt": 8, "tg": 8}:
        warnings.append("Crossed profiles have unequal first turns")
    elif family == "cycle" and (len(order) != 4 or not all(sorted(s) == list("gqt") for s in order)):
        warnings.append("Cycle group order differs from the protocol")
    return order


def audit(root=ROOT, waves=WAVES, *, sealed=False):
    require(waves and len(set(waves)) == len(waves) and set(waves) <= set(WAVES), "invalid wave selection")
    if sealed:
        archive.check_closed(root, waves)
    cases = decode.fixtures(root)
    results, warnings, intervals = {}, [], []
    for wave in waves:
        data, times = audit_wave(root, wave, cases, sealed)
        results[wave] = data
        intervals.extend(times)
        if sealed:
            for field in ("receipts", "panel_receipts"):
                if field in data:
                    info = data[field]
                    if info["starts_before_window"] or info["starts_at_or_after_cutoff"]:
                        warnings.append(f"{wave} {field} has starts outside the protocol window")
    if sealed:
        times = sorted(intervals)
        for (_, finish, a, _), (start, _, b, _) in zip(times, times[1:]):
            if finish > start:
                warnings.append(f"overlapping collection blocks for {a} and {b}")
    checks = {}
    for family, keys in design.group(waves, lambda w: w.rsplit("_", 1)[0]).items():
        digest = design.single((results[k]["plan"]["input_multiset_sha256"] for k in keys),
                               f"{family} profile inputs differ")
        reference = results[keys[0]]["design"]["block_order"]
        require(all(results[k]["design"]["block_order"] == reference for k in keys),
                f"{family} profile task or context order differs")
        complete = len(keys) == (3 if family == "cycle" else 2)
        checks[family] = {"waves": sorted(keys), "complete_profile_set": complete,
                          "common_input_multiset_sha256": digest}
        if sealed and complete:
            selected = [t for t in intervals if t[2] in keys]
            checks[family]["profile_order_by_collection_block"] = rotations(family, selected, warnings)
    return {
        "schema": "astra-recount-other-v1", "mode": "sealed" if sealed else "preflight",
        "waves": results, "profile_checks": checks, "protocol_deviations": warnings,
        "planned_assignments": sum(r["plan"]["assignments"] for r in results.values()),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight", action="store_true", help="Read only frozen plans, sources and fixtures")
    mode.add_argument("--sealed", action="store_true", help="Require all selected archives and JS receipts")
    parser.add_argument("--wave", action="append", choices=WAVES, help="Repeat to select profiles, default all")
    parser.add_argument("--root", type=Path, default=ROOT, help="Path to the astra_next archive")
    parser.add_argument("--output", type=Path, help="Exclusively create a JSON report, default stdout")
    args = parser.parse_args(argv)
    try:
        report = audit(args.root, args.wave or WAVES, sealed=args.sealed)
        text = json.dumps(report, sort_keys=True, allow_nan=False, indent=2) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as f:
                f.write(text)
        else:
            sys.stdout.write(text)
    except (OSError, EOFError, CompressionError, KeyError, IndexError, TypeError, ValueError) as e:
        parser.error(str(e))
    if report["protocol_deviations"]:
        print("Review protocol_deviations in the JSON report.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
