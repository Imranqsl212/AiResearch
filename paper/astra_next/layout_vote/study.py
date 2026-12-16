"""Can a vote over equivalent decisions recover the requested action?"""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
import json
from math import comb
from pathlib import Path

from ..crossed import plan, score
from ..record import RUNS, check, create, digest, dump, finished

HERE = Path(__file__).resolve().parent
OUT = HERE/"results.json"
ORDER = tuple(product((0,1),repeat=3))
INDICES = tuple(range(len(ORDER)))
SHAPES = tuple(tuple(combinations(INDICES,k)) for k in range(1,9))
COSTS = ("input_tokens","output_tokens","microseconds")


@dataclass(frozen=True)
class Problem:
    task: str
    start: int
    producer: int
    current: int
    iris: int | None
    opal: int | None
    replies: tuple

    @property
    def rates_conflict(self):
        return self.iris!=self.opal

    @property
    def target(self):
        rate = (self.iris,self.opal)[self.current]
        return None if rate is None else self.producer^int(rate==1)

    def twin(self):
        return self.task,self.start,self.producer,self.iris,self.opal

    def vector(self):
        return tuple(r["mode"] for r in self.replies)


def collect(rows):
    groups = defaultdict(dict)
    fixed = ("arm","task","start","producer","current","iris","opal")
    for g in rows:
        key = tuple(g[k] for k in fixed)
        order = (g["swap"],g["order"],g["reverse"])
        check(g["labels"]==("AB","BA")[order[0]] and g["mode"] in (0,1,None),"coding")
        check(order in ORDER and order not in groups[key],"presentation collision")
        groups[key][order] = g
    arms = defaultdict(list)
    for (arm,*coords),items in sorted(groups.items()):
        check(set(items)==set(ORDER),"partial eight")
        problem = Problem(*coords,tuple(items[i] for i in ORDER))
        check(all(r["match"]==(problem.target is not None and r["mode"]==problem.target)
                  for r in problem.replies),"optimal choice")
        arms[arm].append(problem)
    return dict(arms)


def resolve(start, counts):
    x,y = counts[:2]
    return start if x==y else int(y>x)


def decide(start, vector):
    counts = (vector.count(0),vector.count(1),vector.count(None))
    return resolve(start,counts),counts


def tallies(problems):
    costs = {name:[sum(p.replies[j][name] for p in problems) for j in INDICES] for name in COSTS}
    return {"calls":8*len(problems),**{name:sum(c) for name,c in costs.items()}, "by_layout":costs}


def point(problems):
    directional = problems[0].target is not None
    rows = [(p,*decide(p.start,p.vector())) for p in problems]
    scored = []
    for p,a,(x,y,bad) in rows:
        check((p.target is not None)==directional,"mixed ties")
        ok = a==p.target
        scored.append(dict(invalid=bad,keep=int(a==p.start),tie=int(x==y),none=int(bad==8),
                           unanimous=int(max(x,y)==8),margin=abs(x-y),right=int(ok),
                           tie_right=int(ok and x==y),wrong_unanimous=int(max(x,y)==8 and not ok)))
    def counts(sub):
        fields = ("invalid","keep","tie","none","unanimous")
        if directional:
            fields += ("right","tie_right","wrong_unanimous")
        d = {name:sum(r[name] for r in sub) for name in fields}
        d.update(n=len(sub),expected_tenths=5*len(sub))
        if directional:
            d.update(fair_ties_twice=2*(d["right"]-d["tie_right"])+d["tie"],
                     expected_tenths=len(sub)+8*d["right"])
        return d
    out = counts(scored)
    out["at_least"] = [counts([r for r in scored if r["margin"]>=cut]) for cut in range(9)]
    check(out["at_least"][8]["n"]==out["unanimous"] and
          out["at_least"][1]["n"]==out["n"]-out["tie"],"coverage check")
    return out


def all_subsets(problems):
    """Eight presentation columns, shared by all problems. No columns selected for quality."""
    rows = [(p.start==p.target, tuple(0 if m is None else 1 if m==p.target else -1 for m in p.vector()))
            for p in problems]
    curve = []
    for size,shapes in enumerate(SHAPES,1):
        totals, ties, coins = [], [], []
        for subset in shapes:
            n = t = t_right = 0
            for keep,v in rows:
                z = sum(v[i] for i in subset)
                choice = z>0 or (z==0 and keep)
                n += choice
                t += z==0
                t_right += z==0 and keep
            totals.append(n)
            ties.append(t)
            coins.append(2*(n-t_right)+t)
        # A second sum sees only the multiplicities of right, wrong and invalid responses.
        average = fair = 0
        for keep,v in rows:
            right,wrong,bad = (v.count(i) for i in (1,-1,0))
            mass = 0
            for a in range(min(size,right)+1):
                for b in range(min(size-a,wrong)+1):
                    w = comb(right,a)*comb(wrong,b)*comb(bad,size-a-b)
                    mass += w
                    average += w*(a>b or (a==b and keep))
                    fair += w*(2*(a>b)+(a==b))
            check(mass==len(shapes),"hypergeometric mass")
        check(sum(totals)==average and sum(coins)==fair,"subset totals")
        curve.append(dict(size=size,subsets=len(shapes),min=min(totals),max=max(totals),sum=average,
                          denominator=len(shapes)*len(rows),tie_sum=sum(ties),fair_twice_sum=fair,
                          expected_tenths_sum=len(shapes)*len(rows)+8*average,
                          first_min=shapes[totals.index(min(totals))],
                          first_max=shapes[totals.index(max(totals))]))
    return curve


