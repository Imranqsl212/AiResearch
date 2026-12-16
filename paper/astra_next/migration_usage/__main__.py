"""Verify migration accounting offline, or create the final evidence once."""
import argparse
import json
import zlib

from .audit import _check, plans


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plans", action="store_true", help="verify both migration schedules only")
    mode.add_argument("--write", action="store_true", help="save the final ledger and any prefixes once")
    args = parser.parse_args()
    try:
        result = plans() if args.plans else _check(writing=args.write)[0]
    except (EOFError, KeyError, OSError, OverflowError, TypeError, ValueError, zlib.error) as error:
        parser.exit(1, f"Migration accounting failed | {error}\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
