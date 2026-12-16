"""Offline only. See README.md for the two eligible studies."""
import argparse
import json

from .verify import SIZE, verify


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("study", choices=SIZE)
    try:
        print(json.dumps(verify(arg.parse_args().study), sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, EOFError) as e:
        arg.exit(1, f"Rule audit failed: {e}\n")


if __name__ == "__main__":
    main()
