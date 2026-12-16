"""Run directly from the repository root. See README.md."""
import argparse
import json
from pathlib import Path
import sys
import zlib

from counts import ceilings, summarize
from design import ROOT, encode, load_plans, require, strict_json
from receipts import read_sealed


def recount(runs, sealed):
    plans = load_plans(runs)
    report = {"mode": "sealed" if sealed else "plans-only", "profiles": {}}
    for wave, (header, trials) in plans.items():
        prompts = {x.row["prompt"] for x in trials}
        report["profiles"][wave] = dict(
            model=header["model"], manifest=header["manifest"], plan_sha256=header["plan_sha256"],
            assignments=len(trials), unique_prompts=len(prompts), repeated_pairs=len(trials)-len(prompts),
            policy_ceiling_of_60=ceilings(trials))
    report["planned_assignments"] = sum(item["assignments"] for item in report["profiles"].values())
    require(report["planned_assignments"] == 11040, "panel denominator mismatch")
    if sealed:
        profiles, hashes = read_sealed(plans, runs)
        for wave, answers in profiles.items():
            report["profiles"][wave].update(events_sha256=hashes[wave], **summarize(answers))
    return report


def compare_report(actual, previous):
    require(encode(strict_json(previous)) == encode(actual), "saved recount differs from recomputation")


def main():
    parser = argparse.ArgumentParser(description="Independently audit the fixed panel plans and seals.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plans-only", action="store_true", help="do not read seals or events")
    mode.add_argument("--sealed", action="store_true", help="require all three sealed event streams")
    parser.add_argument("--runs", type=Path, default=ROOT / "runs", help="directory of panel_q, panel_g, panel_t")
    parser.add_argument("--compare", type=Path, help="check a prior JSON report from this program")
    args = parser.parse_args()
    try:
        report = recount(args.runs, args.sealed)
        if args.compare:
            compare_report(report, args.compare.read_bytes())
            print("Saved report matches the independent recount.", file=sys.stderr)
        else:
            print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))
    except (OSError, EOFError, ValueError, TypeError, KeyError, IndexError, zlib.error) as error:
        parser.exit(1, f"Panel audit failed: {error}\n")


if __name__ == "__main__":
    main()
