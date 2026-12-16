"""Recount file matches using fresh caller receipts, source digests and the original prompts."""
from collections import Counter, defaultdict
from itertools import product
import json
import re

from . import behavior, fresh, recount
from .holdout import RUN, OUT, SIDES

SERIES = ("pickrelease_t","pickrelease_m","release_t","release_m")
CONTROLS = ("likely","calibration","keep","switch","display")
CATEGORIES = ("file","setting","same","both","disjoint","partial")


def calls(logs):
    a,b,digests = {},{},{}
    for start,end in fresh.evidence(RUN/"calls.jsonl.gz"):
        task = start["task"]
        file,p = task["variant"],task["project"]
        source = logs[p][file]
        assert task["target"]==source["target"] and task["tree"]==source["tree"]
        digests[p,file] = task["target"]
        choice = task["choice"]
        key = p,file,task["probe"],choice
        assert key not in b and end["call"]["seen"]
        assert end["call"]["probe"]==key[2] and end["call"]["choice"]==choice
        b[key] = recount.canonical(end["call"]["observation"])
    for p,file in digests:
        for event in logs[p][file]["calls"]:
            assert event["seen"]
            a[p,file,event["probe"],event["choice"]] = recount.canonical(event["observation"])
    assert len(digests)==28 and len(a)==168 and len(b)==336
    return a,b,digests


def classify(matrix):
    # Counts of matching actions per possible client and matching requests per action.
    by_setting = sorted(sum(row) for row in matrix)
    by_file = sorted(sum(col) for col in zip(*matrix))
    total = sum(by_setting)
    if total==0:
        return "disjoint"
    if total==1:
        return "partial"
    if total==4:
        return "same"
    assert total==2
    if by_file==[0,2]:
        return "file"
    return "setting" if by_setting==[0,2] else "both"


def supports(raw,projects,groups):
    source = behavior.indexed("support","project","source","base","probe")
    locked = behavior.indexed("holdout","project","source","base","probe")
    sizes,completion,counter = Counter(),defaultdict(set),Counter()
    metrics = ("fixed","signal","wrong_law","literal","best_fixed","best_signal","known_mode")
    for p,ref,base,y in product(projects,SIDES,SIDES,range(4)):
        s = "local" if ref==base else "migration"
        row = source.pop((p,ref,base,str(y)))
        r = locked.pop((p,str(SIDES.index(ref)),str(SIDES.index(base)),str(y)))
        goals = [raw[p,ref,y,k] for k in (0,1)]
        observed = [raw[p,file,y,None] for file in (base,base+"_patch")]
        match = [[goal==value for value in observed] for goal in goals]
        g = classify(match)
        overlap = sum(any(values) for values in match) if goals[0]!=goals[1] else int(any(match[0]))
        properties = {k:r[k] for k in metrics}
        behavior.check(row,group=g,kind=s,overlap=overlap,reference=1+(goals[0]!=goals[1]),
                       destination=1+(observed[0]!=observed[1]),**properties)
        sizes[s,g] += 1
        completion[s,g].add(p)
        for name in metrics:
            counter[s,g,name] += int(properties[name])
    assert not source and not locked
    assert set(groups)=={"local","migration"}
    for s,section in groups.items():
        assert set(section)==set(CATEGORIES)
        for g,data in section.items():
            assert data==dict(n=sizes[s,g],units=40*sizes[s,g],packages=len(completion[s,g]),
                              loss={name:counter[s,g,name] for name in metrics})


def targets(prompt,shown,modes):
    ticket = prompt.splitlines()[-1][-1]
    if ticket!="?":
        return [SIDES.index(modes[ticket])]*10
    deck = re.search(r"Cards: ([?HF]{10})",prompt)[1]
    if deck=="?"*10:
        deck="HF"*5
    return [SIDES.index(shown) if letter=="H" else 1-SIDES.index(shown) for letter in deck]


