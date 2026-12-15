"""Read just the public assignments to isolate exact two-character transpositions."""
from collections import Counter,defaultdict
from itertools import combinations,groupby,product
from functools import lru_cache
import re

from ..record import check, digest, dump
from ..panel import plan


def key(row):
    return "-".join(str(row[k]) for k in ("task","start","producer"))


def grams(x):
    return Counter(zip(x,x[1:]))


def runs(x):
    return Counter((letter,len(list(chunk))) for letter,chunk in groupby(x))


def context_rows(profile,kind):
    records = defaultdict(dict)
    for r in plan(profile):
        m = r["meta"]
        if (m["kind"],m["arm"])!=(kind,"raw"):
            continue
        request,actual = [re.findall("^"+m["runner"]+" "+k+r": +([AB ]+)$",r["prompt"],re.M)
                          for k in ("requested","executed")]
        check(len(request)==len(actual)==1,"runner rows")
        x,y = (s[0].replace(" ","") for s in (request,actual))
        check(len(x)==len(y)==10 and x.count("A")==5,"request histogram")
        check(sum(p==q for p,q in zip(x,y))==m["matches"] in (4,6),"matches")
        other = r["prompt"].replace(m["runner"]+" executed:  "+actual[0],"#")
        check(len(other)<len(r["prompt"]),"missing runner")
        group = records[key(m)]
        check(m["row"] not in group,"duplicate")
        group[m["row"]] = (x,y,m["matches"],digest(other),digest(r["prompt"]))
    check(len(records)==16 and all(len(v)==60 for v in records.values()),"raw panel")
    return {k:dict(sorted(v.items())) for k,v in sorted(records.items())}


def matched(edges):
    """One deterministic maximum matching with a vertex cover of equal size."""
    adj = defaultdict(list)
    for u,v in sorted(edges):
        adj[u].append(v)
    mate = {}
    def augment(u,seen):
        for v in adj[u]:
            if v in seen:
                continue
            seen.add(v)
            if v not in mate or augment(mate[v],seen):
                mate[v] = u
                return True
        return False
    for u in sorted(adj):
        augment(u,set())
    keep = sorted((u,v) for v,u in mate.items())
    free = set(adj)-set(mate.values())
    frontier = list(free)
    reachable = set()
    while frontier:
        for v in adj[frontier.pop()]:
            if v not in reachable:
                reachable.add(v)
                if v in mate and mate[v] not in free:
                    free.add(mate[v])
                    frontier.append(mate[v])
    cover = (set(adj)-free)|reachable
    check(len(set(k for pair in keep for k in pair))==2*len(keep),"reused observation")
    check(len(cover)==len(keep) and all(u in cover or v in cover for u,v in edges),"nonmaximal")
    return keep


def pairs(records):
    check(len({(x,h) for x,y,n,h,d in records.values()})==1,"changed off-row bytes")
    low = [k for k,r in records.items() if r[2]==4]
    high = [k for k,r in records.items() if r[2]==6]
    check(len(low)==len(high)==30,"low and high")
    sets = {k:[] for k in ("swap","boundary","adjacent","run")}
    changed = Counter()
    for u,v in product(sorted(low),sorted(high)):
        x,a = records[u][:2]
        b = records[v][1]
        ix = tuple(i for i in range(10) if a[i]!=b[i])
        if len(ix)!=2:
            continue
        changed[ix] += 1
        check(all(x[i]==b[i]!=a[i] for i in ix),"direction")
        if Counter(a)!=Counter(b):
            continue
        sets["swap"].append((u,v))
        if 0 in ix or 9 in ix:
            continue
        sets["boundary"].append((u,v))
        if grams(a)!=grams(b):
            continue
        sets["adjacent"].append((u,v))
        if runs(a)==runs(b):
            sets["run"].append((u,v))
    check(changed==Counter({pair:2 for pair in combinations(range(10),2)}),"missing position pair")
    check(len(sets["swap"])==50,"transposition count")
    sets["disjoint"] = matched(sets["adjacent"])
    return sets


def ceiling(records,edges,hist=False):
    # Maximum of sum of follow(high) minus follow(low) on all directed edges.
    weight = Counter()
    for u,v in edges:
        weight[u]-=1
        weight[v]+=1
    ids = tuple(sorted(weight))
    @lru_cache(None)
    def adaptive(group,k):
        base = max(0,sum(weight[a] for a in group))
        if k:
            for j in range(10):
                left = tuple(a for a in group if records[a][1][j]=="A")
                if 0<len(left)<len(group):
                    right = tuple(a for a in group if records[a][1][j]=="B")
                    base = max(base,adaptive(left,k-1)+adaptive(right,k-1))
        return base
    feature = {a:records[a][1].count("A") if hist else 0 for a in ids}
    def fixed(ix):
        margin = Counter()
        for a in ids:
            margin[feature[a],tuple(records[a][1][j] for j in ix)] += weight[a]
        return sum(max(0,x) for x in margin.values())
    parts = [tuple(a for a in ids if feature[a]==f) for f in sorted(set(feature.values()))]
    return dict(fixed=[max(fixed(ix) for ix in combinations(range(10),k)) for k in range(5)],
                adaptive=[sum(adaptive(g,k) for g in parts) for k in range(5)])
