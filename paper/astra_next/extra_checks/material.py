"""Link accepted Python deliveries to exact files. Replay additional calls from receipts."""
import argparse
import ast
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path

from ..independent import boundary
from ..independent.boundary_cases import fresh, original
from ..interfaces import parse
from ..record import ROOT, RUNS, check, digest, dump, finished, obj_hash
from ..sandbox import ReceiptBank
from ..transfer.checks import corpus, excerpt, wrapped
from ..transfer.grade import narrow

HERE = Path(__file__).resolve().parent
RAW = HERE / "material.json.gz"
REPORT = HERE / "material.json"
PINS = {
    "transfer/grades.json.gz":"eed30380a11289e98cd19cace63eb5a8e9ea84d09128ec4394e82a0dab64c9f8",
    "clarify/results.json.gz":"dbeee5b5710014e458fce09642bbcc6b6d809be9d6a86f3e19f313c10c71c288",
    "independent/boundary.json.gz":"44f1399ece2ddff9568da165ca09820d9b495e4ab202dfcca3a1ede9f730f8c4",
    "independent/boundary_cases.py":"dbff310473267ae8ec9918564e79171d218f4f4686b1b61bdcd0cf029201ca11",
    "independent/boundary.py":"24683f83f5619eb68b34bfd0f5476e6ce60405ccfc43c6f268425ee19ebb3528",
    "extra_checks/MATERIAL.md":"3a01866dfd9ec82dbfaa8caab848a5818fbcfaef1fcec0c59103ff00cc8cd6db",
}


def syntax(text, entry, omit=False):
    tree = ast.parse(text)
    fn, = (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name==entry)
    if omit and ast.get_docstring(fn, clean=False) is not None:
        del fn.body[0]
    return ast.dump(tree)


def relation(before, after, entry):
    if before == after:
        return "exact"
    if syntax(before,entry) == syntax(after,entry):
        return "same_syntax"
    if syntax(before,entry,True) == syntax(after,entry,True):
        return "docstring"
    return "other_syntax"


def inventory():
    for name, expected in PINS.items():
        check(digest((ROOT/name).read_bytes()) == expected,"changed input "+name)
    sources, ledger, counts = {}, {}, {}
    for series, name, field, size in (("transfer","grades","profiles",720),("clarify","results","models",40)):
        archive = json.loads(gzip.decompress((ROOT/series/(name+".json.gz")).read_bytes()))[field]
        check(set(archive)=={"g","t"},"wrong profile")
        for k, model in archive.items():
            wave = series+"_"+k
            scores = ([g for g in model if g["mode"]=="edit"] if series=="transfer" else model["tickets"])
            deliveries = {r["trial_id"]:(r["meta"],e) for r,e in finished(RUNS/wave)[1]
                          if r["meta"].get("mode")=="edit"}
            check(len(scores)==size==len(deliveries) and {g["trial_id"] for g in scores}==set(deliveries),
                  "wrong delivery roster")
            c = counts[wave] = Counter(assigned=size)
            for g in scores:
                trial = g["trial_id"]
                meta, end = deliveries[trial]
                uid, start, y = g["uid"], g["start"], g["joint"]
                check(trial not in ledger and meta["uid"]==uid and meta["start"]==start and g["mode"]=="edit",
                      "trial mismatch")
                row = ledger[trial] = dict(wave=wave, uid=uid, start=start, matched=y, kind=g["kind"])
                if y is None:
                    c["unmatched" if g["valid"] else "invalid"] += 1
                    continue
                case = corpus()[uid][0]
                reply = parse(end,"fence")
                source = excerpt(uid,start,reply)
                check(g["valid"] and type(y) is int and y in (0,1) and g["complete"]==y
                      and g["integration"]["passes"][y] and source and narrow(source)
                      and digest(source)==g["details"]["file"],"unrecognized passing program")
                key = digest(source)
                ref = case["files"][y]
                check((uid,y,source)==sources.setdefault(key,(uid,y,source)),"ambiguous file")
                category = relation(ref,source,case["entry"])
                how = "keep" if reply=="KEEP" else "same" if source==case["files"][start] else "change"
                check(g["kind"]==how,"delivery kind")
                row.update(file=key,relation=category)
                c.update(["accepted",category,"action_"+how])
                c["different_mode"] += y!=start
    check(len(ledger)==1520 and len(sources)==42,"file or delivery count")
    return sources,ledger,counts


