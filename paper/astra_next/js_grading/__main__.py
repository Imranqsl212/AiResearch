import argparse
import json
from pathlib import Path
import sys

from . import execute, prepare


def main():
    parser = argparse.ArgumentParser(description="Offline macOS evaluator for Astra JS adapters")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("prepare", help="compile the embedder and verify local library bundles")
    build.add_argument("install_root", type=Path)
    build.add_argument("build_dir", type=Path)
    replay = commands.add_parser("verify", help="run both authored files on all eight inputs per case")
    replay.add_argument("build_dir", type=Path)
    run = commands.add_parser("run", help="execute one whole file with one JSON value on stdin")
    run.add_argument("build_dir", type=Path)
    run.add_argument("case_id")
    run.add_argument("file", type=Path)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare(args.install_root, args.build_dir)
    elif args.command == "verify":
        from .verify import verify
        result = verify(args.build_dir)
    else:
        result = execute(args.file.read_bytes().decode("utf-8"), args.case_id,
                         json.load(sys.stdin), build_dir=args.build_dir)
    print(json.dumps(result, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
