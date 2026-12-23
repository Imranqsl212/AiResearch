"""Accept both full identifier lengths observed on the code search endpoint.

The frozen selector treats blob strings as opaque keys. The original validator
accepted only 40 hex digits. Seven records arrived with 64 and blocked export
before any project was selected. Extend validation for the original serial
functions, keeping the archived search rules byte-for-byte unchanged.
"""
import argparse
from contextlib import contextmanager
from pathlib import Path
import re
from . import select_projects as original
from .select_projects import load_roster, NAME, PLAN_ID, write_csv

SHA=re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


@contextmanager
def full_ids():
    old=original.SHA
    try:
        original.SHA=SHA
        yield
    finally:
        original.SHA=old


def roster(folder):
    with full_ids():
        return original.roster(folder)


def export(folder,out):
    with full_ids():
        original.export(folder,out)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("pages",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    export(a.pages,a.out)
