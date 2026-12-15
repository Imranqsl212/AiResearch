"""Add the identity experiment to the verified 35-roster ledger."""
from argparse import ArgumentParser

from .. import record
from ..disposition.final import Series
from ..usage.reader import utc
from ..pivots import usage as prior
from .reconcile import interval
from . import design
from .score import bounds

HERE = design.HERE
PINS = HERE/"rosters.sha256"
FINAL = HERE/"final.json"
ANCHOR="159b346da2e6e82f59f5778a0a9bbdacb559c2b026974ff8400067e67e11d363"
SERIES = Series(design,"identity","identity",ANCHOR,812,2048,"pivots","pivot",
                  17266,17196,3786112,"loss_bounds",("identity/results.json","identity/prices.json"))
NAMES = SERIES.names
PATHS = SERIES.paths
audit_totals = SERIES.audit_totals


def roster():
    return SERIES.roster(PINS)


def plans():
    return SERIES.plans(PINS)


def estimate(pairs):
    interval(pairs)
    return bounds(pairs)


def gate(write=False):
    return SERIES.gate(PINS,prior.FINAL,prior.gate,estimate,write)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--plans",action="store_true")
    mode.add_argument("--write",action="store_true")
    args=p.parse_args()
    print(record.dump(plans() if args.plans else gate(args.write)[0]))
