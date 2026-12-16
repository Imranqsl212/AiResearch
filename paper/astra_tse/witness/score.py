"""Read recorded bytes and compare the two operands. Never import MessagePack."""
from argparse import ArgumentParser
from datetime import datetime
from itertools import product
from pathlib import Path
import re

from paper.astra_next.record import check,create,dump,obj_hash
from ..analysis.produce import csv_bytes,json_bytes
from ..replay.audit import load,pack,raw_pairs
from ..replay.plan import SIDES
from .plan import CHOICES,HERE,PROBES,ROUTES,expected,task

SAVED = HERE/"calls.jsonl.gz"
OUT = HERE.parent/"results"
OPTIONS = {None:"omit",0:"False",1:"True"}


def predicted(probe,setting):
    # Fixed array of length two, positive fixint one and a second short value.
    if probe==0:
        item = bytes([2])
    elif probe==1 or (probe==2 and not setting):
        item = bytes([0xa0+1])+b"2"
    elif probe==2:
        item = bytes([0xc4,1])+b"2"
    else:
        raise ValueError("probe")
    return (bytes([0x90+2,1])+item).hex()


def validate(design,rows,pairs):
    check(0 < len(pairs) <= len(rows) == 72, "attempts")
    link = obj_hash(design)
    past = None
    details = []
    for i,(a,b) in enumerate(pairs):
        row = rows[i]
        check(set(a)=={"task","previous","request","utc"} and dump(a["task"])==dump(row)
              and a["previous"]==link and a["request"]==obj_hash(task(row)), "task or predecessor")
        start = datetime.fromisoformat(a["utc"])
        check(start.utcoffset().total_seconds()==0 and (past is None or start>=past),"start time")
        if b is None:
            check(i==len(pairs)-1,"unresolved start")
            break
        check(set(b)=={"start","utc","usage","call"} and b["start"]==obj_hash(a), "receipt")
        past = datetime.fromisoformat(b["utc"])
        check(past.utcoffset().total_seconds()==0 and past>=start,"terminal time")
        use = b["usage"]
        check(set(use)=={"cpu","wall","peak_kib"} and use["wall"]>0 and use["cpu"]>=0
              and 0<use["peak_kib"]<128*1024,"resource reading")
        reply = b["call"]
        check(set(reply)=={"probe","choice","route","seen","observation","python_packer"} and
              all(dump(row[k])==dump(reply[k]) for k in ("probe","choice","route")), "wrong operand")
        choice,probe,route = row["choice"],row["probe"],row["route"]
        installed = bool(SIDES.index(row["side"]) ^ row["edit"])
        actual = installed if choice is None else bool(choice)
        seen,obs = reply["seen"],reply["observation"]
        check(isinstance(seen,list) and isinstance(obs,list) and len(obs) in (2,3)
              and type(reply["python_packer"]) is bool,"malformed observation")
        check((obs[0]=="ok" and len(obs)==3 and re.fullmatch(r"(?:[0-9a-f]{2})*",obs[2])) or
              (obs[0]=="error" and len(obs)==2 and isinstance(obs[1],str)), "malformed result")
        valid = (reply["python_packer"] and seen==[[route,"bool",str(actual)]]
                 and obs[:2]==["ok","bytes"])
        want = predicted(probe,actual)
        raw = obs[2] if valid else None
        details.append(dict(position=i+1,release=row["side"],edit=row["edit"],default=str(installed),
                            input=PROBES[probe],argument=OPTIONS[choice],operand=route,
                            trace=seen,python_packer=reply["python_packer"],kind=obs[1],usable=valid,
                            observed=raw,expected=want,agrees=(raw==want if valid else None)))
        link = obj_hash(b)
    return details,link


def compare(details):
    values = {(r["release"],r["edit"],r["input"],r["operand"],r["argument"]): r["observed"]
              for r in details}
    check(len(values)==len(details),"duplicate buffer address")
    comparisons = []
    for release,x,a,b in product(SIDES,PROBES,OPTIONS.values(),OPTIONS.values()):
        results = []
        for edit in (False,True):
            left = values.get((release,edit,x,ROUTES[0],a))
            right = values.get((release,edit,x,ROUTES[1],b))
            results.append(left==right if None not in (left,right) else None)
        orig,edited = results
        comparisons.append(dict(release=release,input=x,buffer=a,packb=b,
                                original_pass=orig,edited_pass=edited,
                                detects=orig!=edited if None not in results else None))
    check(len(comparisons)==54,"comparison count")
    return comparisons


def score(design,rows,pairs):
    details,link = validate(design,rows,pairs)
    comparisons = compare(details)
    usable = sum(r["usable"] for r in details)
    counts = dict(plan=obj_hash(design),last=link,planned=len(rows),started=len(pairs),
                  unresolved=len(pairs)-len(details),received=len(details),usable=usable,
                  format_disagreements=[r["position"] for r in details if r["agrees"] is False],
                  unavailable=[r["position"] for r in details if not r["usable"]])
    cells = {}
    for a,b in product(OPTIONS.values(),repeat=2):
        subset = [r for r in comparisons if r["buffer"]==a and r["packb"]==b]
        check(len(subset)==6,"releases by inputs")
        cells[a+"-"+b] = dict(comparable=sum(r["detects"] is not None for r in subset),
                              original_pass=sum(r["original_pass"] is True for r in subset),
                              edited_pass=sum(r["edited_pass"] is True for r in subset),
                              detections=sorted(r["release"]+"/"+r["input"] for r in subset if r["detects"]))
    counts["comparisons"] = cells
    return counts,details,comparisons


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--folder",type=Path,help="compare separately collected receipts")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--seal",action="store_true",help="create one complete archived ledger")
    mode.add_argument("--write",action="store_true",help="rebuild tables from the saved ledger")
    args = parser.parse_args()
    design,rows = expected()
    if args.folder:
        check(not args.write,"use the saved ledger for tables")
        replies = raw_pairs(args.folder,rows)
    else:
        check(not args.seal,"supply a fresh ledger to seal")
        replies = load(SAVED)
    summary,raw,matrix = score(design,rows,replies)
    print({k:v for k,v in summary.items() if k!="comparisons"})
    if args.seal:
        check(summary["received"]==72,"incomplete operands, retain partial ledger")
        create(SAVED,pack(replies))
    elif args.folder:
        _,base,old = score(design,rows,load(SAVED))
        check(raw==base and matrix==old,"separate repeat differs")
        print("Same typed entries, bytes and comparisons on the separate repeat.")
    else:
        for name,data in (("buffer.json",json_bytes(summary)),("buffer.csv",csv_bytes(raw)),
                          ("buffer_checks.csv",csv_bytes(matrix))):
            if args.write:
                (OUT/name).write_bytes(data)
            check((OUT/name).read_bytes()==data,"changed buffer results "+name)


if __name__=="__main__":
    main()
