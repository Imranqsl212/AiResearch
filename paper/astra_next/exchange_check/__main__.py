"""Offline design verification by default. Scoring requires --sealed."""
import argparse
import json

from .verify import verify


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed", action="store_true", help="read the three sealed cycles and check pairing.json")
    out = verify(sealed=p.parse_args().sealed)
    print(json.dumps(out, sort_keys=True))


if __name__ == "__main__":
    main()
