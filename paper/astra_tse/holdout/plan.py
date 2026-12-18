"""Fix new addresses and calibration decisions independently of the caller test responses."""
from argparse import ArgumentParser
from itertools import product
from pathlib import Path

from paper.astra_next.record import check, create, digest, dump, obj_hash
from ..replay import plan as earlier
from .decision import PROJECTS, calibrate

HERE = Path(__file__).resolve().parent
DESIGN = HERE/"design.json"
BOOK = HERE/"calibration.json"
DEPENDENCIES = ("protocol.md","one_call.py","decision.py","plan.py","collect.py","score.py","audit.py",
                "../replay/audit.py")
PROBES = tuple(range(4))


def prepare():
    prior, roster = earlier.expected()
    old = {(r["project"],r["side"],r["edit"]):r for r in roster if r["slot"]==0}
    rows = []
    # Advance the input index only after covering all packages in that round.
    for y,p,s,e in product(PROBES,PROJECTS,earlier.SIDES,(False,True)):
        r = old[p,s,e]
        source = {k:r[k] for k in ("case","project","side","edit","variant","tree","target")}
        for opt in (None,0,1):
            rows.append(dict(**source,probe=y,choice=opt,position=len(rows)+1))
    check(len(rows)==336 and len({r["tree"] for r in rows})==28,"scope")
    decisions = calibrate()
    design = dict(previous=obj_hash(prior),calls=len(rows),schedule_sha256=obj_hash(rows),
                  python=prior["python"],calibration_sha256=obj_hash(decisions),
                  inputs={k:digest((HERE/k).read_bytes()) for k in DEPENDENCIES})
    return design,decisions,rows


def expected():
    info,choices,rows = prepare()
    for path,data in ((DESIGN,info),(BOOK,choices)):
        check(path.read_bytes()==(dump(data)+"\n").encode(),"caller study drift "+path.name)
    return info,choices,rows


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--freeze",action="store_true",help="write the two files once before execution")
    if parser.parse_args().freeze:
        check(not DESIGN.exists() and not BOOK.exists(),"a locked plan already exists")
        design,actions,_ = prepare()
        create(BOOK,dump(actions)+"\n")
        create(DESIGN,dump(design)+"\n")
    config,actions,schedule = expected()
    print(len(schedule),"addresses and",sum(map(len,actions.values())),"calibration tables",obj_hash(config))


if __name__=="__main__":
    main()
