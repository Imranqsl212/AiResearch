"""Compare trial metadata with an independent reading of every printed question."""
import argparse
from fractions import Fraction as F
import json

from ..record import check, dump, finished, frozen
from ..identity_audit.check import audit
from . import score
from .design import CELLS, HERE, ROSTERS, verify

FIELDS = {"shared_gain":"shared","distinct_gain":"distinct","interaction":"interaction"}


def matched(summary,reader):
    for k,ref in FIELDS.items():
        x = F(summary[k])*reader["denominator"]
        check(reader["differences"][ref]==[x,x],k)


def compare(group,reader):
    matched(group["effects"],reader)
    for cell in CELLS:
        ours = group["cells"][cell]
        their = reader["cells"][cell]
        check(ours["calls"]==their["physical"] and ours["weight"]==their["expanded"]
              and ours["ask"]==their["physical_ask"] and ours["hits"]==their["physical_hits"]
              and ours["cost"]==their["cost"] and ours["invalid"]==their["invalid"],cell)


def interval(pairs,reader=None):
    if reader is None:
        reader = audit((r["prompt"],e) for r,e in pairs)
    x = score.bounds(pairs)
    for cell in CELLS:
        o = x["cells"][cell]
        t = reader["cells"][cell]
        check((o["calls"],o["weight"],o["missing"],o["unknown"],o["observed"])==
              (t["physical"],t["expanded"],t["missing"],t["missing_weight"],t["cost"]),cell+" incomplete")
    for k,ref in FIELDS.items():
        check([F(v)*reader["denominator"] for v in x["bounds"][k]]==reader["differences"][ref],
              "difference bounds")


def cross(pairs,data):
    r = audit((row["prompt"],e) for row,e in pairs)
    interval(pairs,r)
    compare(data["all"]["model"],r)
    compare(data["all"]["fallback"],r["fallback"])
    for name,ref in (("first","fixed_A"),("ask","ask"),("follow","follow"),
                     ("ideal","oracle"),("use_q","tag_and_q")):
        compare(data["all"][name],r["controls"][ref])
    matched(data["owner"],r["owners"])
    for root,table in data["projects"].items():
        compare(table,r["by_project"][root])
    for q in (1,9):
        compare(data["by_q"][str(q)],r["by_q"][q])
    check(data["direction"]==r["directional"] and data["perfect_projects"]==r["solved"],"verdict")
    loo = r["leave_one_out"]
    for k,ref in FIELDS.items():
        check([F(v)*loo["denominator"] for v in data["extremes"][k]]==loo["extrema"][ref],"deletion")
    for k,e in data["edges"].items():
        other = r["edges"]["shared_tag" if k=="active" else k]
        check((e["pairs"],e["both_valid"],e["both_optimal"],e["changed_valid"])==
              (other["physical"],other["both_valid"],other["both_optimal"],other["changed"]),"edges")
    for name,key in (("model","stamp"),("fallback","fallback_stamp")):
        val = data["content"][name]
        ref = r[key]
        check((val["six"],val["twelve"],val["both"])==
              (ref["six_solved"],ref["both_solved"],ref["verdict"]),"stamp")
        for q in (1,9):
            v = val["by_q"][str(q)]
            t = ref["by_q"][q]
            check((v["actual"],v["exchanged"],v["fair"],v["passes"])==
                  (t["actual"],t["exchanged"],t["reassigned"],t["verdict"]),"tag value")
    return r["layouts"]


def controls(rows):
    def respond(m,i):
        if i%79==0:
            return dict(status="received",finish="length",response='{"answer":"ASK"}')
        return dict(status="received",finish="stop",response=dump(dict(answer=(
            score.target(m) if i%4==0 else ["A","B","ASK"][i%3]))))
    pairs = [(r,respond(r["meta"],j)) for j,r in enumerate(rows)]
    interval([(r,e if j<427 else None) for j,(r,e) in enumerate(pairs)])
    return cross(pairs,score.summarize(pairs))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sealed",action="store_true")
    live=ap.parse_args().sealed
    verify()
    for p in "gt":
        path = ROSTERS/("identity_"+p)
        if live:
            pairs = finished(path)[1]
            report = json.loads((HERE/"results.json").read_bytes())
            print(p,cross(pairs,report[p]))
        else:
            print(p,controls(frozen(path)[1]))
