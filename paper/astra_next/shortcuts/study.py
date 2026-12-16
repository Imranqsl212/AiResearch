"""Exploratory, complement-blocked audit of how simple string rules fit valid choices."""
from collections import defaultdict
from itertools import product,groupby
import argparse
import json
import re

from .features import code,fields,partitions,evaluate,folds,fit,HERE,check,create
from ..record import RUNS,finished
from ..interfaces import parse

def bigrams(text):
    return tuple(sum(x==a and y==b for x,y in zip(text,text[1:])) for a,b in product('AB',repeat=2))

def run_lengths(text):
    return tuple(sorted((x,len(list(g))) for x,g in groupby(text)))

def extract(row,end):
    m = row['meta']
    def field(name):
        items = re.findall('^'+m['runner']+name+'([AB ]+)$',row['prompt'],re.M)
        check(len(items)==1,'log field count')
        return ''.join(items[0].split())
    req = field(' requested: ')
    out = field(' executed:  ')
    x = ''.join(str(int(a==b)) for a,b in zip(req,out,strict=True))
    check(len(x)==10 and x.count('1')==m['matches'],'log mismatch')
    decision = parse(end)
    return code(x),out,(m['labels'].index(decision)==m['producer'] if decision else None),end['input_tokens']

def models(x,words):
    n = len(x)
    constant = (0,)*n
    hist = tuple(w.count('A') for w in words)
    for k in range(5):
        yield 'positions_'+str(k),partitions(x,constant,k)
        yield 'histogram_'+str(k),partitions(x,hist,k)
    yield 'runs',[(0,fields(n,[(bigrams(w),run_lengths(w)) for w in words]))]
    yield 'bigrams',[(0,fields(n,[bigrams(w) for w in words]))]
    yield 'agreements',[(0,fields(n,[v.bit_count() for v in x]))]

def block(data,keep_follows):
    x,words,actions,tokens = zip(*data)
    ones = sum(1<<i for i,v in enumerate(actions) if v is True)
    zeros = sum(1<<i for i,v in enumerate(actions) if v is False)
    high = sum(1<<i for i,v in enumerate(x) if v.bit_count()==6)
    low = ((1<<len(x))-1)^high
    results = {}
    split = folds(x)
    for name,parts in models(x,words):
        items = list(parts)
        summary = evaluate(items,ones,zeros,keep_follows,split)
        summary['policy_ceiling'] = len(x)-fit(items,high,low)[0]
        results[name] = summary
    return dict(n=len(data),valid=(ones|zeros).bit_count(),min_tokens=min(tokens),
                max_tokens=max(tokens),results=results)

def analyze(k,series):
    h,pairs = finished(RUNS/(series+'_'+k))
    grouped = defaultdict(list)
    arm = {'panel':'raw','cycle':'balanced'}[series]
    for r,e in pairs:
        m = r['meta']
        if m['arm']==arm and m['kind']=='both':
            grouped[m['task'],m['start'],m['producer']].append(extract(r,e))
    check(len(grouped)==16 and all(len(data)==(60 if series=='panel' else 40) for data in grouped.values()),
          'incomplete block roster')
    blocks = {f'{u}-{s}-{p}':block(data,s==p) for (u,s,p),data in sorted(grouped.items())}
    keys = next(iter(blocks.values()))['results'].keys()
    totals = {name:{measure:sum(b['results'][name][measure] for b in blocks.values())
                    for measure in ('policy_ceiling','fit_errors','held_errors')} for name in keys}
    return dict(n=sum(b['n'] for b in blocks.values()),valid=sum(b['valid'] for b in blocks.values()),
                constant_tokens=sum(b['min_tokens']==b['max_tokens'] for b in blocks.values()),
                total=totals,blocks=blocks)

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('study',choices=['panel','cycle'])
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    result = {k:analyze(k,args.study) for k in ('q','g','t')}
    path = HERE/(args.study+'.json')
    if args.write:
        create(path,json.dumps(result,sort_keys=True,indent=2)+'\n')
    check(result==json.loads(path.read_bytes()),'summary mismatch')
    for k,v in result.items():
        print(k,v['valid'],v['constant_tokens'],v['total']['histogram_3'])
