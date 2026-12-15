"""Verify complete independent draws and compare each with its exact earlier message."""
import argparse
from collections import Counter
import json

from ..interfaces import parse
from ..record import check, create, digest, finished, obj_hash
from .design import (CONTEXT, DRAWS, HERE, MASS, NAME, PROFILES, ROSTERS, TARGET, size,
                     source, upper, verify)
from .run import chronology, prefix

RESULT = HERE/"results.json"


def evaluate(k, pairs, past):
    check(len(pairs)==size(k), "incomplete sample")
    mismatches = []
    material = Counter()
    total_in = total_out = text = valid = 0
    counts_in, counts_out = [],[]
    for row,end in pairs:
        meta = row["meta"]
        i = meta["row"]
        orig, ref, _ = past[i]
        check(meta["source"]==orig["trial_id"] and row["request_sha256"]==orig["request_sha256"],
              "wrong historical assignment")
        old, new = parse(ref), parse(end)
        check(old in ("A","B"),"invalid reference")
        if old!=new:
            mismatches.append(dict(draw=row["position"],row=i,old=old,new=new))
        text += end["response"]==ref["response"]
        valid += new is not None
        material[i]+=1
        total_in += end["input_tokens"]
        total_out += end["output_tokens"]
        counts_in.append(end["input_tokens"])
        counts_out.append(end["output_tokens"])
    bound = upper(k)
    return dict(context=CONTEXT[k],n=len(pairs),valid=valid,distinct=len(material),
                histogram={str(i):v for i,v in sorted(material.items())},
                same_action=len(pairs)-len(mismatches),same_text=text,mismatch=mismatches,
                minimum_disagreement=str(MASS[k]),all_match_bound=str(bound),
                all_match_upper_decimal=round(float(bound),10),threshold=str(TARGET),
                rejects_restricted_class=(not mismatches and bound<=TARGET),
                first_utc=pairs[0][1]["started_utc"],last_utc=pairs[-1][1]["finished_utc"],
                seconds=round(sum(q["seconds"] for _,q in pairs),6),
                input_tokens=total_in, output_tokens=total_out, input_range=[min(counts_in),max(counts_in)],
                output_range=[min(counts_out),max(counts_out)])


def results():
    draw = verify()
    records = {k:finished(ROSTERS/(NAME+k))[1] for k in PROFILES}
    chronology(draw,records,True)
    return dict(draw_sha256=digest(DRAWS.read_bytes()),conditional=True,
                family_upper_decimal=round(sum(float(upper(k)) for k in PROFILES),10),
                profiles={k:evaluate(k,records[k],source(k)[1]) for k in PROFILES})


if __name__=="__main__":
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--progress",action="store_true")
    args = p.parse_args()
    if args.progress:
        states = {k:prefix(k) for k in PROFILES}
        chronology(verify(),states)
        print(dict(received={k:len(v) for k,v in states.items()},assigned={k:size(k) for k in PROFILES}))
    else:
        report = results()
        if args.write:
            create(RESULT,json.dumps(report,sort_keys=True,indent=2)+"\n")
        check(obj_hash(report)==obj_hash(json.loads(RESULT.read_bytes())), "audit score drift")
        for k,s in report["profiles"].items():
            print(k,s["same_action"],"/",s["n"],"same program, unique",s["distinct"],"valid",s["valid"],
                  "restriction rejected",s["rejects_restricted_class"])
