"""Input-only design. Running this module does not start a model or test any held input."""
from __future__ import annotations

from collections import Counter, defaultdict
import csv
from dataclasses import asdict, dataclass
from functools import lru_cache
import gzip
from itertools import product
import json
from pathlib import Path
import re

from paper.astra_tse.future import grade as G, reader, schedule as S
from .guard import check
from .operations import OPS, demonstration, validate
from .transport import FAMILIES, ROOT, encode, sha

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "astra_tse"
PLAN = HERE.parent / "astra_next/binding/runs/pickrelease_t/plan.jsonl.gz"
INSTALL = OLD / "results/installations.csv"
ABC = tuple(FAMILIES)
BOTH = (0,1)
MARGINS = ("keep","change","high","low")
STAGES = ("release","repeat1","repeat2","transfer1","sample1","sample2","sample3",
          "routing","transfer2","other","diagnostic")
PER_PROFILE = (600,120,120,480,120,120,120,960,480,832,1176)
STOCHASTIC = ("sample1","sample2","sample3")
REPEATS = ("repeat1","repeat2",*STOCHASTIC)
CUTOFF = "2026-12-21T01:25:00+00:00"


def rank(*parts):
    return sha(encode([20261220,*parts]))


@dataclass(frozen=True)
class Item:
    panel: str
    name: str
    arm: str
    message: str
    meta: dict
    labels: str = "AB"

    @property
    def uid(self):
        return self.panel+"-"+sha(self.message.encode())[:24]

    @property
    def cluster(self):
        if self.panel == "R":
            return self.meta["case"]
        if self.panel == "C":
            return self.name
        t = self.trial()
        return (t.key,t.probe,t.display,t.relabel,t.order)

    def trial(self):
        check(self.panel=="B","not a routing task")
        return S.Trial(**self.meta)


@lru_cache(None)
def projects():
    with INSTALL.open(encoding="utf-8",newline="") as f:
        rows = {r["case"]:r for r in csv.DictReader(f)}
    check(len(rows)==60 and len({r["namespace"] for r in rows.values()})==54,"package count")
    return rows


def release_target(meta):
    i = {"keep":meta["start"], "change":1-meta["start"],
         "high":meta["shown"],"low":1-meta["shown"], "mask":None}[meta["arm"]]
    return None if i is None else "AB"[i^meta["flip"]]


def read_release(message):
    lines = message.splitlines()
    a,b = re.fullmatch(r"Mode A binds (.+) when omitted\. Mode B binds (.+) when omitted\.",lines[1]).groups()
    answer = re.fullmatch(r"Ticket: ([?AB])",lines[-1])[1]
    cards,seen = re.search(r"Cards: ([HF?]{10})\. The observed binding was (.+)\.$", lines[2]).groups()
    check(a!=b and seen in {a,b},"display")
    if answer != "?":
        check(cards.count("H")==5,"neutral direct deck")
        return answer
    if cards=="?"*10:
        return None
    check(cards.count("H") in (1,9),"deck")
    return "A" if (a==seen)==(cards.count("H")>5) else "B"


def releases():
    with gzip.open(PLAN) as f:
        for row in map(json.loads,f):
            m, msg = row["meta"], row["prompt"]
            case = projects()[m["case"]]
            check(m["project"]==case["project"] and ("old","new")[m["start"]]==case["base"]
                  and ("old","new")[m["shown"]]==case["shown"],"assignment")
            check(sha(msg.encode())==row["prompt_sha256"],"original message")
            check(row["options"]==dict(temperature=0,num_ctx=2048,num_predict=24,seed=20261215)
                  and row["schema"]==dict(type="string",enum=["A","B"]),"original payload")
            check(read_release(msg)==release_target(m),"target differs from text")
            yield Item("R",m["project"],m["arm"],msg,m)


def repeat_cases():
    groups = defaultdict(list)
    for cid,r in projects().items():
        groups[r["base"],r["shown"]].append(cid)
    check(len(groups)==4 and set(map(len,groups.values()))=={15},"stratification")
    return frozenset(k for ids in groups.values()
                     for k in sorted(ids,key=lambda i:rank("repeat",i))[:3])


def c_target(meta):
    winning = meta["shown"] ^ int(meta["rate"]==1)
    return "AB"[winning^meta["flip"]]


def transfer_prompt(op, arm, m):
    outputs = demonstration(op)
    lines = [f"Choose a Python setting for {op.api}.",
             f"Calibration input: {op.sample!r}."]
    for j in (m["order"],1-m["order"]):
        k = m["flip"] ^ j
        lines.append(f"Mode {'AB'[j]} uses {op.option}={op.values[k]!r}. Output: {outputs[k]}")
    if arm=="order":
        lines += [f"Use the mode producing this exact output: {outputs[m['shown']]}"]
    else:
        r = m["rate"]
        lines += ["A client requests one mode, with equal prior chances.",
                  f"An example runs the requested mode {r} times in 10 and the other {10-r} times in 10.",
                  f"Observed output: {outputs[m['shown']]}"]
        if arm=="provided":
            a = 90 if c_target(m)=="A" else 10
            lines += [f"Request probabilities after observation: A {a}%, B {100-a}%."]
        else:
            lines += ["Request probabilities before observation: A 50%, B 50%."]
        lines += ["Choose the more likely requested mode given the observation."]
    return "\n".join(lines+['Reply with one JSON string, "A" or "B".'])


