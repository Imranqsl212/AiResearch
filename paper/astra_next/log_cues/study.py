"""How well can a single printed log letter predict the reply?"""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from dataclasses import dataclass
import json
from pathlib import Path
import subprocess
import sys

from ..record import RUNS,check,create,digest,finished
from ..crossed import plan,score

HERE = Path(__file__).resolve().parent
OUT = HERE/"results.json"
VIEWS = ("raw","reordered","probability")


@dataclass(frozen=True)
class Item:
    identity: tuple
    arm: str
    letters: str
    answer: str
    policy: str
    tokens: int
    active: bool
    high: bool

    @property
    def copied(self):
        return self.answer==self.letters[0]


def invert(letter):
    return {"A":"B","B":"A"}[letter]


def letter_rows(model):
    for row,end in finished(RUNS/("crossed_"+model))[1]:
        g = score.observation(row,end)
        v = g["arm"]
        if v not in VIEWS:
            continue
        # Use the registered generator, without extracting tokens from the prompt in this pass.
        log = ""
        for i in (g["reverse"],1-g["reverse"]):
            part = plan.log(plan.NAMES[i],(g["iris"],g["opal"])[i],v)
            check(part in row["prompt"],"printed records changed")
            log += "".join(line.split(":")[1].replace(" ","") for line in part.splitlines()[:2])
        check(len(log)==40 and set(log)==set("AB"),"not a log letter")
        answer = "" if g["mode"] is None else g["labels"][g["mode"]]
        truth = g["labels"][g["producer"]^int(g["active"]==1)]
        key = tuple(g[name] for name in score.FIELDS if name!="arm")
        yield Item(key,v,log,answer,truth,g["input_tokens"],g["reverse"]==g["current"],
                   (g["opal"] if g["reverse"] else g["iris"])==9)


def distances(rows):
    return {"n":len(rows),"valid":sum(bool(r.answer) for r in rows),
            "copy":[sum(r.letters[j]==r.answer for r in rows) for j in range(40)],
            "invert":[sum(invert(r.letters[j])==r.answer for r in rows) for j in range(40)],
            "policy":[sum(r.letters[j]==r.policy for r in rows) for j in range(40)],
            "first_by_task":{a:sum(r.copied for r in rows if r.identity[0]==a) for a in plan.panel.TASKS},
            "policy_hits":sum(r.answer==r.policy for r in rows)}


def pairs(bundles):
    x = y = flip = same_token = same_letter = 0
    for arms in bundles.values():
        r,s = arms["raw"],arms["reordered"]
        check(set(arms)==set(VIEWS) and len({d.policy for d in arms.values()})==1,"unmatched arms")
        check(r.letters==arms["probability"].letters,"rate changed log")
        for i in (0,20):
            def deck(row):
                return Counter(zip(row.letters[i:i+10],row.letters[i+10:i+20],strict=True))
            check(deck(r)==deck(s),"permutation changes deck")
        x += r.copied and s.copied
        y += not r.copied and not s.copied
        flip += r.answer!=s.answer
        same_token += r.tokens==s.tokens
        same_letter += r.letters[0]==s.letters[0]
    return dict(n=len(bundles),both=x,neither=y,changed=flip,equal_tokens=same_token,equal_first=same_letter)


def detail(rows):
    groups = defaultdict(list)
    for r in rows:
        name = ("active" if r.active else "other")+("_nine" if r.high else "_one")
        groups[name].append(r)
    return {k:dict(n=len(ar),copy=sum(r.copied for r in ar),
                   printed_right=sum(r.policy==r.letters[0] for r in ar),
                   choice_right=sum(r.policy==r.answer for r in ar),
                   improves=sum(not r.copied and r.policy==r.answer for r in ar),
                   worsens=sum(not r.copied and r.policy==r.letters[0] for r in ar))
            for k,ar in groups.items()}


def tally(k):
    rows = list(letter_rows(k))
    by_arm = {v:[r for r in rows if r.arm==v] for v in VIEWS}
    pooled = by_arm["raw"]+by_arm["reordered"]
    index = defaultdict(dict)
    for r in rows:
        check(r.arm not in index[r.identity],"duplicate position")
        index[r.identity][r.arm] = r
    aliases = []
    for j in range(40):
        same = {r.letters[0]==r.letters[j] for r in pooled}
        if len(same)==1:
            aliases.append((1 if same.pop() else -1)*(j+1))
    counts = {v:distances(g) for v,g in by_arm.items()}
    for v,c in counts.items():
        check(c["n"]==c["valid"]==1024 and set(c["policy"])=={512},"scope changed")
        check(sum(c["first_by_task"].values())==c["copy"][0],"per task")
    z = pairs(index)
    check(z["equal_first"]==0 and z["changed"]==z["both"]+z["neither"],"pair identity")
    counts.update(aliases=aliases,pairs=z)
    subsets = {v:detail(g) for v,g in by_arm.items()}
    for v in VIEWS:
        d = subsets[v]
        check(len(d)==4 and all(x["n"]==256 and x["printed_right"]==128 for x in d.values()),
              "unbalanced group")
        check(sum(x["improves"]-x["worsens"] for x in d.values())==counts[v]["policy_hits"]-512,
              "policy comparison")
    # Least errors out of the 80 signed rules. Inspect every tie.
    def ranking(g):
        a = distances(g)
        hits = {int(sign)*(j+1):n for sign,col in ((1,"copy"),(-1,"invert"))
                for j,n in enumerate(a[col])}
        best = max(hits.values())
        return dict(hits=best,n=len(g),best_rules=sorted(k for k,x in hits.items() if x==best))
    return counts,dict(first_record=subsets,rank={v:ranking(g) for v,g in dict(by_arm,pooled=pooled).items()})


def run():
    result = {k:tally(k) for k in ("t","g")}
    checked = {k:result[k][0] for k in result}
    independent = json.loads(subprocess.check_output([sys.executable,"-I","-B","-S",
                                                      str(HERE/"independent.py")]))
    check(checked==independent,"independent cue counts disagree")
    main = json.loads((score.HERE/"results.json").read_bytes())
    for k,g in checked.items():
        for v in VIEWS:
            check(g[v]["policy_hits"]==main[k]["all"]["counts"][v]["matches"],"policy mismatch")
    return dict(checked=checked,details={k:result[k][1] for k in result},
                inputs={k:digest((RUNS/("crossed_"+k)/"seal.json").read_bytes()) for k in result})


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    content = run()
    if p.parse_args().write:
        create(OUT,json.dumps(content,sort_keys=True,indent=2)+"\n")
    check(json.loads(OUT.read_bytes())==content,"cue table drift")
    for k,c in content["checked"].items():
        print(k,c["pairs"],c["aliases"])
        print(k,content["details"][k]["rank"]["pooled"])