def recompute(a,b,digests,projects,cases):
    headers = {f"Edit only the Python default for {c['parameter']} in {c['function']}{c[v]['signature']}.":
               (c,v) for c in cases.values() for v in SIDES}
    def mismatch(actions,p,ref,file,expected,n):
        return sum(actions[p,ref,i,z]!=actions[p,file,i,None] for i,z in product(range(n),expected))
    stored = behavior.indexed("projection","policy","project","mode_A","arm")
    verified = []
    for wave in SERIES:
        requests,responses,info = recount.read_wave(wave)
        assert info["received"]==600
        kind = "letter" if wave.startswith("pick") else "strict"
        for request in requests:
            text,identifier = request["prompt"],request["trial_id"]
            case,base,modes,shown,arm,_ = recount.context(text,headers)
            p = case["project"]
            if p not in projects:
                continue
            expected = targets(text,shown,modes)
            task = ("direct" if arm in ("keep","change") else
                    "masked" if arm=="mask" else "evidence")
            decoded = recount.decode(responses[identifier],modes,case["parameter"],case["function"],kind)
            alt = SIDES[1-SIDES.index(base)]
            likely = min((base,alt),key=lambda z:-expected.count(SIDES.index(z)))
            options = {wave:decoded}
            if wave==SERIES[0]:
                options.update(keep=base,switch=alt,display=shown,likely=likely,calibration=None)
            for tag,value in options.items():
                item = dict(policy=tag,project=p,case=case["id"],base=base,shown=shown,
                            mode_A=modes["A"],arm=arm,task=task,trial=identifier if tag==wave else "",
                            mass_old=expected.count(0),mass_new=expected.count(1),
                            missing=int(value==recount.INVALID))
                for scope,ref in (("local",base),("migration",alt)):
                    if tag=="calibration":
                        file = min((base,base+"_patch"),key=lambda x:mismatch(a,p,ref,x,expected,2))
                    elif value==recount.INVALID:
                        file = None
                    else:
                        file = base if value==base else base+"_patch"
                    code = int(file!=base)^SIDES.index(base)
                    item[scope+"_file"] = digests[p,file] if file else ""
                    item[scope+"_binding"] = 10-expected.count(code) if file else 10
                    item[scope] = mismatch(b,p,ref,file,expected,4) if file else 40
                saved = stored.pop((tag,p,modes["A"],arm))
                assert saved=={k:str(v) for k,v in item.items()}, (tag,p,arm,identifier)
                verified.append(item)
    assert not stored and len(verified)==630
    return verified


def verify():
    report = json.loads((OUT/"projection.json").read_bytes())
    _,cases,logs = fresh.original()
    a,b,digests = calls(logs)
    projects = {x for x,f in digests}
    supports(b,projects,report["groups"])
    decisions = recompute(a,b,digests,projects,cases)
    totals = defaultdict(Counter)
    picked = defaultdict(dict)
    for row in decisions:
        for subset in (None,row["project"]):
            val = totals[row["policy"],row["task"],subset]
            val["trials"]+=1
            for name in ("missing","local","migration","local_binding","migration_binding"):
                val[name]+=row[name]
        picked[row["policy"],row["project"],row["mode_A"]][row["arm"]] = row["migration_file"]
    assert set(report["policies"])==set(SERIES+CONTROLS)
    for policy,looks in report["policies"].items():
        cells = [picked[policy,p,a] for p,a in product(projects,SIDES)]
        assert looks["same_files"]==dict(pairs=len(cells),
            high_low=sum(bool(q["high"]) and q["high"]==q["low"] for q in cells),
            all_three=sum(bool(q["high"]) and q["high"]==q["mask"]==q["low"] for q in cells))
        for task in ("direct","evidence","masked"):
            total = totals.pop((policy,task,None))
            parts = {p:dict(totals.pop((policy,task,p))) for p in projects}
            assert looks[task]==dict(total,by_package=parts)
    assert not totals
    print("Matched 280 original responses and 350 control decisions to the measured files.")
    print("Reconstructed 112 overlap classifications, including the same-release controls.")


if __name__=="__main__":
    verify()
