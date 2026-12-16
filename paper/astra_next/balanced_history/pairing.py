"""Enumerate every common perfect swap matching, using no outcomes to construct it."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
import json

from .study import BLOCK, HERE, REQUEST, observation
from ..record import RUNS, check, create, finished


PROFILES = "qgt"
EVENTS = ("gain", "loss", "same", "missing", "net")


def agreement(word):
    check(len(word)==len(REQUEST) and Counter(word)==Counter(REQUEST), "execution histogram")
    return frozenset(i for i,c in enumerate(word) if c==REQUEST[i])


def graph(words):
    masks = {w:agreement(w) for w in words}
    check(len(masks)==len(words)==40, "distinct histories")
    low = sorted(w for w,v in masks.items() if len(v)==4)
    high = sorted(w for w,v in masks.items() if len(v)==6)
    check(len(low)==len(high)==20, "match rates")
    # Correcting both mismatches is equivalent to proper inclusion of the match sets.
    edges = [(u,v) for u in low for v in high if masks[u]<masks[v]]
    for u,v in edges:
        i,j = sorted(masks[v]-masks[u])
        check(u[i]!=u[j] and u[i]+u[j]==v[j]+v[i], "exchange")
    for side in (0,1):
        degrees = Counter(pair[side] for pair in edges)
        check(Counter(degrees.values())=={3:10,4:10}, "swap degrees")
    for i in range(len(REQUEST)):
        check([sum(i in masks[x] for x in group) for group in (low,high)]==[8,12],
              "position balance")
    return edges


def matchings(edges):
    """Enumerate by row, descending only into prefixes with a possible completion."""
    adj = defaultdict(list)
    for i,(u,v) in enumerate(edges):
        adj[u].append((v,i))
    order = sorted(adj, key=lambda u:(len(adj[u]),u))

    @lru_cache(None)
    def feasible(taken):
        if len(taken)==len(order):
            return True
        return any(feasible(taken|{v}) for v,_ in adj[order[len(taken)]] if v not in taken)

    def walk(selected, taken):
        if len(selected)==len(order):
            yield selected
            return
        for v,i in adj[order[len(selected)]]:
            if v not in taken and feasible(taken|{v}):
                yield from walk(selected+(i,), taken|{v})

    yield from walk((),frozenset())


def design():
    edges = graph(BLOCK)
    flips = [[i for i,(a,b) in enumerate(zip(u,v)) if a!=b] for u,v in edges]
    choices = list(matchings(edges))
    check(len(choices)==len(set(choices))==16829, "perfect matching count")
    for picked in choices:
        check(len({edges[i][0] for i in picked})==len({edges[i][1] for i in picked})==20,
              "incomplete matching")
        totals = [0]*10
        for k in picked:
            x,y = flips[k]
            totals[x] += 1
            totals[y] += 1
        check(totals == [4]*10, "uneven position")
    return edges,choices


def answers(profile):
    table = defaultdict(dict)
    _, receipts = finished(RUNS/("cycle_"+profile))
    for r,end in receipts:
        if r["meta"]["arm"]!="balanced":
            continue
        x = observation(r,end)
        task = x["task"],x["start"],x["producer"]
        word = BLOCK[int(x["row"].split("-")[-1])-1]
        check(word not in table[task] and x["matches"]==len(agreement(word)), "incorrect index")
        check(x["runner"]+" executed:  "+" ".join(word)+"\n" in r["prompt"], "active log")
        table[task][word] = x["follow"]
    check(len(table)==16 and all(set(b)==set(BLOCK) for b in table.values()), "common words")
    return table


def event(a,b):
    if a is None or b is None:
        return "missing"
    if a==b:
        return "same"
    return "gain" if b else "loss"


def project(edge_totals, match):
    return [sum(edge_totals[i] for i in group) for group in match]


def span(values):
    return [min(values),max(values),sum(values)]


def profile(data, edges, match):
    # Vector i adds edge i across all contexts BEFORE choosing a matching.
    counts = [Counter(event(x[u],x[v]) for x in data.values()) for u,v in edges]
    scores = {k:project([c[k] for c in counts],match) for k in EVENTS[:-1]}
    n = len(data)*len(match[0])
    check(all(sum(s)==n for s in zip(*scores.values())), "edge coverage")
    scores["net"] = [a-b for a,b in zip(scores["gain"],scores["loss"])]
    low,high = (Counter(a for x in data.values() for p,a in x.items() if len(agreement(p))==d)
                for d in (4,6))
    check(sum(low.values())==sum(high.values())==n, "side counts")
    primary = low[False]+high[True]
    upper = primary-n+low[None]+high[None]
    bounds = [primary-n,upper]
    check(all(abs(a-bounds[0])<=m and abs(a-upper)<=m for a,m in zip(scores["net"],scores["missing"])),
          "infeasible net count")
    out = {k:span(v) for k,v in scores.items()}
    out.update(n=n,net_bounds=bounds,primary=primary)
    return out,scores["gain"]


def calculate(tables):
    edges,match = design()
    scores,gains = {},{}
    check(all(set(tables[k])==set(tables["q"]) for k in PROFILES), "contexts differ")
    for k in PROFILES:
        scores[k],gains[k] = profile(tables[k],edges,match)
    contrasts = {f"{i}-{j}":span([a-b for a,b in zip(gains[i],gains[j])])
                 for i,j in combinations(PROFILES,2)}
    return dict(words=len(BLOCK),edges=len(edges),matchings=len(match),per_column=4,
                profiles=scores,contrasts=contrasts)


def sealed():
    check(all((RUNS/("cycle_"+k)/"seal.json").is_file() for k in PROFILES), "open roster")
    result = calculate({k:answers(k) for k in PROFILES})
    main = json.loads((HERE/"results.json").read_bytes())
    for k,values in result["profiles"].items():
        check(values["primary"]==main[k]["all"]["optimal"], "primary mismatch")
    return result


if __name__=="__main__":
    arg = argparse.ArgumentParser()
    option = arg.add_mutually_exclusive_group()
    option.add_argument("--design",action="store_true")
    option.add_argument("--write",action="store_true")
    args = arg.parse_args()
    if args.design:
        edges,match = design()
        print(len(edges),"swaps,",len(match),"perfect matchings")
    else:
        item = sealed()
        where = HERE/"pairing.json"
        if args.write:
            create(where,json.dumps(item,indent=2,sort_keys=True)+"\n")
        check(json.loads(where.read_bytes())==item,"pairing contents")
        print(item)
