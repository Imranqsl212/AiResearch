"""Replay unchanged grade and contrast functions on the two closed prefixes."""
from argparse import ArgumentParser
import gzip
from pathlib import Path

from ..record import check, create, dump
from ..transfer.grade import Bank
from ..wording.score import HERE, profile
from .close import verify_wording


def score(root=None):
    ledger,records,_,_ = verify_wording()
    bank = Bank(root,HERE/"executions.json.gz")
    profiles = {p:profile(p,records[p],bank) for p in "gt"}
    used = ledger["wording"]
    report = dict(status=used["status"],executions=bank.close(),profiles=profiles)
    dest = HERE/"results.json.gz"
    text = (dump(report)+"\n").encode()
    if root is not None:
        create(dest,gzip.compress(text,mtime=0))
    check(gzip.decompress(dest.read_bytes())==text,"changed wording scores")
    return profiles


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--execute-in",type=Path)
    for p,v in score(parser.parse_args().execute_in).items():
        print(p,v["usage"],v["drift"])
        for need,tab in v["results"]["all"].items():
            print(need,tab["guarded"]["focus"])
