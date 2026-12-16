"""Synthetic threshold bounds by default. Use --sealed only for complete measured rosters."""
import argparse
from .study import main


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--sealed",action="store_true")
    p.add_argument("--write",action="store_true",help="write a new artifact exactly once")
    args = p.parse_args()
    main(args.sealed,args.write)
