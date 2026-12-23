"""Quick cross-check inside an extracted S8. Run with python3.11 -ISB verify_counts.py.

No project modules, submitted model text or other programs are executed.
This check trusts the provided task coordinates. The longer replay reconstructs
the original prompts and validates the full event chains. This script targets
the recorded edition. It does not replace the protocol's missing-data rules.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path
from math import lcm
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parent
STATS = ROOT/"Statistics"


def require(condition, name):
    if not condition:
        raise ValueError(name)


def load(path):
    return json.loads(path.read_bytes())


def replies():
    results = {}
    for batch in load(ROOT/"Inputs/jobs.json"):
        folder = ROOT/"Inputs/Runs"/batch
        mode = load(folder/"local.json")["mode"]
        for path in sorted((folder/"result/panel").glob("*.jsonl.gz")):
            model = path.name.split(".")[0]
            with gzip.open(path, "rb") as f:
                for start in f:
                    launch = json.loads(start)
                    end = json.loads(next(f))
                    require(end["start"] == sha256(start.rstrip(b"\n")).hexdigest(), "reply pointer")
                    key = mode, model, launch["i"]
                    require(key not in results and end["result"] is not None, "receipt")
                    result = end["result"]
                    try:
                        value = json.loads(result["reply"])
                    except ValueError:
                        value = None
                    results[key] = (launch["request"], result["finish"], value,
                                    len(result["reply"]), result["generated_n"])
    return results


def choice(value, mode, project, flip, panel):
    if mode == "value":
        return panel[project]["options"].index(value) if type(value) is bool else None
    if type(value) is str and value.strip() in ("A", "B"):
        return int(value.strip()=="B") ^ int(flip)
    return None


def measure():
    panel = load(STATS/"Panel/panel.json")
    runs = replies()
    gap, passes = {}, {}
    for project in panel:
        calls = load(STATS/"Receipts"/(project+".json"))["calls"]
        require(len(calls)==10 and all(c["selected"]==c["explicit"] for c in calls), "reference")
        diff = [c["selected"][0] != c["selected"][1] for c in calls]
        gap[project] = Fraction(sum(diff[2:]),8)
        passes[project] = not diff[1]
    costs = defaultdict(list)
    pairs = defaultdict(dict)
    received, bad = Counter(), Counter()
    reasoning = Counter()
    for path in sorted((STATS/"Prospective").glob("*_ledger.csv")):
        mode = path.name.split("_")[0]
        with path.open(encoding="utf8",newline="") as f:
            for x in csv.DictReader(f):
                model, project, arm = x["profile"],x["pid"],x["arm"]
                h,finish,value,characters,generated = runs.pop((mode,model,int(x["sequence"])))
                require(h==x["request"] and finish==x["finish"], "request or finish")
                file = choice(value,mode,project,x["flip"],panel)
                received[mode] += 1
                bad[mode] += int(file is None)
                require(("" if file is None else str(file)) == x["physical"], "selected file")
                require(x["state"] == ("invalid" if file is None else "valid"), "validity")
                if mode == "reason":
                    outcome = "valid" if file is not None else ("empty" if characters==0 else "malformed")
                    task = "control" if arm in ("copy","named") else "inference"
                    reasoning[task,finish,outcome]+=1
                    if finish=="length":
                        require(generated==768, "unexpected token count at limit")
                if mode not in ("main","repeat","table"):
                    continue
                if arm == "posterior":
                    key = model,project,x["flip"],x["menu"],x["obs"],x["rate"]
                    pos = mode,x["first"]
                    require(pos not in pairs[key] and file is not None, "paired answers")
                    pairs[key][pos] = file
                if mode=="main" and arm in ("hidden","stated"):
                    # The two possible requests are equally likely without informative evidence.
                    q = Fraction(1,2)
                    if arm=="stated" and x["obs"]!="2":
                        r = Fraction(int(x["rate"]),10)
                        q = 1-r if file==int(x["obs"]) else r
                    costs[arm,project,model].append(1 if file is None else q*gap[project])
    require(not runs, "unmatched generation")
    print("Returned",dict(received),"Invalid",dict(bad))
    if reasoning:
        print("Think final fields, by task and finish code",dict(sorted(reasoning.items())))
        with (STATS/"Diagnostics/format_checks.csv").open(encoding="utf8", newline="") as f:
            checks = [z for z in csv.DictReader(f) if z["mode"]=="reason"]
        require(sum(int(z["n"]) for z in checks)==sum(reasoning.values()),"reason coverage")
        require(sum(int(z["length_invalid"]) for z in checks)==
                sum(v for (_,why,kind),v in reasoning.items() if why=="length" and kind!="valid"),
                "invalid length stops")
        require(sum(int(z["invalid"]) for z in checks)==
                sum(v for (_,_,kind),v in reasoning.items() if kind=="empty"),"empty final fields")
    scores = {}
    for arm in ("hidden","stated"):
        scores[arm]=[mean(mean(costs[arm,p,m]) for m in ("gemma","olmo","rnj")) for p in sorted(panel)]
        print(arm, f"{float(100*mean(scores[arm])):.6f}%")
    differences = [a-b for a,b in zip(scores["hidden"],scores["stated"],strict=True)]
    require(len(differences)==30,"projects")
    rng=Random(20261222)
    # Scale fractions to integers before resampling so rounding cannot split ties.
    scale=lcm(*(x.denominator for x in differences))
    weights=[int(x*scale) for x in differences]
    draws=sorted(sum(rng.choice(weights) for _ in range(30)) for _ in range(10000))
    print("Hidden minus stated (pp)", float(100*mean(differences)),
          "interval", *(100*draws[i]/(scale*30) for i in (249,9749)))
    for alt in ("repeat","table"):
        events = Counter()
        for key, choices in pairs.items():
            a,b = choices["main","0"],choices["main","1"]
            if (alt,"0") not in choices:
                require((alt,"1") not in choices,"single member")
                continue
            c,d = choices[alt,"0"],choices[alt,"1"]
            events["sets"] += 1
            events["original"] += a != b
            events["alternate"] += c != d
            events["same_order_changes"] += (a!=c)+(b!=d)
            events["same_direction"] += a != b and (a,b)==(c,d)
            events["opposite"] += a != b and (a,b)==(d,c)
            if passes[key[1]] and gap[key[1]]:
                events["masked"] += a != b
                events["recurring_masked"] += a != b and (a,b)==(c,d)
        print(alt,dict(events))


if __name__=="__main__":
    measure()
