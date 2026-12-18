"""Offline instrumentation for a prospective, paired caller pilot."""
from argparse import ArgumentParser
from importlib import import_module
import json
from pathlib import Path
import sys
import unittest

from . import inspect_design, ledger
from .schedule import HERE, canonical, require, roster


def no_network(event, args):
    if event in {"socket.connect","socket.bind","socket.getaddrinfo","socket.sendto"}:
        raise ValueError("offline preparation and scoring only")


def read_jsonl(path):
    with path.open("rb") as f:
        for number,line in enumerate(f,1):
            require(len(line)<=65536 and line.endswith(b"\n"),f"damaged line {number}")
            yield ledger.strict(line.decode("utf-8"))


def print_data(obj):
    print(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False,ensure_ascii=False))


def export(plan,path):
    # Exclusive create protects existing assignments. Partial files must be inspected.
    count = 0
    with path.open("xb") as f:
        for j in ledger.jobs(plan):
            f.write((canonical(j)+"\n").encode("utf-8"))
            count += 1
    require(count==5936,"partial assignment frame")
    print("Wrote",count,"planned rows. No requests sent.")


def verify():
    inspect_design.verify()
    suite = unittest.defaultTestLoader.loadTestsFromModule(import_module(__package__+".test_pilot"))
    result = unittest.TextTestRunner().run(suite)
    require(result.wasSuccessful() and not result.skipped and result.testsRun>0,"pilot self-test")


def parser():
    cli = ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command",required=True)
    sub.add_parser("verify",help="compare two scorers and run negative controls")
    sub.add_parser("design",help="print the frozen descriptive design")
    sub.add_parser("profiles",help="print a simulated profile template")
    ex = sub.add_parser("example",help="display an input-only packet")
    ex.add_argument("--arm",default="code",choices=("code","table","ask","neutral","order_code",
                                                      "order_table","history","abstract"))
    p = sub.add_parser("export",help="prepare a new assignment file without inference")
    p.add_argument("profiles",type=Path)
    p.add_argument("out",type=Path)
    p = sub.add_parser("grade",help="score a complete or interrupted single-attempt ledger")
    p.add_argument("profiles",type=Path)
    p.add_argument("responses",type=Path)
    return cli


def main():
    sys.dont_write_bytecode=True
    sys.addaudithook(no_network)
    args = parser().parse_args()
    require(__debug__ and sys.version_info >= (3,11),"run Python 3.11+ without optimization")
    if args.command=="verify":
        verify()
    elif args.command=="design":
        print_data(json.loads((HERE/"design.json").read_bytes()))
    elif args.command=="profiles":
        print_data(ledger.strict((HERE/"profiles.example.json").read_bytes()))
    elif args.command=="example":
        print_data(next(packet for t,case,packet in roster() if t.arm==args.arm and "msgpack" in case["package"]))
    else:
        if args.command=="export":
            inspect_design.verify()
        config = ledger.strict(args.profiles.read_text(encoding="utf-8"))
        ledger.configure(config)
        if args.command=="export":
            export(config,args.out)
        else:
            require(inspect_design.manifest()==(HERE/"design.json").read_bytes(),"changed design")
            print_data(ledger.recount(config,read_jsonl(args.responses)))


if __name__=="__main__":
    main()
