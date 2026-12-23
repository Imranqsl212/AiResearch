"""Recompute by outcome enumeration, or check a separate CSV as inert data.

Run this separately from the reviewer kit. Nothing here verifies reviewer
independence, and a self-test is never evidence of independent validation.
"""
import argparse
from collections import defaultdict
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]/"astra_tse"
COLUMNS = ("project","destination","fixed","informed","reversed")
SIDES = ("old","new")


def require(ok, problem):
    if not ok:
        raise ValueError(problem)


def plan(frame):
    decisions = {}
    for row in frame:
        p,d = row["package"],row["key"].split("-")[-1]
        require(d in SIDES and (p,d) not in decisions,"direction")
        display = next((pair for pair in row["results"] if pair[0]!=pair[1]),row["results"][0])
        loss = row["loss"]
        def decision(weights):
            costs = [sum(w*loss[j][k] for j,w in enumerate(weights)) for k in (0,1)]
            return int(costs[1]<costs[0])
        worlds = []
        for follows in (1,9):
            group = defaultdict(lambda:[0,0])
            for request,card in product((0,1),range(10)):
                result = display[request if card<follows else 1-request]
                group[result][request]+=1
            for counts in group.values():
                actions = decision((1,1)),decision(counts),decision(counts[::-1])
                worlds.extend((z,actions) for z,count in enumerate(counts) for _ in range(count))
        require(len(worlds)==40,"uniform worlds")
        decisions[p,d] = worlds
    require(len(decisions)==14,"coverage")
    return decisions


def inventory(table, projects):
    src = {}
    for row in table:
        key = row["project"],row["variant"],int(row["probe"]),row["setting"]
        require(key not in src and int(row["entries"])>0,"missing trace or duplicate call")
        src[key] = row["result"]
    expected = set(product(projects,("old","new","old_patch","new_patch"),range(4),("omit","old","new")))
    require(set(src)==expected and len(src)==336,"incomplete caller panel")
    return src


def compare(decisions, table):
    src = inventory(table,{p for p,d in decisions})
    out = {}
    for (project,d),worlds in sorted(decisions.items()):
        r = SIDES[1-SIDES.index(d)]
        costs = [0]*3
        for request,actions in worlds:
            for i in range(4):
                expected = src[project,r,i,(d,r)[request]]
                for col,a in enumerate(actions):
                    obtained = src[project,d+("_patch" if a else ""),i,"omit"]
                    costs[col]+= obtained!=expected
        out[project,d] = tuple(F(v,4*len(worlds)) for v in costs)
    out["overall","all"] = tuple(sum(col)/len(out) for col in zip(*out.values(),strict=True))
    return out


def reference():
    decisions = plan(json.loads((ROOT/"future/frame.json").read_bytes()))
    with (ROOT/"results/holdout_calls.csv").open(encoding="utf-8",newline="") as f:
        return compare(decisions,csv.DictReader(f))


def check_return(path, truth):
    require(path.stat().st_size<32768,"unexpected submission size")
    result = {}
    with path.open(encoding="utf-8-sig",newline="") as f:
        data = csv.reader(f,strict=True)
        require(tuple(next(data,[]))==COLUMNS,"CSV header")
        for row in data:
            require(len(row)==5 and all(len(cell)<=40 for cell in row),"CSV structure")
            k = tuple(row[:2])
            require(k in truth and k not in result,"unknown or duplicate direction")
            import re
            require(all(re.fullmatch(r"(?:[01](?:\.\d+)?|\.\d+|\d+/\d+)",v) for v in row[2:]),"numeric fraction required")
            values = tuple(F(v) for v in row[2:])
            require(all(0<=v<=1 for v in values),"range")
            result[k] = values
    require(result.keys()==truth.keys(),"missing rows")
    return [(p,d,k) for (p,d),goal in truth.items()
            for k,x,y in zip(COLUMNS[2:],goal,result[p,d],strict=True) if abs(x-y)>F(1,10**6)]


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("returned_csv",type=Path,nargs="?")
    args = parser.parse_args()
    targets = reference()
    if args.returned_csv is None:
        print("Internal check only.",*map(str,targets["overall","all"]))
    else:
        differences = check_return(args.returned_csv,targets)
        print("Different cells at tolerance 0.000001:",len(differences),differences)
        raise SystemExit(int(bool(differences)))
