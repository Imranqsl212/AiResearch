"""Verify the published documentation examples without executing any code from them."""
import argparse
import json
from pathlib import Path

from .audit import verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="verify pinned original modules in an upstream cache")
    parser.add_argument("--execute-isolated", action="store_true",
                        help="also rerun reviewed references on macOS CPython 3.11")
    opt = parser.parse_args()
    data = verify(opt.cache, opt.execute_isolated)
    print(json.dumps(dict(unique_executions=data["receipt_count"], **data["summary"]), indent=2))


if __name__ == "__main__":
    main()
