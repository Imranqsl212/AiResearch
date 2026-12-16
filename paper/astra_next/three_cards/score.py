"""Action invariance, cue signatures and policy controls on six record permutations."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from dataclasses import dataclass
from itertools import combinations
import json

from ..interfaces import parse
from ..record import check,create,digest,finished
from . import design as d

OUT = d.HERE/"results.json"


@dataclass(frozen=True)
class Trial:
    context: tuple
    producer: int
    perm: str
    text: str
    picked: str
    installed: str
    emitted: str
    required: str
    tokens: int

    @property
    def copied(self):
        return self.picked==self.text[0]


def other(x):
    return {"A":"B","B":"A"}[x]


def read(row,end):
    m = row["meta"]
    visible = m["labels"][m["producer"]]
    n = m["opal"] if m["current"] else m["iris"]
    return Trial(d.base_key(m),m["producer"],m["permutation"],d.letters(row["prompt"]),
                 parse(end) or "?",m["labels"][m["start"]],visible,visible if n==9 else other(visible),
                 end["input_tokens"])


def bounds(pairs):
    """A missing reply is free. A received invalid is a definite contradiction."""
    slots = defaultdict(dict)
    missing = invalid = 0
    for row,end in pairs:
        m = row["meta"]
        group = slots[d.base_key(m),m["producer"]]
        perm = m["permutation"]
        check(perm not in group,"duplicate permutation")
        if end is None:
            group[perm] = None
            missing += 1
        else:
            z = read(row,end)
            invalid += z.picked=="?"
            group[perm] = z.copied
    check(len(slots)==256 and all(set(x)==set(d.PERMS) for x in slots.values()),"partial plan")
    lower = sum(all(ar.values()) for ar in slots.values())
    upper = sum(False not in ar.values() for ar in slots.values())
    check(0<=lower<=upper<=256 and upper-lower<=missing,"primary bounds")
    return dict(groups=256,lower=lower,upper=upper,missing=missing,invalid=invalid)


def contrast(perm,next_perm):
    pos = [j for j in range(3) if perm[j]!=next_perm[j]]
    if len(pos)!=2:
        return None
    letters = "".join(sorted(perm[j] for j in pos))
    return letters+("_first" if 0 in pos else "_other")


def compare(a,b,display):
    ok = a.picked!="?" and b.picked!="?"
    check(a.context==b.context and (a.required!=b.required)==display,"paired truth")
    x,y = (a.picked==a.required,b.picked==b.required) if display else (a.copied,b.copied)
    row = dict(n=1,invalid=int(not ok),equal_tokens=int(a.tokens==b.tokens),
               changed=int(ok and a.picked!=b.picked),both=int(ok and x and y))
    if display:
        row.update(neither=int(ok and not x and not y),split=int(ok and x!=y))
    return row


def group_by(data):
    groups = defaultdict(dict)
    for row in data:
        part = groups[row.context,row.producer]
        check(row.perm not in part,"duplicate")
        part[row.perm] = row
    check(all(set(g)==set(d.PERMS) for g in groups.values()),"not a six-set")
    return groups


def counts(data):
    groups = group_by(data)
    cues = {}
    for name in ("copy","invert"):
        pooled = [0]*40
        exact = [0]*40
        for g in groups.values():
            choices = tuple(t.picked for t in g.values())
            for j,letters in enumerate(zip(*(t.text for t in g.values()),strict=True)):
                if name=="invert":
                    letters = tuple(map(other,letters))
                pooled[j] += sum(x==y for x,y in zip(letters,choices,strict=True))
                exact[j] += choices==letters
        cues[name] = pooled
        cues["perfect_"+name] = exact
    edges = defaultdict(Counter)
    for g in groups.values():
        for u,v in combinations(d.PERMS,2):
            key = contrast(u,v)
            if key:
                edges[key].update(compare(g[u],g[v],False))
    display = Counter()
    both = 0
    check(len(data)==6*len(groups) and len(groups)%2==0,"incomplete context")
    for ctx in {r.context for r in data}:
        a,b = groups[ctx,0],groups[ctx,1]
        both += all(q.copied for q in (*a.values(),*b.values()))
        for perm in d.PERMS:
            display.update(compare(a[perm],b[perm],True))
    check(display["n"]*2==len(data) and display["both"]+display["neither"]==display["changed"]
          and display["split"]+display["invalid"]+display["changed"]==display["n"],"display")
    check(len(edges)==6 and all(x["n"]==len(groups)*(2 if k.endswith("_first") else 1)
                                 for k,x in edges.items()),"transposition groups")
    return dict(n=len(data),valid=sum(t.picked!="?" for t in data),
                policy=sum(t.picked==t.required for t in data),
                keep=sum(t.picked==t.installed for t in data),
                follow=sum(t.picked==t.emitted for t in data),**cues,
                perfect_policy=sum(all(t.picked==t.required for t in g.values()) for g in groups.values()),
                constant=sum(len({t.picked for t in g.values()})==1 and g["ODC"].picked!="?"
                             for g in groups.values()),both_displays=both,
                display=dict(display),edges={k:dict(x) for k,x in sorted(edges.items())})


def describe(data):
    groups = group_by(data)
    patterns = Counter("".join(g[p].picked for p in d.PERMS) for g in groups.values())
    # Hamming distance between replies and a rule allowed any fixed answer per group,
    # or one answer per minority position in that group. Invalids always cost one.
    def distance(xs):
        replies = Counter(t.picked for t in xs)
        return sum(replies.values())-max(replies["A"],replies["B"])
    const = sum(distance(g.values()) for g in groups.values())
    rank = sum(distance([g[p] for p in d.PERMS if p[j]=="O"]) for g in groups.values() for j in range(3))
    return dict(patterns=dict(sorted(patterns.items())),constant_errors=const,rank_errors=rank)


def splits(t):
    task,_,i,o,c,h = t.context
    return (task,"active" if c==h else "other","nine" if (o if h else i) else "one",
            "conflict" if i!=o else "agreement")


def baseline(data):
    by_name = {}
    for rule,answer in (("keep",lambda t:t.installed),("follow",lambda t:t.emitted),
                        ("copy",lambda t:t.text[0]),("execution",lambda t:t.text[10]),
                        ("oracle",lambda t:t.required)):
        choices = [answer(t) for t in data]
        by_name[rule] = dict(policy=sum(x==t.required for x,t in zip(choices,data,strict=True)),
                             matches=sum(x==t.picked for x,t in zip(choices,data,strict=True)))
    check(by_name["copy"]["policy"]==by_name["keep"]["policy"]==
          by_name["execution"]["policy"]==len(data)//2,"paired baselines")
    return by_name


def summarize(pairs):
    data = [read(r,e) for r,e in pairs]
    c = counts(data)
    sensitivity = bounds(pairs)
    check(c["n"]==d.N and sensitivity["lower"]==c["perfect_copy"][0]==sensitivity["upper"]
          and sensitivity["invalid"]==d.N-c["valid"],"primary metric")
    strata = defaultdict(list)
    for t in data:
        for name in splits(t):
            strata[name].append(t)
    result = {}
    for name,sub in sorted(strata.items()):
        q = counts(sub)
        result[name] = {k:v for k,v in q.items() if type(v) is not list}
        result[name].update(first_request=q["copy"][0],first_execution=q["copy"][10],
                            all_request=q["perfect_copy"][0],all_execution=q["perfect_copy"][10])
    for keys in (d.TASKS,("other","active"),("one","nine"),("conflict","agreement")):
        check(sum(result[t]["all_request"] for t in keys)==c["perfect_copy"][0] and
              sum(result[t]["policy"] for t in keys)==c["policy"],"strata")
    return dict(counts=c,sensitivity=sensitivity,**describe(data),baselines=baseline(data),strata=result)


def study():
    from . import run,usage
    _,pairs,states,_ = usage.settle()
    check(states["three_cards"]=="complete","requires both series")
    check(run.chronology(pairs,d.parse(d.regular(usage.prior.FINAL).read_bytes())["as_of_utc"])==2*d.N,
          "chronology")
    results = {}
    for k in "tg":
        path = d.ROSTERS/("cards_"+k)
        items = finished(path)[1]
        check(items==pairs[k],"receipt disagreement")
        results[k] = summarize(items)
    n = results["t"]["counts"]["perfect_copy"][0]
    return dict(analysis=d.NAME,groups=256,order=list(d.PERMS),profiles=results,primary=n,
                above_half=n>128,ledger_sha256=digest(usage.FINAL.read_bytes()))


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    result = study()
    if args.write:
        create(OUT,json.dumps(result,sort_keys=True,indent=2)+"\n")
    check(json.loads(OUT.read_bytes())==result,"score drift")
    for k,profile in result["profiles"].items():
        c = profile["counts"]
        print(k,c["perfect_copy"][0],c["perfect_copy"][10],"of 256",c["policy"],"of 1536")
    print("Qwen3 above half",result["above_half"])
