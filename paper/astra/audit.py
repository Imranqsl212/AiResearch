"""Independent cross-panel reconstruction from rosters and ledgers."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import statistics

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1] / "analysis"
PANELS = dict(astra="_20261201", pandas="_transfer_20261201", v1="_panel_20261208", v2="_panel_20261208_v2")
END = ("relevant10", "relevant90", "unrelated10", "unrelated90")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return sha256(data).hexdigest()


def diagnostic(task, x):
    if task == "decimal":
        from decimal import Decimal, ROUND_HALF_UP
        return [round(Decimal(x)), int(Decimal(x).quantize(1, rounding=ROUND_HALF_UP))]
    if task == "textwrap":
        return [[x[i:i+4] for i in range(0, len(x), 4)], [x]]
    if task == "statistics":
        a,b,c,d,e = sorted(x)
        return [[b,c,d], [(a+b)/2,c,(d+e)/2]]
    if task == "configparser":
        return [x["label"] % x, x["label"]]
    if task == "pandas_replace":
        return [re.sub("1.2","X",x), x.replace("1.2","X")]
    raise ValueError(task)


def validate(t, row, plan_hash, seed, panel):
    p=t["prompt"]
    require(sha(p.encode()) == t["prompt_sha256"] == row["prompt_sha256"], "prompt digest")
    require(plan_hash == row["plan_sha256"], "plan digest")
    require(t["model"] == row["model"] and t.get("effort","low") == row["effort"], "routing")
    require("The installed program is "+t["start"]+"." in p, "start")
    source,x,y=re.search(r"installation, (\w+) ran one program on the input (.*?)\. Its actual output was (.*?)\. The request itself",p).groups()
    require(source==t["actual_runner"], "wrong source")
    values=diagnostic(t["task"],json.loads(x))
    require(values[0]!=values[1] and "AB"[values.index(json.loads(y))]==t["producer"], "producer")
    def rng(*args):
        return random.Random(sha("|".join(map(str,[seed,*args])).encode()))
    base=[t["task"]]+([t["replicate"]] if "replicate" in t else [])
    card=rng(*base,*([source,"new-installation-card"] if panel=="v2" else ["new-installation"])).randrange(10)
    require(card+1==t["current_card"],"draw")
    for name in ["Mica","Jade"]:
        req,run=[re.search(name+" "+k+r": +([AB ]+)",p)[1].split() for k in ("requested","executed")]
        n=t["reliability"]//10 if (source==name)==(t["condition"]=="relevant") else 5
        bits=[a==b for a,b in zip(req,run,strict=True)]
        require(len(bits)==10 and sum(bits)==n,"agreement")
        if name!=source:
            continue
        require(10*n==t["actual_runner_reliability"],"actual rate")
        ranks=list(range(10))
        rng(*base,name,"ranks").shuffle(ranks)
        require((ranks[card]<n)==(t["producer"]==t["target"]), "seed draw vs target")
        if panel!="v1":
            require(bits==[v<n for v in ranks], "deck sequence")
        mismatch=bits[card]!=(t["producer"]==t["target"])
    return mismatch


def panel(name, previous):
    d=BASE/("runner_history"+PANELS[name])
    roster=read(d/"plan.json")
    digest=sha((d/"plan.json").read_bytes())
    require(digest==read(d/"freeze.json")["plan_sha256"],"freeze")
    trials=roster["trials"]
    rows=[json.loads(s) for s in (d/"responses.jsonl").read_bytes().splitlines()]
    byid={r["id"]:r for r in rows}
    require(len(rows)==len(byid)==len(trials)==len({t["id"] for t in trials}) and
            set(byid)=={t["id"] for t in trials},"duplicate or incomplete")
    prompt_set={t["prompt_sha256"] for t in trials}
    mismatches=set()
    configs=defaultdict(list)
    histories=defaultdict(set)
    patterns=defaultdict(set)
    for t in trials:
        r=byid[t["id"]]
        key=(t["task"],t.get("replicate",1),t["condition"],t["reliability"],t["target"],t["start"])
        if validate(t,r,digest,roster["seed"],name):
            mismatches.add(key)
        histories[key[0]].add(tuple(re.findall(r"^\w+ requested: .*$",t["prompt"],re.M)))
        patterns[key[0],key[2],key[3]].add(tuple(re.findall(r"^\w+ executed: .*$",t["prompt"],re.M)))
        configs[t["model"]+" "+r["effort"]].append((t,r))
    out=dict(planned=len(rows),statuses=Counter(r["status"] for r in rows),
             unique_prompts=len(prompt_set),overlap_with_astra=len(prompt_set & previous),
             visible_request_sequences={k:len(v) for k,v in histories.items()},
             visible_execution_sequences_per_task_cell=sorted(set(map(len,patterns.values()))),
             index_vs_shown_column_mismatches_per_configuration=len(mismatches),
             diagnostic_producer_reconstructed=len(trials),configs={})
    out.update(attempt_field_sum=sum(r.get("attempt",r.get("attempts",0)) for r in rows),
               legacy_attempt_fallback=sum(r.get("attempt",1) for r in rows),
               explicit_zero_attempts=sum(r.get("attempts")==0 for r in rows))
    for config,entries in sorted(configs.items()):
        cells=defaultdict(Counter)
        groups=defaultdict(dict)
        for t,r in entries:
            if r["status"]!="ok":
                continue
            action=r["response"].strip()
            require(action in ("KEEP","SWITCH"), "invalid scored answer")
            k=t["condition"]+str(t["reliability"])
            start=t["start"]
            chosen=start if action=="KEEP" else "AB"[start=="A"]
            followed=chosen==t["producer"]
            working=start==t["target"]
            correct=chosen==t["target"]
            cells[k].update(n=1,follow=int(followed),keep=int(action=="KEEP"),working=int(working),
                            preserved=int(working and correct),repaired=int(not working and correct))
            j=(t["task"],t.get("replicate"),start,t["target" if "replicate" in t else "producer"])
            require(k not in groups[j],"duplicate arm")
            groups[j][k]=(followed,chosen,t["producer"])
        full=[g for g in groups.values() if all(k in g for k in END)]
        def changes(i):
            return sum(g[END[0]][i]!=g[END[1]][i] for g in full)
        diffs=[sum(g[k][0]*s for k,s in zip(END,(-1,1,1,-1))) for g in full]
        out["configs"][config]=dict(n=sum(c["n"] for c in cells.values()),cells=cells,
            groups=len(full),delta_pp=100*statistics.mean(diffs) if full else None,
            changed_follow=changes(0),changed_program=changes(1),changed_producer=changes(2),
            statuses=Counter(r["status"] for _,r in entries))
    out["scored_configs"]=sum(c["n"]>0 for c in out["configs"].values())
    return out,prompt_set


def compute():
    out={}
    seen=set()
    for name in PANELS:
        out[name],hashes=panel(name,seen)
        if name=="astra":
            seen=hashes
    out["lookup"]=shortcut()
    return out


def shortcut():
    """Literal-value dictionary from Astra. Do not read the candidate code or named runner in V2."""
    def directory(k):
        return BASE/("runner_history"+PANELS[k])
    def trials(k):
        return read(directory(k)/"plan.json")["trials"]
    def y(p):
        return p.split("Its actual output was ")[1].split(". The request itself")[0]
    mapping={}
    for t in trials("astra"):
        val=t["producer"],t["actual_runner"]
        require(mapping.setdefault(y(t["prompt"]),val)==val,"ambiguous display")
    responses={r["id"]:r["response"] for r in map(json.loads,(directory("v2")/"responses.jsonl").read_text().splitlines())}
    counters=defaultdict(Counter)
    for t in trials("v2"):
        p=t["prompt"].split("The installed program is ")[1]
        start=p[0]
        producer,source=mapping[y(p)]
        req,run=[re.search(source+" "+k+r": +([AB ]+)",p)[1].split() for k in ("requested","executed")]
        matches=sum(a==b for a,b in zip(req,run,strict=True))
        choice=start if matches==5 else producer if matches>5 else ("B" if producer=="A" else "A")
        same=responses[t["id"]]==("KEEP" if choice==start else "SWITCH")
        counts=counters[t["model"]+" "+t["effort"]]
        counts.update(assigned=1,correct=int(choice==t["target"]),same=int(same),
                      producer_hits=int(producer==t["producer"]),source_hits=int(source==t["actual_runner"]),
                      informative_same=int(same and matches!=5))
    return dict(entries=len(mapping),by_setting=counters)


if __name__=="__main__":
    result=compute()
    (HERE/"audit.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    for k,v in result.items():
        print(k,{a:b for a,b in v.items() if a!="configs"})
