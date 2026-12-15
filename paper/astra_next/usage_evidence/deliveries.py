"""Which known releases fit the recorded client calls? Fixed descriptive follow-up."""
import argparse
from collections import Counter
import json

from .. import sandbox
from ..interfaces import parse
from ..record import RUNS,check,create,digest,dump,finished
from ..transfer.checks import checks,corpus,excerpt,wrapped,outcome
from ..transfer.grade import Bank,narrow,score_all
from .releases import CASES,HERE,interpret

ADDED = CASES[2:]
LABELS = ("2.5.3","2.6.4","2.8.0","2.8.1")


def agreement(text,r):
    return {k for k,v in enumerate(LABELS) if r["status"]=="ok" and r["output"]==interpret(text,k)}


def compare(source,bank,extra,allow):
    program = wrapped("U01",source)
    initial = set(range(4))
    old = []
    for _,x,_ in checks("U01"):
        (s,),kw = x
        check(not kw and s not in ADDED,"overlapping inputs")
        initial &= agreement(s,bank(program,x))
        old.append(s)
    check(len(set(old))==37 and initial in ({0},{1,3},{2},set()),"client release options")
    final = None
    if initial and allow:
        check(narrow(source),"scope")
        final = initial.copy()
        for x in ADDED:
            final &= agreement(x,extra(program,[[x],{}]))
        check(len(final)<=1,"indistinct contracts")
    names = lambda values:[LABELS[k] for k in sorted(values)]
    return dict(original=names(initial),all43=names(final) if final is not None else None)


def audit(k,grades,first,extra):
    ids = {g["trial_id"]:g for g in grades if g["uid"]=="U01" and g["mode"]=="edit"}
    check(len(ids)==72,"file assignments")
    rows = []
    for r,e in finished(RUNS/("transfer_"+k))[1]:
        if r["trial_id"] not in ids:
            continue
        g = ids.pop(r["trial_id"])
        row = dict(trial=g["trial_id"],view=g["view"],kind=g["kind"],joint=g["joint"])
        if g["valid"]:
            src = excerpt("U01",g["start"],parse(e,"fence"))
            check(digest(src)==g["details"]["file"],"file identity")
            check(outcome("U01",src,first)==g["details"],"different receipts")
            review = compare(src,first,extra,g["integration"]["status"]=="ok")
            check([y for y,s in enumerate(LABELS[:2]) if s in review["original"]]==
                  ([] if g["complete"] is None else [g["complete"]]),"reference grade")
            row.update(file=digest(src),**review)
        rows.append(row)
    check(len(rows)==72 and not ids,"assignments")

    def summary(items):
        counts = Counter()
        for row in items:
            counts["rows"] += 1
            if "original" not in row:
                counts["invalid"] += 1
                continue
            counts["client_"+("+".join(row["original"]) or "none")] += 1
            if row["all43"] is not None:
                counts["extended_"+("+".join(row["all43"]) or "none")] += 1
            elif row["original"]:
                counts["not_integrated"] += 1
        return dict(counts)
    return dict(all=summary(rows),changed=summary([r for r in rows if r["kind"]=="change"]),
                distinct_changed=len({r["file"] for r in rows if r["kind"]=="change"}),records=rows)


def evaluate(live=False):
    grades = score_all()["profiles"]
    first = Bank()
    extra = sandbox.ReceiptBank(HERE/"additional.json.gz",live)
    check(len(ADDED)==len(set(ADDED))==6,"new names")
    for k,s in enumerate(corpus()["U01"][0]["files"]):
        control = compare(s,first,extra,True)
        check(control["all43"]==[LABELS[k]],"older source controls")
    data = {k:audit(k,g,first,extra) for k,g in grades.items()}
    return dict(execution=extra.close(),profiles=data)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute-isolated",action="store_true")
    args = p.parse_args()
    target = HERE/"deliveries.json"
    check(not args.execute_isolated or not target.exists(),"previous summary")
    result = evaluate(args.execute_isolated)
    if args.execute_isolated:
        create(target,json.dumps(result,sort_keys=True,indent=2)+"\n")
    check(result==json.loads(target.read_bytes()),"file summary")
    for k,g in result["profiles"].items():
        print(k,g["changed"])
