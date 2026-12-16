"""Print an offline summary of explicitly named complete waves."""
import argparse
import json

from .score import score_wave


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wave_directory", nargs="+")
    args = parser.parse_args()
    for path in args.wave_directory:
        print(json.dumps(score_wave(path), sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
