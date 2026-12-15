"""Add the conditional cube experiment to the verified 33-roster ledger."""
from argparse import ArgumentParser

from .. import record
from ..disposition.final import Series
from ..usage.reader import utc
from ..migration_usage import audit as prior
from . import design
from .score import bounds

HERE = design.HERE
PINS = HERE/"rosters.sha256"
FINAL = HERE/"final.json"
ANCHOR="ed272b89d122b33f0688234d184008f82fe33cc1af4ddd79d26580ab0614af3f"
SERIES = Series(design,"pivot","cube",ANCHOR,960,4096,"migrations","migrate",
                  16454,16384,3734144,"perfect_16_bounds",
                  ("pivots/results.json","pivots/runtime_effect.json","pivot_audit/results.json"))
NAMES = SERIES.names
PATHS = SERIES.paths
audit_totals = SERIES.audit_totals


def roster():
    return SERIES.roster(PINS)


def plans():
    return SERIES.plans(PINS)


def estimate(pairs):
    return bounds(pairs)


def gate(write=False):
    return SERIES.gate(PINS,prior.FINAL,prior._check,estimate,write)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--plans",action="store_true")
    mode.add_argument("--write",action="store_true")
    args=p.parse_args()
    print(record.dump(plans() if args.plans else gate(args.write)[0]))
