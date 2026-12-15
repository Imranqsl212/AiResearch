"""Independent census using set intersections and conditional decision trees.

No imports from the project. Can be run without observations.
"""
from collections import Counter
from functools import cache
from itertools import combinations
from pathlib import Path
import hashlib
import json
import sys

HERE = Path(__file__).resolve().parent
DOMAIN = frozenset(range(10))
INPUT = HERE.parent/"identification"/"decks.json"
PIN = "2fd6504c1a7b8195c4b43be1286912ada8d56e06bcee69473bfc2330c6d269e2"


def require(x):
    if not x:
        raise ValueError("verification failed")


def design():
    raw = INPUT.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==PIN)
    sets = {frozenset(i for i,b in enumerate(row["bits"]) if b=="1")
            for row in json.loads(raw)["decks"]["quad60"]}
    blocks = {x for x in sets if len(x)==4}
    require(len(blocks)==30 and sets == blocks | {DOMAIN-x for x in blocks})
    require(all(sum(t<=b for b in blocks)==1 for t in map(frozenset,combinations(DOMAIN,3))))
    return blocks


def census():
    blocks = design()
    # Classify each row by the projection shared by one low and one high family.
    raw = tuple(sorted(blocks,key=sorted))
    rows = raw + tuple(DOMAIN-x for x in raw)
    plus = tuple(1 if len(x)==6 else -1 for x in rows)
    columns = tuple(frozenset(i for i,x in enumerate(rows) if j in x) for j in DOMAIN)
    profile, frequencies = {}, Counter()
    for request in map(frozenset,combinations(DOMAIN,5)):
        # Count A's where execution agrees at an A or disagrees at a B.
        shown = [(x & request) | (DOMAIN - (x | request)) for x in rows]
        bins = {}
        for i,output in enumerate(shown):
            bins.setdefault(len(output),set()).add(i)
        cells = list(map(frozenset,bins.values()))
        require(all(sum(plus[i] for i in cell)==0 for cell in cells))
        inside = [b for b in raw if b <= request]
        outside = [b for b in raw if not b & request]
        require(len(inside)==len(outside)<=1)
        kind = "contains_block" if inside else "avoids_blocks"
        frequencies[kind] += 1
        # Recount the fixed-position spectrum using absolute class imbalance.
        best = []
        masks = {():cells}
        singles = {}
        for depth in range(6):
            optimum = 0
            next_round = {}
            for coords,buckets in masks.items():
                if depth:
                    j = coords[-1]
                    buckets = [c for parent in buckets
                               for c in (parent-columns[j],parent&columns[j]) if c]
                credit = (60+sum(abs(sum(plus[i] for i in cell)) for cell in buckets))//2
                if depth==1:
                    singles[coords[0]] = credit
                optimum = max(optimum,credit)
                if depth<5:
                    for j in range(coords[-1]+1 if coords else 0,10):
                        next_round[coords+(j,)] = buckets
            masks = next_round
            best.append(optimum)
        special = DOMAIN-inside[0]-outside[0] if inside else set()
        require({j for j,s in singles.items() if s==44}==special)
        require({j for j,s in singles.items() if s==36}==DOMAIN-special)
        # An adaptive query can depend on the initial histogram and all earlier answers.
        @cache
        def optimum(rows_left, depth):
            count = sum(plus[i] for i in rows_left)
            if abs(count)==len(rows_left) or depth==0:
                return abs(count)
            return max([abs(count)]+[
                optimum(rows_left-c,depth-1)+optimum(c,depth-1)
                for query in columns if 0<len(c:=query & rows_left)<len(rows_left)])
        sequence = [(60+sum(optimum(cell,d) for cell in cells))//2 for d in range(6)]
        optimum.cache_clear()
        info = dict(fixed=best, adaptive=sequence, single_column=dict(Counter(singles.values())),
                    margin={z:len(cell) for z,cell in sorted(bins.items())})
        require(profile.setdefault(kind,info)==info)
    expected = json.loads((HERE/"spectrum.json").read_bytes())
    for k in range(6):
        freq = Counter()
        for key,values in profile.items():
            freq[str(values["fixed"][k])] += frequencies[key]
        require(dict(freq)==expected[str(k)])
    require(frequencies=={"avoids_blocks":72,"contains_block":180})
    return {kind: dict(strings=frequencies[kind], **summary) for kind,summary in profile.items()}


if __name__=="__main__":
    target = HERE/"census.json"
    out = json.dumps(census(),indent=2,sort_keys=True)+"\n"
    if sys.argv[1:]==["--write"]:
        with target.open("x") as stream:
            stream.write(out)
    require(out==target.read_text())
    print(out,end="")