def census(problems,curve):
    measured = point(problems)
    measured["cost"] = tallies(problems)
    if curve:
        d = measured["curve"] = all_subsets(problems)
        check(d[-1]["sum"]==measured["right"] and d[-1]["fair_twice_sum"]==measured["fair_ties_twice"],
              "full vote")
        improved = 0
        worse = 0
        for p in problems:
            ok = decide(p.start,p.vector())[0]==p.target
            for m in p.vector():
                single = (p.start if m is None else m)==p.target
                improved += ok and not single
                worse += single and not ok
        check(improved-worse==8*measured["right"]-d[0]["sum"],"discordance")
        measured["vs_one"] = dict(gained=improved,lost=worse,pairs=8*measured["n"])
    return measured


def twins(problems):
    pairs = defaultdict(dict)
    for p in problems:
        check(p.rates_conflict and p.current not in pairs[p.twin()],"conflict twin")
        pairs[p.twin()][p.current] = p
    collisions = [0]*3
    singles = [0]*8
    outcomes = [0]*3
    for pair in pairs.values():
        a,b = pair[0],pair[1]
        check(a.target!=b.target,"no reversal")
        x,y = a.vector(),b.vector()
        left = (*decide(a.start,x),x)
        right = (*decide(b.start,y),y)
        hits = (left[0]==a.target)+(right[0]==b.target)
        outcomes[2-hits] += 1
        for j,(s,t) in enumerate(zip(left,right,strict=True)):
            collisions[j] += s==t
        for j,(s,t) in enumerate(zip(x,y,strict=True)):
            singles[j] += s==t
    check(collisions[2]<=collisions[1]<=collisions[0]==outcomes[1] and
          collisions[2]<=min(singles),"message order")
    check(2*outcomes[0]+outcomes[1]<=len(problems)-collisions[0],"vote exceeds ceiling")
    return dict(pairs=len(pairs),both_right=outcomes[0],split=outcomes[1],both_wrong=outcomes[2],
                collisions=collisions,each_layout=singles,ceilings=[len(problems)-n for n in collisions])


def controls(arms):
    short = {(p.twin(),p.current):p for p in arms["short"]}
    neutral = {(p.twin(),p.current):p for p in arms["neutral"]}
    check(short.keys()==neutral.keys() and len(short)==len(arms["short"])==len(arms["neutral"]),"ties")
    trans = Counter()
    for key,a in short.items():
        b = neutral[key]
        actions = ["keep" if decide(p.start,p.vector())[0]==p.start else "switch" for p in (a,b)]
        trans["_".join(actions)] += 1
    return dict(n=len(short),**{k+"_"+j:trans[k+"_"+j] for k,j in product(("keep","switch"),repeat=2)})


def summary(rows):
    arms = collect(rows)
    result = {}
    check(set(arms)==set(plan.ARMS+plan.BLANKS),"arm")
    for name,problems in arms.items():
        if name not in plan.ARMS:
            check(len(problems)==32 and all(p.target is None for p in problems),"control")
            result[name] = census(problems,False)
            continue
        check(len(problems)==128,"eight-presentation decision count")
        groups = dict(all=problems,conflict=[p for p in problems if p.rates_conflict],
                      agreement=[p for p in problems if not p.rates_conflict])
        report = result[name] = {k:census(v,True) for k,v in groups.items()}
        report["twins"] = twins(groups["conflict"])
        check(report["twins"]["pairs"]==32 and
              report["twins"]["both_right"]*2+report["twins"]["split"]==report["conflict"]["right"],
              "conflict score")
        report["tasks"] = {}
        for task in sorted(plan.panel.TASKS):
            group = {k:[p for p in v if p.task==task] for k,v in groups.items()}
            check([len(a) for a in group.values()]==[32,16,16],"task groups")
            report["tasks"][task] = {k:census(v,True) for k,v in group.items()}
        for group in groups:
            for k in ("n","right","unanimous","invalid","tie","expected_tenths"):
                check(report[group][k]==sum(t[group][k] for t in report["tasks"].values()),"task total")
    result["controls"] = controls(arms)
    return result


def inputs():
    check(all((RUNS/("crossed_"+k)/"seal.json").is_file() for k in plan.KEYS),"requires both seals")
    outcomes = score.replay()
    check(dump(outcomes)==dump(json.loads((score.HERE/"results.json").read_bytes())),"crossing first")
    for k in plan.KEYS:
        rows = []
        for r,e in finished(RUNS/("crossed_"+k))[1]:
            check(e["status"]=="received","unavailable")
            g = score.observation(r,e)
            rows.append(dict(g,output_tokens=e["output_tokens"],microseconds=round(e["seconds"]*1_000_000)))
        yield k,rows


def analysis():
    check(digest((HERE/"QUESTION.md").read_bytes())==
          "9287c8c2053dc9fae102f6476689e7a4a670a5cc99dc13b76369e4e5772045b9","question drift")
    result = {k:summary(rows) for k,rows in inputs()}
    success = {}
    for k,r in result.items():
        t = r["raw"]["conflict"]
        success[k] = t["right"]*8>t["curve"][0]["sum"]
    return dict(analysis_sha256=digest((HERE/"QUESTION.md").read_bytes()),
                order=ORDER,arithmetic="integer",strict_gain=success,conjunction=all(success.values()),
                profiles=result)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed",required=True,action="store_true")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    output = analysis()
    if args.write:
        create(OUT,json.dumps(output,sort_keys=True,separators=(",",":"))+"\n")
    check(dump(json.loads(OUT.read_bytes()))==dump(output),"vote results changed")
    print("Raw conflict, one layout vs vote, both out of 64")
    for k,g in output["profiles"].items():
        z = g["raw"]["conflict"]
        print(k,z["curve"][0]["sum"],"/ 8 vs",z["right"],"collisions",g["raw"]["twins"]["collisions"])
    print("Strict gain on both profiles",output["conjunction"])
