"""Export, collect and check ASTRA choices without a model service."""
import argparse
import json
from pathlib import Path

from . import adapter, study


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for action, help_text in (
        ("export", "create a new public prompt directory"),
        ("demo", "run and seal the public toy baseline"),
        ("seal", "validate and seal your own responses.jsonl"),
        ("score", "verify the complete bundle and print a JSON report"),
    ):
        command = actions.add_parser(action, help=help_text)
        if action == "export":
            command.add_argument("suite", choices=adapter.MANIFESTS)
        command.add_argument("directory", type=Path)
        if action == "seal":
            command.add_argument("--model", required=True, help="model name and revision")
    args = parser.parse_args()
    try:
        if args.action == "export":
            result = study.export(args.directory, args.suite)
        elif args.action == "demo":
            result = adapter.collect(args.directory, "confirmation-then-keep-v1", adapter.baseline)
        elif args.action == "seal":
            result = adapter.seal(args.directory, args.model)
        else:
            result = study.score(args.directory)
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
