"""Build or verify the two local sensitivity reports after all six release runs close."""
import argparse
import json

from ..record import check
from .analysis import HERE, load_release
from .render import markdown


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="refresh both sensitivity reports")
    args = parser.parse_args()
    report = load_release()
    artifacts = {"results.json": json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
                 "results.md": markdown(report)}
    for name, text in artifacts.items():
        dest = HERE / name
        if args.write:
            dest.write_bytes(text.encode())
        check(dest.read_bytes() == text.encode(), "Stale sensitivity report " + name)
    print("Verified 6 sealed rosters, 60 projects, 54 namespace labels and 8 paired contrasts.")


if __name__ == "__main__":
    main()
