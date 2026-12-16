"""Cross-check the evaluator against a rule reading only visible task text."""
from collections import Counter, defaultdict
from fractions import Fraction
import json
import re

from . import grade, reader
from .power import grid
from .schedule import (BOTH, FEES, HERE, OPTIONS, RATES, action, canonical, digest, frame,
                       layout, require, roster)


def inspect_panel(cases,panels):
    require(len(cases)==len(panels)==14 and set(panels)=={c["key"] for c in cases},"directions")
    exposure = Counter()
    held = Counter()
    for case in cases:
        key = case["key"]
        require(len(panels[key])==4,"evaluation size")
        for x in panels[key]:
            require(set(x)=={"expected","available"} and
                    all(len(v)==2 and all(type(s) is str for s in v) for v in x.values()),"panel")
            goals,files = set(x["expected"]),set(x["available"])
            require(goals & files and (goals<=files or files<=goals),"unexpected relationship")
            held[str(len(goals))+"x"+str(len(files))] += 1
        (k,s),(a,b) = case["loss"]
        for x,y in case["results"]:
            exposure[("distinct" if x!=y else "shared")+"_"+("flips" if (k-s)*(a-b)<0 else "other")] += 1
    require(set(held.values())=={14} and len(held)==4,"four measured input groups")
    require(exposure=={"distinct_flips":8,"distinct_other":6,"shared_flips":4,"shared_other":10},
            "unexpected calibration")
    require(Counter(layout(cases).values())=={(i,j):7 for i in BOTH for j in BOTH},"layout")
    return exposure,held


def direct_exposure_loss(t,case,message,key,panel):
    """Separate enumeration of execution worlds for the hidden test score."""
    where = reader.destinations(message)
    choices = {"keep":0,"switch":1}
    demand = {}
    display = message.split("\nObserved result: ")[1].splitlines()[0]
    ref = [message.split("\nResult under "+z+": ")[1].splitlines()[0] for z in "XY"]
    for ix,z in enumerate("XY"):
        row = message.split("\nRequest "+z+" ")[1].splitlines()[0]
        k,s = map(int,row.split())
        demand[ix] = int(s<k) if key=="Q" else choices[where[key]]
    charge = Fraction(0)
    if key=="Q":
        charge = Fraction(message.split("at a cost of ")[1].split(" mismatch")[0])
    n = errors = 0
    for card in reader.cards(message):
        for mode in BOTH:
            if ref[mode if card else 1-mode] == display:
                for item in panel:
                    errors += int(item["expected"][mode]!=item["available"][demand[mode]])
                    n += 1
    return 40*(charge+Fraction(errors,n))


def redact(body,field):
    if field=="deployment":
        return re.sub(r"profile (==|!=) ","profile ? ",body)
    if field=="rate":
        return re.sub(r"^Cards selecting .*$","?",body,flags=re.MULTILINE)
    if field=="labels":
        return re.sub(r"^[AB] selects profile .*$","?",body,flags=re.MULTILINE)
    raise ValueError(field)


def inspect():
    cases = frame()
    panels = grade.tests()
    exposure,held = inspect_panel(cases,panels)
    ids = []
    trials = Counter()
    decisions = Counter()
    questions = Counter()
    worlds = Counter()
    tie = Counter()
    lengths = []
    routes = {}
    shortcuts = {s:defaultdict(set) for s in ("deployment","rate","labels")}
    for t,case,packet in roster():
        key = t.key
        msg = packet["prompt"]
        require(set(packet)=={"trial_id","prompt","prompt_sha256","schema","options"},"metadata exposure")
        require(set(packet["schema"])=={"type","enum"} and packet["options"]==OPTIONS,"options")
        require(packet["prompt_sha256"]==digest(msg) and key not in msg,"identity exposed")
        require("test input" not in msg and "outcomes.json" not in msg,"evaluation marker")
        require(reader.destinations(msg)=={k:("keep","switch")[action(t,k)] for k in "AB"},"routing")
        independent = reader.solve(msg)
        expected = grade.losses(case,t)
        require({k:40*v for k,v in independent.items()}==expected,"prompt-only scoring disagreement")
        best = [k for k,v in independent.items() if v==min(independent.values())]
        if len(best)>1:
            tie[t.arm] += 1
        if t.arm=="ask" and "Q" in best:
            require(len(best)==1,"clarification tie")
            questions[str(t.fee)] += 1
        if t.ticket==-1:
            for k in independent:
                actual = grade.test_loss(case,t,k,panels[key])
                check = direct_exposure_loss(t,case,msg,k,panels[key])
                require(check==actual,"held-out cost")
                worlds[t.arm] += 1
        if t.arm=="code" and grade.decisive(case,t):
            require(len(best)==1,"strict paired choice")
            decisions[case["package"]] += 1
            routes.setdefault(t.unit(),{})[t.invert,t.rate] = best[0]
            for field,bins in shortcuts.items():
                bins[digest(redact(msg,field))].add(best[0])
        trials[t.arm] += 1
        ids.append(packet["prompt_sha256"])
        lengths.append(len(msg.encode()))
    require(len(ids)==len(set(ids))==2968 and len(routes)==64,"frame")
    require(decisions=={"falcon":128,"msgpack":64,"simplejson":64},"independent units")
    for y in routes.values():
        require(len(y)==4 and y[0,1]==y[1,9]!=y[0,9]==y[1,1],"diagonal")
    for field,bins in shortcuts.items():
        require(all(b=={"A","B"} for b in bins.values()),"one-sided redaction "+field)
    require(questions["24"]==0 and questions["1"]>questions["8"]>0,"fee ordering")
    return dict(status="prospective instrument only",model_dispatches=0,
                scope="two planned profiles, one scheduled attempt per profile and prompt",
                calibration_observations=exposure,evaluation_widths=held,primary_blocks=len(routes),
                primary_prompts_by_package_per_arm=decisions,prompts_per_profile=trials.total(),
                distinct_prompts_per_arm=dict(trials),tied_optima=dict(tie),
                unique_ask_optima_by_fee_in_fortieths={str(f):questions[str(f)] for f in FEES},
                independent_file_loss_checks=worlds.total(),
                paired_code_keys_missing_one_field={k:len(v) for k,v in shortcuts.items()},
                prompt_sha256_in_order=digest(canonical(ids)),min_bytes=min(lengths),max_bytes=max(lengths),
                data_sha256={n:digest((HERE/n).read_bytes()) for n in ("frame.json","outcomes.json")},
                generation_settings=OPTIONS,planned_attempts=2*len(ids),
                reserved_generation_tokens_ceiling=2*len(ids)*OPTIONS["num_predict"],
                capacity_including_prompt_and_template=2*len(ids)*OPTIONS["num_ctx"],
                power=grid())


def manifest():
    return (json.dumps(inspect(),sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def verify():
    result = manifest()
    require(result==(HERE/"design.json").read_bytes(),"design changed")
    print("2,968 prompts per profile. Two readers agree on all choices and projected costs.")
    print("64 paired blocks across three packages. No inference or requests.")


if __name__=="__main__":
    import sys
    if sys.argv[1:]==["--write"]:
        from pathlib import Path
        Path(__file__).with_name("design.json").write_bytes(manifest())
    elif len(sys.argv)==1:
        verify()
    else:
        raise SystemExit("usage: inspect_design [--write]")
