"""Export, collect and score new replies with the original public decision interfaces."""
import argparse
import json
from pathlib import Path

from . import adapter, study


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action", required=True)
    commands.add_parser("check", help="verify identical public exports from both frozen orders")
    for name, description in (
        ("export", "export public requests to a fresh directory"),
        ("demo", "collect fixed toy answers and seal them"),
        ("seal", "validate and bind an external responses.jsonl"),
        ("score", "verify a sealed response file and report all scores"),
    ):
        sub = commands.add_parser(name, help=description)
        if name == "export":
            sub.add_argument("suite", choices=adapter.MANIFESTS)
        sub.add_argument("directory", type=Path)
        if name == "seal":
            sub.add_argument("--model", required=True, help="model name and revision")
    args = p.parse_args()
    try:
        if args.action == "check":
            result = {}
            for suite in adapter.MANIFESTS:
                manifest, public, _ = study.bundle(suite)
                adapter.check((manifest, public) == study.bundle(suite, "g")[:2], "order drift")
                result[suite] = manifest
        elif args.action == "export":
            result = study.export(args.directory, args.suite)
        elif args.action == "seal":
            result = adapter.seal(args.directory, args.model)
        elif args.action == "demo":
            result = adapter.collect(args.directory, "fixed-answer-v1", adapter.baseline)
        else:
            result = study.score(args.directory)
    except (ValueError, OSError, RecursionError) as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
