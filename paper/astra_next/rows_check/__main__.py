"""Read-only entry points. Only --sealed may read completed response archives."""
import argparse
import gzip
import json

from .plans import ROOT, describe, verify
from .records import decode, read, require


def compare(expected, actual, name="result"):
    require(type(expected) is type(actual), f"type mismatch at {name}")
    if isinstance(expected, dict):
        require(expected.keys() == actual.keys(), f"fields mismatch at {name}")
        for key in expected:
            compare(expected[key], actual[key], f"{name}.{key}")
    elif isinstance(expected, list):
        require(len(expected) == len(actual), f"length mismatch at {name}")
        for i, value in enumerate(expected):
            compare(value, actual[i], f"{name}[{i}]")
    else:
        require(expected == actual, f"value mismatch at {name}")


def sealed(study, root=ROOT):
    from .counts import repeats, summarize
    from .receipts import read_archives

    replies = read_archives(study)
    profiles = {}
    for p in "gt":
        profiles[p] = summarize(study.histories[p], replies["rows_" + p])
        profiles[p]["repeats"] = repeats(study, replies, p)
    expected = {"status": "complete", "profiles": profiles}
    actual = decode(gzip.decompress(read(root / "full_rows" / "results.json.gz")))
    compare(expected, actual)
    return {"mode": "sealed", "profiles": {p: x["primary"] for p, x in profiles.items()},
            "all_result_fields_match": True}


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    choice = cli.add_mutually_exclusive_group(required=True)
    choice.add_argument("--preview", action="store_true", help="reconstruct preflight from prior plans")
    choice.add_argument("--plans", action="store_true", help="also require both new frozen plans")
    choice.add_argument("--sealed", action="store_true", help="after both seals, check all result fields")
    args = cli.parse_args()
    try:
        study = verify(preview=args.preview)
        out = sealed(study) if args.sealed else describe(study)
        print(json.dumps(out, indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, IndexError, TypeError, EOFError) as exc:
        cli.exit(1, f"Verification failed. {exc}\n")


if __name__ == "__main__":
    main()
