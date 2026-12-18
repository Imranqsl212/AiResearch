"""Project the archived caller panels into public context and evaluator-only outcomes.

Run from a full checkout. This is the only module that needs the main study.
"""
from argparse import ArgumentParser
from collections import Counter
import csv
import json
from pathlib import Path

from ..holdout.decision import calibrate
from paper.astra_next.record import dump
from ..supplement.callers import INPUTS

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
SIDES = ("old", "new")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def data():
    sites = json.loads((STUDY.parent / "astra_next/release_expansion/cases.json").read_bytes())
    prior = calibrate()
    require(dump(prior)+"\n"==(STUDY / "holdout/calibration.json").read_text(encoding="utf-8"),
            "calibration bytes")
    fresh = {}
    with (STUDY/"results/holdout_calls.csv").open(encoding="utf-8",newline="") as fh:
        for r in csv.DictReader(fh):
            key = (r["project"],r["variant"],int(r["probe"]),r["setting"])
            require(key not in fresh and int(r["entries"])>0, "incomplete execution record")
            fresh[key] = r["result"]
    require(len(fresh)==336, "test execution count")
    frame, hidden = [], {}
    exposure = Counter()
    for package,plans in sorted(prior.items()):
        site, = [s for s in sites if s["project"]==package]
        for base in (0,1):
            dst,ref = SIDES[base],SIDES[1-base]
            plan, = [p for p in plans if p["base"]==base and p["source"]==1-base]
            key = site["id"]+"-"+dst
            item = dict(key=key,package=package,function=site["function"],parameter=site["parameter"],
                        ref=site[ref]["version"],dst=site[dst]["version"],
                        values=[site[v]["default"] for v in (dst,ref)],
                        probes=list(INPUTS[package][:2]),projection=INPUTS[package][2],
                        results=[[obs[base],obs[1-base]] for obs in plan["observations"]],
                        loss=[plan["loss"][base],plan["loss"][1-base]])
            frame.append(item)
            # Row 0 is the reference under the destination value, row 1 under its own.
            panels = []
            for i in range(4):
                expected = [fresh[package,ref,i,z] for z in (dst,ref)]
                available = [fresh[package,v,i,"omit"] for v in (dst,dst+"_patch")]
                panels.append(dict(expected=expected,available=available))
            hidden[key] = panels
            for left,right in item["results"]:
                a,b = (k-s for k,s in item["loss"])
                exposure[left!=right,a*b<0] += 1
    require(exposure == {(True,True):8,(True,False):6,(False,True):4,(False,False):10},
            "the new design requires another audited frame")
    return frame,hidden


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    frame,hidden = data()
    for name,body in (("frame",frame),("outcomes",hidden)):
        path = HERE/(name+".json")
        raw = (json.dumps(body,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
        if args.write:
            path.write_bytes(raw)
        require(path.read_bytes()==raw, name+" differs from study")
    print(len(frame),"directions and",sum(map(len,hidden.values())),"test input-directions.")


if __name__=="__main__":
    main()
