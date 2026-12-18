"""Relate the measured caller comparisons to the actual files selected by earlier replies."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from itertools import product
import json

from .archive import EDITION, SOURCE, SIDS, COMPLETE, check
from .produce import csv_bytes, json_bytes

OUT = EDITION/"results"
SCOPES = ("local","migration")
GROUPS = ("same","file","setting","both","partial","disjoint")
CONTROLS = ("keep","switch","display","likely","calibration")
TASKS = {"high":"evidence","low":"evidence","keep":"direct","change":"direct","mask":"masked"}
RULES = ("fixed","signal","wrong_law","literal","best_fixed","best_signal","known_mode")


def contents(name):
    with (OUT/(name+".csv")).open(encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))


def category(ref,dest):
    common = ref & dest
    if not common:
        return "disjoint"
    if len(common)<min(len(ref),len(dest)):
        return "partial"
    return GROUPS[2*(len(ref)-1)+len(dest)-1]


def summarize_support(rows):
    def scope(data):
        out = {}
        for group in GROUPS:
            items = [row for row in data if row["group"]==group]
            out[group] = dict(n=len(items),units=40*len(items),packages=len({x["project"] for x in items}),
                              loss={k:sum(row[k] for row in items) for k in RULES})
        return out
    return {kind:scope([r for r in rows if r["kind"]==kind]) for kind in SCOPES}


def support():
    database = {}
    for row in contents("holdout_calls"):
        key = row["project"],row["variant"],row["probe"],row["setting"]
        check(key not in database and int(row["entries"])>0,"unusable trace")
        database[key] = row["result"]
    check(len(database)==336,"test input panel")
    entries = []
    by_trial = defaultdict(dict)
    for row in contents("holdout"):
        p,kind,y = (row[k] for k in ("project","kind","probe"))
        ref,dest = SIDS[int(row["source"])],SIDS[int(row["base"])]
        check(kind==("local" if ref==dest else "migration") and int(row["denominator"])==40,"scope")
        goals = [database[p,ref,y,z] for z in SIDS]
        files = [database[p,dest+suffix,y,"omit"] for suffix in ("","_patch")]
        same = set(files) & set(goals)
        group = category(set(goals),set(files))
        scores = {k:int(row[k]) for k in RULES}
        for i,z in enumerate(SIDS):
            for j,a in enumerate(("keep","switch")):
                check(int(row[z+"_"+a])==int(goals[i]!=files[j]),"ledger mismatch")
        entries.append(dict(project=p,kind=kind,source=ref,base=dest,probe=y,reference=len(set(goals)),
                       destination=len(set(files)),overlap=len(same),group=group,**scores))
        cell = by_trial[p,kind,dest]
        check(y not in cell,"repeated input")
        cell[y] = (goals,files)
    check(len(entries)==112 and all(set(v)==set("0123") for v in by_trial.values()),"input counts")
    return entries,by_trial


def count_loss(choices,requested,selected):
    if selected is None:
        return 40
    return sum(m for goals,options in choices.values() for z,m in enumerate(requested)
               if options[selected]!=goals[z])


def choice(policy,action,base,shown,weight,calibration):
    if policy not in CONTROLS:
        return action
    if policy in ("keep","switch"):
        return int(policy=="switch")
    if policy=="display":
        return shown^base
    if policy=="likely":
        return base^weight.index(max(weight)) if weight[0]!=weight[1] else 0
    costs = [sum(m*calibration[z][file] for z,m in enumerate(weight)) for file in (0,1)]
    return int(costs[1]<costs[0])


def project(lookup):
    plans = json.loads((EDITION/"holdout/calibration.json").read_bytes())
    receivers = json.loads((SOURCE/"source_patch/receipts.json").read_bytes())
    cases = {c["project"]:c for c in json.loads((SOURCE/"release_expansion/cases.json").read_bytes())[:60]}
    old = json.loads((SOURCE/"runtime_pairs/calls.json").read_bytes())["records"]
    seen = set()
    output = []
    for r in contents("pairs"):
        wave,p = r["series"],r["project"]
        if wave not in COMPLETE or p not in plans:
            continue
        check(r["scoring"]=="primary" and r["case"]==cases[p]["id"],"wrong series")
        dest = r["installed"]
        plan = {SCOPES[b["source"]!=b["base"]]:b["loss"] for b in plans[p] if SIDS[b["base"]]==dest}
        check(set(plan)==set(SCOPES),"calibration missing")
        base,shown = (SIDS.index(x) for x in (dest,r["shown"]))
        hashes = [receivers[p][dest][name+"_sha256"] for name in ("keep","patched")]
        check(hashes==[old[p][dest+s]["target"] for s in ("","_patch")],"different files")
        for field in ("left","right","masked"):
            label = r[field+"_id"]
            if not label:
                check(field=="masked" and r["task"]=="direct","missing assignment")
                continue
            arm = r[field+"_arm"]
            target = r[field+"_target"]
            if arm=="mask":
                check(target=="tie","masked target")
                mass = [5,5]
            else:
                favored = SIDS.index(target)
                best = 10 if TASKS[arm]=="direct" else 9
                check(favored==dict(keep=base,change=1-base,high=shown,low=1-shown)[arm],"target")
                mass = [best if z==favored else 10-best for z in range(2)]
            answer = r[field+"_binding"]
            selected = base^SIDS.index(answer) if answer!="invalid" else None
            # Controls are repeated conceptually on each menu, using the first roster as a key.
            eligible = (wave,*CONTROLS) if wave==COMPLETE[0] else (wave,)
            for policy in eligible:
                key = policy,p,r["mode_A"],arm
                check(key not in seen,"duplicate cell")
                seen.add(key)
                row = dict(policy=policy,project=p,case=r["case"],base=dest,shown=r["shown"],
                           mode_A=r["mode_A"],arm=arm,task=TASKS[arm],trial=label if policy==wave else "",
                           mass_old=mass[0],mass_new=mass[1])
                for scope in SCOPES:
                    a = choice(policy,selected,base,shown,mass,plan[scope])
                    storage = "" if a is None else hashes[a]
                    row[scope+"_file"] = storage
                    row[scope] = count_loss(lookup[p,scope,dest],mass,a)
                    row[scope+"_binding"] = 10 if a is None else 10-mass[base^a]
                row["missing"] = selected is None and policy==wave
                output.append(row)
    check(len(seen)==(len(COMPLETE)+len(CONTROLS))*7*10,"projected decisions")
    return output


def summarize_projection(rows):
    def group(items):
        def totals(part):
            return dict(trials=len(part),missing=sum(x["missing"] for x in part),
                        **{k:sum(x[k] for x in part) for name in SCOPES for k in (name,name+"_binding")})
        tasks = {}
        for task in ("direct","evidence","masked"):
            subset = [x for x in items if x["task"]==task]
            check(len(subset)==(14 if task=="masked" else 28),"denominator")
            tasks[task] = totals(subset)
            parts = {p:totals([x for x in subset if x["project"]==p]) for p in sorted({x["project"] for x in items})}
            tasks[task]["by_package"] = parts
        evidence = {(r["project"],r["mode_A"],r["arm"]):r["migration_file"]
                    for r in items if r["task"]!="direct"}
        pairs = list(product(sorted({x["project"] for x in items}),SIDS))
        codes = [[evidence[p,a,t] for t in ("high","low","mask")] for p,a in pairs]
        tasks["same_files"] = dict(pairs=len(pairs),high_low=sum(x==y and bool(x) for x,y,z in codes),
                                   all_three=sum(x==y==z and bool(x) for x,y,z in codes))
        return tasks
    return {k:group([r for r in rows if r["policy"]==k]) for k in (*COMPLETE,*CONTROLS)}


def compute():
    grid,lookup = support()
    rows = project(lookup)
    result = {"groups":summarize_support(grid),"policies":summarize_projection(rows)}
    return result,rows,grid


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    result,rows,grid = compute()
    for name,raw in (("projection.json",json_bytes(result)),("projection.csv",csv_bytes(rows)),
                     ("support.csv",csv_bytes(grid))):
        path = OUT/name
        if args.write:
            path.write_bytes(raw)
        check(path.read_bytes()==raw,name)
    print(len(grid),"caller comparisons,",len(rows),"original and control choices.")
    print("Migration comparisons",{k:s["n"] for k,s in result["groups"]["migration"].items()})


if __name__=="__main__":
    main()
