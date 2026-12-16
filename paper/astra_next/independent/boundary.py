"""Compare the historical rules to new batches of original, hash-pinned Python functions."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ..record import check,digest,dump
from ..sandbox import ReceiptBank
from ..transfer.checks import corpus
from .boundary_cases import fresh,original
from .extended import predict
from .properties import same

DIR = Path(__file__).resolve().parent
RAW = DIR/"boundary.json.gz"
SUMMARY = DIR/"boundaries.json"
SIZE = 120


def execute(uid,requests,bank):
    case = corpus()[uid][0]
    columns = []
    for source in case["files"]:
        program = (source.rstrip()+"\n\ndef transform(batch):\n    return ["+case["entry"]+
                   "(*args, **options) for args,options in batch]\n")
        values = []
        for start in range(0,len(requests),SIZE):
            batch = requests[start:start+SIZE]
            row = bank(program,batch)
            check(row["status"]=="ok" and len(row["output"])==len(batch),f"{uid} batch {start} "+str(row)[:72])
            values.extend(row["output"])
        columns.append(values)
    return list(map(list,zip(*columns,strict=True)))


def run(path,live):
    check(digest((DIR/"properties.py").read_bytes())=="fc805de132426f5b0aaec727c6a165a7845257dcee6435c3c7475ff875c6899f",
          "wrong original properties")
    bank = ReceiptBank(path,live)
    tables = {}
    for uid in corpus():
        known = original(uid)
        grid = list(fresh(uid))
        items = [x for x,y in known]+grid
        reference = execute(uid,items,bank)
        check(dump(reference[:len(known)])==dump([y for x,y in known]),"existing label mismatch "+uid)
        parts = {"existing":Counter(),"grid":Counter()}
        mismatch = []
        for i,(x,y) in enumerate(zip(items,reference,strict=True)):
            phase = "existing" if i<len(known) else "grid"
            row = parts[phase]
            row["pairs"] += 1
            for use,name in enumerate(("original","separate")):
                try:
                    result = predict(uid,x,bool(use))
                except ValueError as err:
                    row[name+"_refused"] += 1
                    mismatch.append(dict(set=phase,call=x,expected=y,rule=name,refusal=str(err)))
                else:
                    if dump(result)!=dump(y):
                        row[name+"_mismatch"] += 1
                        row[name+"_values"] += int(not same(result,y))
                        mismatch.append(dict(set=phase,call=x,expected=y,rule=name,prediction=result))
        tables[uid] = dict(parts,exceptions=mismatch)
    batch = bank.close()
    totals = {k:sum((v[k] for v in tables.values()),Counter()) for k in ("existing","grid")}
    check(totals["existing"]["pairs"]==646 and totals["grid"]["pairs"]==12953,"input support")
    return {"cases":tables,"totals":totals,"batches":batch}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute",type=Path,help="Collect batches in a new archive using the macOS evaluator")
    p.add_argument("--write",action="store_true",help="Summarize archived results")
    args = p.parse_args()
    if args.write:
        check(not args.execute or args.execute.resolve()==RAW,"write only from official records")
    data = run(args.execute or RAW,bool(args.execute))
    if args.write:
        SUMMARY.write_text(json.dumps(data,sort_keys=True,indent=2)+"\n")
    print(dump(data["totals"]),dump(data["batches"]))
    check(dump(data)==dump(json.loads(SUMMARY.read_bytes())),"result drift")


if __name__=="__main__":
    main()
