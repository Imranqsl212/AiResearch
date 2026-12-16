"""Sensitivity of measured migration losses to the client mix and source description."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import json

from .archive import EDITION, check
from .produce import csv_bytes, json_bytes


def by_setting(row):
    """Order the reference settings by destination literal, then by alternative literal."""
    names = ("old","new") if int(row["base"])==0 else ("new","old")
    return tuple(tuple(int(row[z+"_"+act]) for act in ("keep","switch")) for z in names)


def identify():
    """Recognize only the special case actually supported by this panel."""
    scores = Counter()
    groups = defaultdict(dict)
    with (EDITION/"results"/"holdout.csv").open(encoding="utf-8",newline="") as fp:
        for row in csv.DictReader(fp):
            if row["kind"]!="migration":
                continue
            groups[row["project"],int(row["base"])][int(row["probe"])] = row
    frozen = json.loads((EDITION/"holdout"/"calibration.json").read_bytes())
    check(set(groups)=={(p,k) for p in frozen for k in (0,1)}, "migration frame")
    for (project,base),cases in groups.items():
        plan, = [p for p in frozen[project] if p["base"]==base and p["source"]!=base]
        outcomes = plan["observations"][plan["probe"]]
        visible = outcomes[0]!=outcomes[1]
        check(set(cases)==set(range(4)), "probe coverage")
        rules = []
        for q in (1,9):
            for produced in (base,1-base):
                slot = str(produced) if visible else "?"
                d = plan["actions"][str(q)][slot]
                rules.append((d["fixed"],d["signal"]))
        active = len({s for _,s in rules})==2
        if active:
            check(rules==[(0,1),(0,0),(0,0),(0,1)], "expected sign and constant control")
        else:
            check(len(set(rules))==1 and rules[0][0]==rules[0][1], "different fixed action")
        for row in cases.values():
            a,b = by_setting(row)
            if a==b:
                check(a[rules[0][0]]==min(a), "inferior unconditional file")
                check(not active or a[0]==a[1], "inconsistent file requirement across inputs")
                scores["invariant"] += 1
                scores["unavoidable"] += min(a)
            elif a[0]==a[1] and b[0]==b[1]:
                check(not active, "active direction contains a one-setting mismatch")
                scores["same_file_results"] += 1
                scores["default_loss"] += a[0]
                scores["alternate_loss"] += b[0]
            else:
                check(active and (a,b)==((0,1),(1,0)), "unsupported conditional comparison")
                scores["responsive"] += 1
            scores["total"] += 1
    check(scores["invariant"]+scores["same_file_results"]+scores["responsive"]==scores["total"]==56,
          "incomplete sensitivity table")
    return dict(scores)


def score(counts, alternate, flipped):
    """Exact full-panel risks. Rates are common across directions and independent."""
    a,d = Fraction(alternate),Fraction(flipped)
    check(0<=a<=1 and 0<=d<=1, "invalid prevalence or error rate")
    n = counts["total"]
    w = Fraction(counts["responsive"],n)
    residual = (counts["unavoidable"]+(1-a)*counts["default_loss"]+a*counts["alternate_loss"])/n
    error = Fraction(1,10)+Fraction(4,5)*d
    frozen_fixed = residual+w*a
    frozen_signal = residual+w*error
    best_fixed = residual+w*min(a,1-a)
    best_signal = residual+w*min(a,1-a,error,1-error)
    return dict(alternate=a,mislabel=d,channel_error=error,background=residual,
                fixed=frozen_fixed,informed=frozen_signal,gain=frozen_fixed-frozen_signal,
                best_fixed=best_fixed,best_informed=best_signal,best_gain=best_fixed-best_signal)


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    counts = identify()
    grid = [score(counts,Fraction(a,20),Fraction(d,20)) for a in range(21) for d in range(21)]
    def at(i,j):
        return {k:str(v) for k,v in grid[21*i+j].items()}
    cases = dict(balanced=at(10,0),rare=at(1,0),quarter_errors=at(10,5),
                 unknown=at(10,10),wrong=at(10,20),known=at(20,0))
    check(cases["balanced"]["gain"]=="1/10" and cases["wrong"]["informed"]=="7/20",
          "original and reversed law")
    result = dict(counts=counts,cases=cases)
    for name,raw in (("reliability.csv",csv_bytes(grid)),("reliability.json",json_bytes(result))):
        target = EDITION/"results"/name
        if args.write:
            target.write_bytes(raw)
        check(target.read_bytes()==raw, "sensitivity differs "+name)
    print("Checked",len(grid),"hypothetical mixes and source error rates on",counts["total"],"comparisons.")


if __name__ == "__main__":
    main()
