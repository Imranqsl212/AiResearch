"""Repeat the flat-mode count with a probe at the return site. The original files stay intact."""
from argparse import ArgumentParser
from pathlib import Path
import json

from ..record import check, dump
from ..sandbox import ReceiptBank
from ..transfer.grade import narrow
from .storage import data, sources

RAW = Path(__file__).resolve().parent/"positions.json.gz"


def probe(source):
    end = "    return ret\n"
    check(source.endswith(end) and source.count(end)==1,"return site")
    return (source[:-len(end)] +
            "    return [ret, sum(len(v) for v in redundant_groups.values())]\n"
            "\ndef transform(x):\n    return redundant(x, groups=False)\n")


def run(path,live):
    bank = ReceiptBank(path,live)
    rows = json.loads(data("independent/holdout.json"))["U10"]
    summary = {}
    for name,text in zip(("installed","submitted"),sources(),strict=True):
        # Both have the study's revised default. The option is explicit here.
        submitted = name=="submitted"
        instrumented = probe(text)
        extra = text+"""
def transform(x):
    g = []
    return redundant(map(g.extend, [[], [], [], [0]]), groups=g)
"""
        check(narrow(instrumented) and narrow(extra),"unsupported file")
        entries = []
        for i,legacy,changed in [(17,6,7),(19,4,5),(21,4,5),(23,2,65)]:
            x, = rows[i]["args"]
            out = bank(instrumented,x)
            expected = [rows[i]["outputs"][1],changed if submitted else legacy]
            check(dump(out)==dump(dict(status="ok",output=expected)),"count on archived input")
            entries.append(out["output"][1])
        for n in (0,1,2,3,4,16,256,4096):
            out = bank(instrumented,[1]*n)
            result = [[],0] if n<2 else [[1], n if submitted else 2]
            check(dump(out)==dump(dict(status="ok",output=result)),"count on repetition")
        other = bank(extra,None)
        check(other==dict(status="ok",output=[[None]*(4 if submitted else 3)]),"mutable flag")
        summary[name] = dict(flat_entries=entries,mutable_result=other["output"])
    check(bank.close()["unique_file_input_pairs"]==26,"probe receipts")
    return summary


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--execute",type=Path,help="Fresh receipt file for isolated macOS execution")
    a = p.parse_args()
    print(dump(run(a.execute or RAW,bool(a.execute))))
