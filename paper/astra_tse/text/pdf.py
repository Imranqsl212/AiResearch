"""Inspect the two PDF copies. Rebuilding is optional and offline by default."""
from argparse import ArgumentParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .compose import build
from .measures import HERE, ROOT, require
from .typeset import compile_tex
from ..checks.layout import check_article


def arguments(description):
    parser = ArgumentParser(description=description)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--write", action="store_true", help="compile, validate and replace PDFs")
    modes.add_argument("--compare", action="store_true", help="require a byte-identical rebuild")
    parser.add_argument("--edition", choices=("article", "review"), help="verify a single edition")
    parser.add_argument("--work", type=Path, help="keep the TeX log and cache in this directory")
    parser.add_argument("--bundle", type=Path, help="local Tectonic dependency bundle")
    parser.add_argument("--fetch", action="store_true", help="allow TeX dependency downloads")
    return parser.parse_args()


def handle(args, folder, targets, inspect):
    editions = [args.edition] if args.edition else targets
    saved = {}
    with TemporaryDirectory() as tmp:
        for name in editions:
            src = targets[name]
            tgt = ROOT/"output"/(src+".pdf")
            if args.write or args.compare:
                data = compile_tex(folder/(src+".tex"), args.work or Path(tmp), args.bundle, args.fetch)
            else:
                data = tgt.read_bytes()
            details = inspect(name, data)
            if args.compare:
                require(data == tgt.read_bytes(), "rebuilt PDF differs from "+tgt.name)
            if args.write:
                saved[tgt] = data
            print(src, json.dumps(details, sort_keys=True))
    for path, data in saved.items():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)


def main():
    args = arguments(__doc__)
    build()
    byline = json.loads((HERE/"metadata.json").read_bytes())["authors"]
    targets = {"article":"article","review":"review"} if byline else {"review":"review"}
    require(not args.edition or args.edition in targets,"edition absent from this companion")
    handle(args, HERE, targets, check_article)


if __name__ == "__main__":
    main()
