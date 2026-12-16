"""Verify the final conditional-study ledger, using only local records."""
import argparse
import json
import zlib

from .audit import _check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true",
                        help="create the final disposition and any prefix snapshots once")
    args = parser.parse_args()
    try:
        states, _ = _check(writing=args.write)
    except (EOFError, KeyError, OSError, OverflowError, TypeError, ValueError, zlib.error) as error:
        parser.exit(1, f"Disposition check failed | {error}\n")
    print(json.dumps(states, sort_keys=True))


if __name__ == "__main__":
    main()
