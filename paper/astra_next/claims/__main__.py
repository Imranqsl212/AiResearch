"""Replay the claim catalog without loading model answers. Print one record with --show ID."""
from argparse import ArgumentParser
import json
from pathlib import Path

from . import catalog, crosswalk
from .browser import reader
from ..record import ROOT, check
from ..consistency_edit.trace import read, same

HERE = Path(__file__).resolve().parent


def markdown(rows):
    lines = ["# From a headline to the observed records",
             "[Open the searchable offline register](index.html) to filter by claim text, evidence type, table or figure.",
             "Each entry specifies the sample, counting unit, scope and the command that checks the source. "
             "Run commands from the checkout or extracted review root. The [machine-readable catalog](ledger.json) "
             "includes a SHA-256 digest of each referenced JSON value after canonical serialization. "
             "For .json.gz records, decompress the file before following the path. "
             "The [article index](../article/index.json) links every figure and table to these entries by name.",
             "For the archived V2 study, the [earlier register](../../astra/claims.json) covers the original analyses. "
             "See the [literature comparisons](../related/README.md) for claims attributed to other authors. "
             "A record check tests arithmetic and correspondence with the archived material. "
             "It cannot establish authenticity of a provider, experimental independence or generalization.",
             "~~~sh\npython3 -B -S -m paper.astra_next.claims\n"
             "python3 -B -S -m paper.astra_next.claims --show raw_policy\n~~~"]
    for name,row in rows.items():
        links = []
        for e in row["evidence"]:
            target = (ROOT.parents[1]/e["output"]).resolve()
            path = target.relative_to(ROOT.parent).as_posix()
            links.append(f"[{path}](../../{path}) at `{e['key']}`")
        lines.extend([f"## {name}",
                     row["claim"],
                     f"**{row['sample']}** · {row['denominator']:,} {row['unit']} · {row['kind']} · {row['status']}",
                     row["scope"],"\n".join("- "+x for x in links),f"`{row['command']}`"])
    return "\n\n".join(lines)+"\n"


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--show")
    opt = p.parse_args()
    rows = catalog()
    index = read((ROOT/"article/index.json").read_bytes())
    same(crosswalk(index["order"],rows),index["claims"],"display map")
    outputs = {"index.html":reader(rows,index["order"]),
               "ledger.json":json.dumps(rows,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+"\n",
               "README.md":markdown(rows)}
    for name,s in outputs.items():
        path = HERE/name
        if opt.write:
            path.write_bytes(s.encode())
        check(path.read_bytes()==s.encode(), "claim register drift "+name)
    if opt.show is not None:
        if opt.show not in rows:
            p.error("unknown claim, choose "+" ".join(rows))
        print(json.dumps(rows[opt.show],indent=2,ensure_ascii=False))
    else:
        print(len(rows),"checked claims covering",len(index["claims"]),"article displays")


if __name__=="__main__":
    main()
