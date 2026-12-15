"""Exact agreement with a second reconstruction from the visible questions."""
import json
from fractions import Fraction as F

from ..price_audit import audit as second
from ..record import RUNS, check, finished
from .study import HERE,RULES,TYPES


def points(curve):
    out=[F(a[field]) for a in curve["segments"] for field in ("left","right_limit")]
    return out+[F(curve["at_one"])]


def sizes(block,cost):
    return [block[k] for k in ("working","faulty","regress","miss")]+[F(cost)]


def match(first,other):
    check(first["n"]==other["fallback"]["n"] and first["common_n"]==other["common"]["n"],
          "wrong common denominator")
    check(first["missing"]=={k:other["own"][k]["invalid"] for k in TYPES},"valid denominator")
    for subset in ("common","fallback"):
        a=first[subset]
        b=other[subset]
        if not b["n"]:
            check(a is None,"empty curve set")
            continue
        check(a["n"]==b["n"],"price coverage")
        curves=a["curves"]
        for name in RULES:
            check(points(curves[name])==b["curves"][name],"price endpoints "+name)
            if name in b["brier"]:
                check(F(curves[name]["Brier"])==b["brier"][name],"integrated Brier "+name)
        delta=a["raw_minus_count"]
        check(points(delta)==b["curves"]["gap"],"signed differences")
        check({k:F(v) for k,v in delta["lengths"].items()}==b["length"],"winning intervals")
        for v in TYPES:
            menu=a["menu"][v]
            table=b["equal"][v]
            check(menu["guarded_disagreement"]==table["replay_disagree"][0],"direct switch mismatch")
            ev=menu["status"]
            check([ev.get(k,0) for k in ("disagree","tied_switch","tied_keep")]==table["valid_disagree"],
                  "decisive and tied forecasts")
            check(sizes(menu["direct"],menu["loss"])==table["direct"],"direct masses")
            strict=curves[v]["segments"][5]
            check(sizes(strict,strict["left"])==table["strict"],"implied action masses")
            tie=menu["ties_switch"]
            check(sizes(tie,F(tie["miss"]+tie["regress"],20*a["n"]))==table["switch_tie"],
                  "opposite tie break")
            check(menu["direct_invalid"]==sum(s[0] for s in table["table"]),"missing deliveries")


def verify():
    check(all((RUNS/k/"seal.json").is_file() for k in second.PINS),"four seals required")
    raw=json.loads((HERE/"results.json").read_bytes())
    estimates=second.audit({k:finished(RUNS/k) for k in second.PINS})
    check(raw.keys()==estimates.keys(),"profile match")
    scored=json.loads((HERE.parent/"forecast/results.json").read_bytes())
    for profile,primary in raw.items():
        ref=estimates[profile]
        check(ref["matches"]==400 and primary["projects"].keys()==ref["projects"].keys(),"question match")
        match(primary,ref["pooled"])
        for v in TYPES:
            totals=ref["pooled"]["own"][v]
            published=scored[profile]["views"][v]["all"]
            check(totals["hundredths"]==published["losses_hundredths"]["total"] and
                  abs(float(totals["penalty"])-published["coverage_penalized"])<1e-12,
                  "standalone Brier penalty")
        for project,block in primary["projects"].items():
            match(block,ref["projects"][project])
        print(profile,ref["matches"],"matched normalized texts, six curves per sample, all price endpoints agree")


if __name__=="__main__":
    verify()
