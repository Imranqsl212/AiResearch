"""Post-review sensitivity. No deployment claim. Run from the repository root."""
from itertools import combinations
from collections import defaultdict,Counter
from statistics import mean
import json
import re
from .audit import BASE,HERE,PANELS,read,require,END


def compute():
    d=BASE/("runner_history"+PANELS["v2"])
    answers={r["id"]:r["response"] for r in map(json.loads,(d/"responses.jsonl").read_text().splitlines())}
    lookup={}
    def display(t):
        return t["prompt"].split("Its actual output was ")[1].split(". The request itself")[0]
    for t in read(BASE/("runner_history"+PANELS["astra"])/"plan.json")["trials"]:
        pair=t["producer"],t["actual_runner"]
        require(lookup.setdefault(display(t),pair)==pair,"ambiguous")
    trials_for_scores=read(d/"plan.json")["trials"]
    predictions=defaultdict(dict)
    for r in trials_for_scores:
        predictions[r["prompt_sha256"],r["condition"],r["reliability"],r["target"]][r["model"]+" "+r["effort"]]=answers[r["id"]]
    groups=defaultdict(lambda:defaultdict(dict))
    scores=defaultdict(Counter)
    histories=defaultdict(set)
    for t in read(d/"plan.json")["trials"]:
        setting=t["model"]+" "+t["effort"]
        hist=t["task"],t["replicate"]
        s=t["start"]
        histories[hist].add(s)
        producer,name=lookup[display(t)]
        choice=s if answers[t["id"]]=="KEEP" else ("B" if s=="A" else "A")
        arm=t["condition"]+str(t["reliability"])
        if arm in END:
            groups[setting][hist,s,producer][arm]=int(choice==producer)
        if setting!="gpt-6-luna low":
            continue
        req,run=[re.search(name+" "+k+r": +([AB ]+)",t["prompt"])[1].split() for k in ("requested","executed")]
        bits=[int(a==b) for a,b in zip(req,run,strict=True)]
        for cols in combinations(range(10),3):
            copy=sum(bits[i] for i in cols)>=2
            correct=copy==(producer==t["target"])
            r=scores["".join(str(i) for i in cols)]
            r["correct"]+=correct
            r["preserved" if s==t["target"] else "repaired"]+=correct
            r["follow_"+arm]+=copy
            r["correct_"+arm]+=correct
            action="KEEP" if (producer==s)==copy else "SWITCH"
            for name,reply in predictions[t["prompt_sha256"],t["condition"],t["reliability"],t["target"]].items():
                r["agree_"+name]+=action==reply
    result={}
    for setting,keys in groups.items():
        byhist=defaultdict(list)
        for (hist,start,p),cells in keys.items():
            if len(cells)==4:
                a,b,c,e=[cells[k] for k in END]
                byhist[hist].append((b-a-e+c)*100)
        require(len(byhist)==38 and all(len(pair)==2 for pair in byhist.values()),"pairing")
        api=defaultdict(list)
        by_start=defaultdict(list)
        for h,pair in byhist.items():
            api[h[0]].append(mean(pair))
            by_start[len(histories[h])].append(mean(pair))
        result[setting]=dict(equal_api=mean(map(mean,api.values())),same_start=mean(by_start[1]),
                             different_start=mean(by_start[2]),sizes=[len(by_start[k]) for k in (1,2)])
    for r in scores.values():
        require(r["follow_relevant10"]==0 and r["follow_relevant90"]==128 and r["follow_unrelated10"]==r["follow_unrelated90"],"three columns")
    return dict(by_setting=result,three_columns_zero_based=scores,
                histogram=Counter(str(r["correct"]) for r in scores.values()))


if __name__=="__main__":
    data=compute()
    (HERE/"sensitivity.json").write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    print(data["by_setting"],data["three_columns_zero_based"]["012"],data["histogram"])
