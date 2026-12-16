"""Apply finite binary channel costs to both pairs of fixed transcripts."""
from argparse import ArgumentParser
import json
from pathlib import Path

from ..record import ROOT, check, create
from .loss import rates


PATH = Path(__file__).with_name("results.json")


def measure(rows):
    n = len(rows)
    u = sum(x["offered"] for x in rows)
    j = sum(x["offered"] and not x["distinct"]["edit"] for x in rows)
    same = sum(not x["distinct"]["edit"] for x in rows)
    p,r = [n-sum(x["outcomes"][i] for x in rows) for i in (1,2)]
    check(n==40 and u==30 and len({tuple(x["context"]) for x in rows})==n,"bad context count")
    return dict(kept=p,repaired=r,full=rates(n,n,same,p,r),tool=rates(n,u,j,p,r))


def run():
    price = json.loads((ROOT/"mailbox_control/prices.json").read_bytes())
    table = json.loads((ROOT/"mailbox_control/results.json").read_bytes())
    result = {}
    for k in "tg":
        point = measure(price[k]["rows"])
        reported = table[k]["confirmed"]["sensitivity"]["all"]
        ref = reported["one"]["unique"]
        check(point["full"]["unassisted"]==reported["successes_at_most"] and
              point["kept"]==ref["preserve"] and point["repaired"]==ref["repair"],
              "different primary table")
        result[k] = point
    return result


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    values = json.dumps(run(),sort_keys=True,indent=2)+"\n"
    if args.write:
        create(PATH,values)
    check(PATH.read_text()==values,"changed information cost")
    print(values,end="")