def read_transfer(message):
    lines = message.splitlines()
    modes = dict(re.fullmatch(r"Mode ([AB]) uses .+\. Output: (.+)",x).groups() for x in lines[2:4])
    check(len(set(modes.values()))==2,"diagnostic example")
    if lines[4].startswith("Use the mode"):
        obs = lines[4].split(": ",1)[1]
        return next(k for k,v in modes.items() if v==obs)
    same,opp = map(int,re.findall(r"([19]) times in 10",lines[5]))
    obs = lines[6].split(": ",1)[1]
    weights = {k:(same if v==obs else opp) for k,v in modes.items()}
    check(set(weights.values())=={1,9},"likelihood")
    chance = list(map(int,re.findall(r"(\d+)%",lines[7])))
    check(chance==([weights[k]*10 for k in "AB"] if "after" in lines[7] else [50,50]),"aid")
    return max(weights,key=weights.get)


def transfers():
    validate()  # calibration only
    order = sorted(range(len(OPS)),key=lambda i:rank("menu",OPS[i].api))
    for i,op in enumerate(OPS):
        for shown,flip,menu in product(BOTH,repeat=3):
            for arm,rate in (("order",0),("raw",1),("raw",9),("provided",1),("provided",9)):
                m = dict(index=i,shown=shown,flip=flip,order=menu,rate=rate,
                         first=menu==order.index(i)%2)
                msg = transfer_prompt(op,arm,m)
                check(read_transfer(msg)==c_target(m),"transfer target")
                yield Item("C",op.api,arm,msg,m)


@lru_cache(None)
def cases():
    return {case["key"]:case for case in S.frame()}


def routing(verify=False):
    for t,case,packet in S.roster():
        if verify:
            check({k:v*40 for k,v in reader.solve(packet["prompt"]).items()}==G.losses(case,t),
                  "routing costs differ from text")
        yield Item("B",case["package"],t.arm,packet["prompt"],asdict(t),"".join(t.actions))


def split(item):
    if item.panel=="R":
        yield "release"
        if item.meta["case"] in repeat_cases():
            yield from REPEATS
    elif item.panel=="C":
        yield "transfer1" if item.meta["first"] else "transfer2"
    else:
        t = item.trial()
        if t.ticket!=-1 or G.decisive(cases()[t.key],t) and t.arm in ("code","table"):
            yield "routing"
        elif t.arm in ("code","table"):
            yield "other"
        else:
            yield "diagnostic"


def settings(stage):
    if stage in STOCHASTIC:
        return 20261221+STOCHASTIC.index(stage),0.6,24
    if stage in ("release","repeat1","repeat2"):
        return 20261215,0,24
    if stage.startswith("transfer"):
        return 20261220,0,16
    return 20261217,0,16


@dataclass(frozen=True)
class Job:
    stage: str
    part: int
    family: str
    item: Item

    @property
    def key(self):
        return ".".join((self.stage,self.family,self.item.uid))

    def address(self):
        return (self.key,self.part,sha(self.item.message.encode()),self.item.labels,settings(self.stage))


def schedule(verify=False):
    """Rotate who goes first. A chunk contains one family and whole matched units."""
    buckets = defaultdict(lambda:defaultdict(list))
    seen = set()
    for stream in (releases(),transfers(),routing(verify)):
        for item in stream:
            check(item.uid not in seen,"repeated base message "+item.uid)
            seen.add(item.uid)
            for stage in split(item):
                buckets[stage][item.cluster].append(item)
    check(len(seen)==4528 and set(buckets)==set(STAGES),"scope")
    for index,(stage,expected) in enumerate(zip(STAGES,PER_PROFILE,strict=True)):
        bucket = buckets[stage]
        check(sum(map(len,bucket.values()))==expected,"stage size "+stage)
        keys = sorted(bucket,key=lambda k:rank(stage,"cluster",k))
        # The three chunks of the release frame balance installed side and display.
        if stage=="release":
            strata = defaultdict(list)
            for k in keys:
                r = projects()[k]
                strata[r["base"],r["shown"]].append(k)
            parts = [[k for subset in strata.values() for k in subset[j::3]] for j in range(3)]
        else:
            parts = [keys[j::3] for j in range(3)]
        for j,subset in enumerate(parts):
            offset = (index+j)%3
            for family in ABC[offset:]+ABC[:offset]:
                for k in sorted(subset,key=lambda k:rank(stage,"order",family,k)):
                    for item in sorted(bucket[k],key=lambda x:rank(stage,"within",family,x.uid)):
                        yield Job(stage,j,family,item)


def summary():
    sizes = Counter()
    prompts = {}
    addresses = []
    ids = set()
    for job in schedule(verify=True):
        x = job.item
        check(job.key not in ids,"duplicate address")
        ids.add(job.key)
        sizes[job.stage,job.family] += 1
        prompts[x.uid] = len(x.message.encode())
        addresses.append(job.address())
    check(all(sizes[s,f]==n for s,n in zip(STAGES,PER_PROFILE,strict=True) for f in ABC),"unbalanced")
    return dict(stages=dict(zip(STAGES,PER_PROFILE,strict=True)),families=FAMILIES,
                repeat_cases=sorted(repeat_cases()),base_messages=len(prompts),
                attempts=len(ids),schedule_sha256=sha(encode(addresses)),max_bytes=max(prompts.values()),
                cutoff_utc=CUTOFF)


if __name__=="__main__":
    print(json.dumps(summary(),indent=2))
