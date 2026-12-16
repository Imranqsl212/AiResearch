"""Compare the letter- and metadata-based readers. Default mode plants new answers."""
from argparse import ArgumentParser
from collections import Counter
import json
from random import Random
from pathlib import Path
import subprocess
import sys

from ..record import check,dump
from . import design,score
from ..three_check import verify as reader


def leaves(node):
    if type(node) is dict:
        return sum(map(leaves,node.values()))
    if type(node) is list:
        return sum(map(leaves,node))
    return 1


def synthetic():
    totals = Counter()
    rng = Random(20261216)
    for k,items in sorted(design.plans().items()):
        view = reader.reconstruct(items)
        for condition in ("random","invalid","oscillate","first","executed","oracle","wrong"):
            chosen,counts,pairs = [],[],[]
            for i,r in enumerate(items):
                token_count = rng.randrange(300,304)
                probe = dict(input_tokens=token_count,response='{"answer":"A"}',finish="stop")
                z = score.read(r,probe)
                a = {"random":rng.choice("AB"),"invalid":rng.choice(["A","B",None]),
                     "oscillate":"AB"[i%2],"first":z.text[0],"executed":z.text[10],
                     "oracle":z.required,"wrong":score.other(z.required)}[condition]
                pairs.append((r,dict(probe,response=dump({"answer":a}))))
                chosen.append(a)
                counts.append(token_count)
            right = reader.score(view,chosen,counts)
            left = score.summarize(pairs)["counts"]
            check(left==right,"different synthetic measurements for "+k+"/"+condition)
            totals["fields"] += leaves(right)
            totals["rosters"] += 1
    return dict(totals)


def measured():
    data = json.loads(score.OUT.read_bytes())["profiles"]
    path = Path(reader.__file__).resolve()
    right = json.loads(subprocess.check_output([sys.executable,"-I","-B","-S",str(path),"--sealed"]))
    check({k:x["counts"] for k,x in data.items()}==right,"discrepancy in six-set analysis")
    return dict(fields=leaves(right),rosters=2)


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--sealed",action="store_true")
    args = p.parse_args()
    print("Sealed" if args.sealed else "Artificial",measured() if args.sealed else synthetic())
