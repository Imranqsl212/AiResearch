"""Export or audit one portable JavaScript measurement. Only evaluate runs submitted code."""
import argparse
import json
from pathlib import Path

from . import study, exercise


def main():
    p = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    commands = p.add_subparsers(dest="cmd",required=True)
    c = commands.add_parser("check",help="replay the worked rule and withheld archived outcomes")
    c.add_argument("--write",action="store_true",help="regenerate the archival summary")
    e = commands.add_parser("export",help="write an unused public directory")
    e.add_argument("directory",type=Path)
    s = commands.add_parser("score",help="offline ranges or points without running submitted code")
    s.add_argument("directory",type=Path)
    s.add_argument("--grades",type=Path)
    s.add_argument("--full",action="store_true",help="show row labels and ungraded files by priority")
    a = commands.add_parser("evaluate",allow_abbrev=False,help="explicit execution on a prepared Mac")
    a.add_argument("directory",type=Path)
    a.add_argument("grades",type=Path,help="new private output file")
    a.add_argument("--execute-in",type=Path,required=True,help="trusted js_grading build")
    a.add_argument("--files",type=int,help="verify the first K distinct unknown files, default all")
    args = p.parse_args()
    if args.cmd=="export":
        data = study.export(args.directory)
    elif args.cmd=="evaluate":
        data = study.evaluate(args.directory,args.grades,args.execute_in,args.files)
    elif args.cmd=="score":
        data = study.score(args.directory,args.grades,full=args.full)
    else:
        data = exercise.run(args.write)
    print(json.dumps(data,indent=2,sort_keys=True,allow_nan=False))


if __name__=="__main__":
    main()
