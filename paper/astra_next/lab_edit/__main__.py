"""Export, verify, or score a fresh matched selection and editing measurement."""
import argparse
import json
from pathlib import Path
from .study import evaluate,exercise,export,replay


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="cmd",required=True)
    commands.add_parser("check",help="validate portable prompts and run deterministic controls")
    e = commands.add_parser("export",help="make a new public directory")
    e.add_argument("scope",choices=("mini","matched"))
    e.add_argument("directory",type=Path)
    s = commands.add_parser("score",help="read checks only, never run submitted code")
    s.add_argument("directory",type=Path)
    s.add_argument("--grades",type=Path)
    s.add_argument("--full",action="store_true",help="include row labels and all matched-study diagnostics")
    a = commands.add_parser("evaluate",help="explicitly execute admissible submissions in local isolation")
    a.add_argument("directory",type=Path)
    a.add_argument("grades",type=Path)
    a.add_argument("--execute-in",type=Path,required=True,help="separately prepared macOS tree environment")
    opts = p.parse_args()
    if opts.cmd=="export":
        data = export(opts.scope,opts.directory)
    elif opts.cmd=="evaluate":
        data = evaluate(opts.directory,opts.grades,opts.execute_in)
    elif opts.cmd=="score":
        data = replay(opts.directory,opts.grades,opts.full)
    else:
        data = exercise()
    print(json.dumps(data,indent=2,sort_keys=True,allow_nan=False))


if __name__=="__main__":
    main()
