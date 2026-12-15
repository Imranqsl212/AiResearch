"""Check private-audit constants or exercise a literal, offline responder."""
import argparse
from ..record import dump
from .design import verify
from .runner import example, replay

p = argparse.ArgumentParser(description=__doc__)
g = p.add_mutually_exclusive_group()
g.add_argument("--example",metavar="FRESH_DIRECTORY")
g.add_argument("--check",metavar="DIRECTORY")
p.add_argument("--depth",type=int,choices=range(1,9))
args = p.parse_args()
if args.depth and not args.example:
    p.error("--depth needs --example")
verify()
if args.example:
    print(dump(example(args.example,args.depth or 8)))
if args.check:
    print(dump(replay(args.check)))
