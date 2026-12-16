"""Translate a common set of answers two different ways. Synthetic unless --sealed."""
import argparse
from hashlib import sha256
import json

from ..caller_check import verify as reader
from ..crossed import plan, score
from ..record import check, dump
from . import independent, study


def translate(cross):
    out = {}
    for name in plan.ARMS:
        g = cross[name]
        t = g["twins"]
        item = dict(collisions=t["collisions"],twins=[t[k] for k in ("both_right","split","both_wrong")])
        for sub in ("all","conflict","agreement"):
            data = g[sub]
            item[sub] = {k:data[k] for k in ("n","invalid","keep","tie","right","unanimous","wrong_unanimous")}
            item[sub]["curve"] = [[x["min"],x["sum"],x["max"],x["subsets"]] for x in data["curve"]]
        out[name] = item
    return out


def fabricated(row):
    j = sha256(row["prompt"].encode()).digest()[0]
    letter = ("C" if j<43 else "A" if j<114 else "B")
    return dict(response=dump(dict(answer=letter)),finish="stop",input_tokens=210,output_tokens=3,seconds=0.1)


def compare(sealed):
    plans = {k:reader.frozen(k) for k in plan.KEYS}
    if sealed:
        check(study.OUT.is_file(),"missing vote file")
        trials = reader.sealed(plans)
        profiles = json.loads(study.OUT.read_bytes())["profiles"]
    else:
        trials = {k:[fabricated(r) for r in rows] for k,(_,_,rows) in plans.items()}
        profiles = {}
        for k in plan.KEYS:
            rows = plan.plan(k,audit=True)
            check([r["prompt"] for r in rows]==[r["prompt"] for r in plans[k][2]],"request equality")
            profiles[k] = study.summary([dict(score.observation(r,e),output_tokens=3,microseconds=100_000)
                                        for r,e in zip(rows,trials[k],strict=True)])
    values = 0
    for k,(_,_,rows) in plans.items():
        arm_rows = [independent.read_trial(r["prompt"]) for r in rows]
        alt = independent.recount(arm_rows,map(reader.answer,trials[k]))
        compact = translate(profiles[k])
        check(dump(alt)==dump(compact),"vote, collisions or curve mismatch")
        for arm,d in compact.items():
            for group in ("all","conflict","agreement"):
                check(len(d[group]["curve"])==8,"curve length")
                values += sum(len(i) for i in d[group]["curve"])+len(d[group])-1
            values += len(d["twins"])+len(d["collisions"])
        report = profiles[k]
        for key in ("input_tokens","output_tokens","microseconds"):
            total = sum(e[key] if key!="microseconds" else round(e["seconds"]*1_000_000) for e in trials[k])
            check(total==sum(report[arm]["all"]["cost"][key] for arm in plan.ARMS)
                  +sum(report[arm]["cost"][key] for arm in plan.BLANKS),"cost mismatch")
    check(values==738,"cross-check count")
    return values


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed",action="store_true")
    args = p.parse_args()
    print("sealed" if args.sealed else "synthetic",compare(args.sealed),"matched counts plus cost totals")
