"""Check the authored controls or the complete, closed JS handoff study."""
import argparse
import json

from .verify import verify


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sealed", action="store_true", help="also verify both closed profiles and the report")
    print(json.dumps(verify(parser.parse_args().sealed), sort_keys=True))


if __name__ == "__main__":
    main()
