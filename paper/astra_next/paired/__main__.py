"""Use the independent ledger and reconciled scores. No new model or execution calls."""
from argparse import ArgumentParser
import gzip
import json
from pathlib import Path

from ..consistency_edit.trace import digest, read, require, same
from ..record import create
from .compare import compare, verify

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def report():
    hashes = {}

    def load(path):
        raw = (ROOT/path).read_bytes()
        if path.endswith(".gz"):
            raw = gzip.decompress(raw)
        hashes[path] = digest(raw)
        return [read(x) for x in raw.splitlines()] if ".jsonl" in path else read(raw)

    for p in "gt":
        require((ROOT/"runs"/("transfer_"+p)/"seal.json").is_file(),"both transfer seals required")
    load("consistency_edit/transfer.json")
    rows = load("recount_transfer/ledger.jsonl.gz")
    require(len(rows)==4320 and all(r["profile"] in ("g","t") for r in rows),"incomplete ledger")
    scores = load("transfer/results.json")["by_profile"]
    extra = load("extra_checks/transfer.json")["models"]
    latest = load("version_space/transfer.json")["profiles"]
    profiles = {}
    for p in ("g","t"):
        sub = [r for r in rows if r["profile"]==p]
        m = compare(sub,extra[p]["reclassified"],latest[p]["failures"])
        verify(m,scores[p],extra[p],latest[p])
        profiles[p] = m
    return dict(inputs=hashes,profiles=profiles)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    result = HERE/"results.json"
    args = parser.parse_args()
    value = report()
    if args.write:
        create(result,json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
    same(value,read(result.read_bytes()),"paired summaries changed")
    for p,m in value["profiles"].items():
        for view in ("masked","raw","confirmed"):
            a = m["all"]["views"][view]
            print(p,view,a["interfaces"]["edit"],"DD",a["matched"].get("DD",{}))


if __name__=="__main__":
    main()