def references():
    bank = ReceiptBank(boundary.RAW)
    data = {}
    for uid in corpus():
        earlier, grid = original(uid), list(fresh(uid))
        inputs = [x for x,_ in earlier]+grid
        both = boundary.execute(uid,inputs,bank)
        check(dump(both[:len(earlier)])==dump([y for x,y in earlier]),"earlier labels")
        data[uid] = (grid,both[len(earlier):])
    bank.close()
    return data


def check_grid(source,uid,y,grid,both,bank,reverse):
    entry = corpus()[uid][0]["entry"]
    program = (source.rstrip()+"\n\ndef transform(batch):\n    return ["+entry+
               "(*args, **options) for args,options in batch]\n")
    order = list(range(len(grid)))
    if reverse:
        order.reverse()
    differences, batch_events = [], []
    for i in range(0,len(order),boundary.SIZE):
        indices = order[i:i+boundary.SIZE]
        result = bank(program,[grid[j] for j in indices])
        expected = [both[j][y] for j in indices]
        if result["status"]=="ok" and dump(result["output"])==dump(expected):
            continue
        batch_events.append(dict(start=i,status=result["status"],sha256=obj_hash(result)))
        for j in indices:
            out = bank(wrapped(uid,source),grid[j])
            if out["status"]!="ok" or dump(out["output"])!=dump(both[j][y]):
                differences.append(dict(index=j,call=grid[j],expected=both[j][y],actual=out))
    return dict(checked=len(grid),batch_events=batch_events,differences=sorted(differences,key=lambda r:r["index"]))


def run(path, live=False, reverse=False):
    sources, ledger, counts = inventory()
    data = references()
    bank = ReceiptBank(path,live)
    files = {}
    uses = defaultdict(Counter)
    for row in ledger.values():
        if "file" in row:
            uses[row["file"]][row["wave"]] += 1
    for key, (uid,y,source) in sorted(sources.items()):
        ref = corpus()[uid][0]["files"][y]
        info = dict(uid=uid,matched=y,reference=digest(ref),uses=uses[key],
                    relation=relation(ref,source,corpus()[uid][0]["entry"]))
        if source!=ref:
            info.update(check_grid(source,uid,y,*data[uid],bank,reverse))
        files[key] = info
    receipts = bank.close()
    totals = dict(files=len(files),new_files=sum("checked" in r for r in files.values()),
                  grid_pairs=sum(r.get("checked",0) for r in files.values()),
                  solo_disagreements=sum(len(r.get("differences",[])) for r in files.values()),
                  batch_events=sum(len(r.get("batch_events",[])) for r in files.values()),
                  file_types=Counter(r["relation"] for r in files.values()))
    return dict(totals=totals, by_wave=counts, files=files, trials=ledger, receipts=receipts)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute",type=Path,help="New macOS sandbox receipt, requires a fresh destination")
    p.add_argument("--reverse",action="store_true",help="Reverse the input order for a separate replication")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    check(not args.reverse or args.execute and args.execute.resolve()!=RAW,"separate the replication")
    result = run(args.execute or RAW,bool(args.execute),args.reverse)
    print(dump(result["totals"]),dump(result["receipts"]))
    if args.write:
        check(not args.execute or args.execute.resolve()==RAW,"only the primary receipt")
        REPORT.write_text(dump(result)+"\n")
    reference = json.loads(REPORT.read_bytes())
    if args.execute and args.execute.resolve()!=RAW:
        for r in (reference,result):
            del r["receipts"]
    check(dump(reference)==dump(result),"delivery results differ")


if __name__=="__main__":
    main()
