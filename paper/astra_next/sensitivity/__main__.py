"""Run only after replaying the frozen scorer on the two closed waves."""
import argparse
import json
from pathlib import Path

from .report import markdown, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path, help="verified transfer/results.json")
    parser.add_argument("--json", action="store_true", help="exact fractions and witness weights")
    args = parser.parse_args()
    try:
        data = report(args.summary.read_bytes())
    except (OSError, KeyError, AttributeError, TypeError, OverflowError, ValueError) as error:
        parser.error(f"Expected a complete verified transfer summary ({error})")
    print(json.dumps(data, indent=2, sort_keys=True, default=str) if args.json else markdown(data))


if __name__ == "__main__":
    main()
