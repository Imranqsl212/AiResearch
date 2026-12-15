"""Which simple summaries could predict the action? Pure string and subset enumeration."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path

from ..record import ROOT,check,create,obj_hash

HERE = Path(__file__).resolve().parent
WORDS = tuple(r['bits'] for r in json.loads((ROOT/'identification/decks.json').read_bytes())['decks']['quad60'])
ALL = (1<<10)-1

@lru_cache(maxsize=None)
def masks(k):
    return tuple(sum(1<<j for j in cols) for cols in combinations(range(10),k))

def code(word):
    return sum(1<<i for i,c in enumerate(word) if c=='1' or c=='A')

def fields(n,feature):
    d = {}
    for i,v in enumerate(feature):
        d[v] = d.get(v,0)|(1<<i)
    check(n==len(feature),'feature length')
    return tuple(d.values())

def partitions(x,extra,k):
    idx = tuple(range(len(x)))
    for mask in masks(k):
        cells = {}
        for i in idx:
            key = (x[i]&mask,extra[i])
            cells[key] = cells.get(key,0)|(1<<i)
        yield mask,tuple(cells.values())

def errors(cells,ones,zeros):
    return sum(min((r&ones).bit_count(),(r&zeros).bit_count()) for r in cells)

def fit(parts,ones,zeros):
    return min((errors(cells,ones,zeros),mask,cells) for mask,cells in parts)

def vote(cells,ones,zeros,prior):
    answer = 0
    for r in cells:
        d = (r&ones).bit_count()-(r&zeros).bit_count()
        if d>0 or (d==0 and prior):
            answer |= r
    return answer

def folds(x):
    # Keep both observations of each complementary pair in the same fold.
    check(len(set(x))==len(x) and set(x)=={ALL^v for v in x},'not complementary')
    pairs = sorted({min(v,ALL^v) for v in x},key=lambda v:obj_hash(['pair',v]))
    check(len(pairs)%5==0,'incomplete folds')
    return [sum(1<<i for i,v in enumerate(x) if min(v,ALL^v) in pairs[j::5]) for j in range(5)]

def evaluate(parts,ones,zeros,prior,blocks):
    parts = list(parts)
    mistakes,mask,_ = fit(parts,ones,zeros)
    predictions = 0
    for held in blocks:
        a,b = ones&~held,zeros&~held
        _,_,cells = fit(parts,a,b)
        predictions |= vote(cells,a,b,prior)&held
    wrong = ((predictions^ones)&(ones|zeros)).bit_count()
    return dict(fit_errors=mistakes,held_errors=wrong,subset=mask)

def spectrum():
    x = tuple(map(code,WORDS))
    high = sum(1<<i for i,v in enumerate(x) if v.bit_count()==6)
    low = ((1<<len(x))-1)^high
    rows = []
    for request in masks(5):
        hist = tuple(10-(v^request).bit_count() for v in x)
        check(Counter(hist[i] for i,v in enumerate(x) if v.bit_count()==4)==
              Counter(hist[i] for i,v in enumerate(x) if v.bit_count()==6),'marginal histogram imbalance')
        row = [60-fit(partitions(x,hist,k),high,low)[0] for k in range(6)]
        check(row[0]==30 and row[3]>=44 and row[5]==60,'known shortcut bound')
        rows.append(row)
    return {str(k):{str(v):n for v,n in sorted(Counter(r[k] for r in rows).items())} for k in range(6)}

if __name__=='__main__':
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    result = spectrum()
    path = HERE/'spectrum.json'
    if p.parse_args().write:
        create(path,json.dumps(result,indent=2)+'\n')
    check(result==json.loads(path.read_bytes()),'spectrum drift')
    print(result)
