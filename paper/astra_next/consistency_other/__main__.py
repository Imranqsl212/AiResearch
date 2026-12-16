"""Compare saved cycle, crossed and JavaScript reports with the sealed recount."""
import argparse
import json
from pathlib import Path
import sys

from .compare import ROOT, strict, verify


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Directory containing the study packages")
    command = parser.add_mutually_exclusive_group()
    command.add_argument("--output", type=Path, help="Exclusively create a summary file")
    command.add_argument("--compare", type=Path, help="Verify a prior summary including all input hashes")
    args = parser.parse_args(argv)
    try:
        report = verify(args.root)
        text = json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as f:
                f.write(text)
        elif args.compare:
            prior = json.dumps(strict(args.compare.read_bytes()), indent=2, sort_keys=True, allow_nan=False)
            if prior + "\n" != text:
                raise ValueError("saved consistency summary differs")
        else:
            sys.stdout.write(text)
    except (OSError, ValueError, KeyError, IndexError, TypeError, OverflowError) as e:
        parser.exit(2, f"Comparison stopped: {e}\n")
    if report["protocol_deviations"]:
        print("Check reported protocol deviations separately from score agreement.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
