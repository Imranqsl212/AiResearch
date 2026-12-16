"""Add the fallback template's extra fonts and packages to a local resource ZIP."""
import argparse
from pathlib import Path

from ..article.bundle import BUNDLE,assemble
from .compose import HERE

SUPPLEMENT = (HERE/"EXTRA.sha256","c6601f54623519807abe3f73795c5861b68b126b5e1742ed618dadf8eec3cd22",63)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resources",type=Path,help="Flat cache directory for bundle "+BUNDLE)
    parser.add_argument("destination",type=Path,help="New zip file outside the package")
    args = parser.parse_args()
    assemble(args.resources,args.destination,extra=SUPPLEMENT)
