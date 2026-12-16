"""Test one panel context with a hard budget of one to eight reads."""
import argparse
import json
from pathlib import Path

from .. import panel
from ..lab import adapter
from . import design, study


def main():
    parser = argparse.ArgumentParser(prog="python3 -m paper.astra_next.depth_lab", description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("table", help="check exact ceilings and list minimum prompt counts")
    show = commands.add_parser("explain-fixed", help="show a fixed-position collision and perfect adaptive tree")
    show.add_argument("depth", type=int, choices=range(1,9))
    show.add_argument("--balanced", action="store_true")
    export = commands.add_parser("export", help="create a fresh public prompt directory")
    export.add_argument("depth", type=int, choices=range(1, 9), help="maximum reads per row")
    export.add_argument("directory", type=Path)
    export.add_argument("--balanced", action="store_true", help="require equal class mass")
    export.add_argument("--equal", action="store_true", help="require equal prompt weights")
    export.add_argument("--one-error", action="store_true", help="use a short uniform block forcing one mistake")
    export.add_argument("--fixed", action="store_true", help="target a common set of positions with --one-error")
    export.add_argument("--task", choices=panel.TASKS, default="totals", help="primary program pair")
    export.add_argument("--start", type=int, choices=(0, 1), default=0, help="installed program index")
    export.add_argument("--producer", type=int, choices=(0, 1), default=0, help="output program index")
    for name, help_text in (("demo", "collect and seal the keep-installed baseline"),
                            ("seal", "validate and seal your own responses.jsonl"),
                            ("score", "verify a sealed response file and report agreement")):
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("directory", type=Path)
        if name == "seal":
            sub.add_argument("--model", required=True, help="model name and revision")
            sub.add_argument("--allow-missing", action="store_true",
                             help="accept absent IDs with zero credit on their full weight")
    args = parser.parse_args()
    try:
        if args.action == "table":
            result = design.table()
        elif args.action == "explain-fixed":
            from .explain import explain
            result = explain(args.depth,args.balanced)
        elif args.action == "export":
            result = study.export(args.directory, args.depth, balanced=args.balanced,
                                  equal=args.equal, once=args.one_error, fixed=args.fixed,
                                  task=args.task, start=args.start, producer=args.producer)
        elif args.action == "demo":
            result = study.collect(args.directory, "keep-installed-v1", adapter.baseline)
        elif args.action == "seal":
            result = study.seal(args.directory, args.model, allow_missing=args.allow_missing)
        else:
            result = study.score(args.directory)
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
