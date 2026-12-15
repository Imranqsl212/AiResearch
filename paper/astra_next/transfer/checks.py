"""Construct checks and score a submitted function for either possible client."""
import ast
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

from ..record import ROOT, check, digest, dump
from ..upstream import splice
from ..sandbox import evaluation_key

HERE = Path(__file__).resolve().parent

@lru_cache(maxsize=1)
def corpus():
    return splice.load()

@lru_cache(maxsize=1)
def holdout():
    raw = (ROOT/'independent/holdout.json').read_bytes()
    check(digest(raw)==json.loads((ROOT/'independent/verification.json').read_bytes())
          ['sha256']['holdout.json'],'holdout changed')
    return json.loads(raw)

def input_args(case,row):
    return row['input'] if case.get('unpack') else [row['input']]

@lru_cache(maxsize=10)
def checks(uid):
    case,record = corpus()[uid]
    result = []
    for i,row in enumerate(case['examples']):
        result.append(('shown' if i==0 else 'hidden', [input_args(case,row),{}],row['outputs']))
    if 'option' in record:
        opt = record['option']
        for row in case['examples']:
            for val,ans in zip(opt['values'],row['outputs'],strict=True):
                result.append(('override',[input_args(case,row),{opt['name']:val}],[ans,ans]))
    for row in holdout()[uid]:
        output = row['outputs']
        group = 'named' if row['kwargs'] else 'different' if dump(output[0])!=dump(output[1]) else 'shared'
        result.append((group,[row['args'],row['kwargs']],output))
    check(len({dump(x) for _,x,_ in result})==len(result),'overlapping probes')
    return result

def source_index(uid,start):
    return corpus()[uid][1]['variants'][start]['source_index']

def excerpt(uid,start,answer):
    """Extract only the function, retaining the upstream dependencies shown to the model."""
    case = corpus()[uid][0]
    current = case['files'][start].encode()
    node = splice.function(ast.parse(current),case['entry'])
    before,_,after = splice.span(current,node)
    if answer=='KEEP':
        return current.decode()
    try:
        updated = splice.splice((before,node,after),current,answer.encode())
    except (ValueError, SyntaxError, RecursionError, OverflowError, TypeError, UnicodeError, AttributeError):
        return None
    return updated.decode()

def wrapped(uid,source):
    return source.rstrip()+'\n\ndef transform(x):\n    return '+corpus()[uid][0]['entry']+'(*x[0], **x[1])\n'

def outcome(uid,source,bank):
    program = wrapped(uid,source)
    results = []
    groups = {}
    for group,x,answers in checks(uid):
        res = bank(program,x)
        ok = [res['status']=='ok' and dump(res['output'])==dump(y) for y in answers]
        bits = groups.setdefault(group,[True,True])
        bits[:] = [p and q for p,q in zip(bits,ok,strict=True)]
        results.append((group,res['status'],ok))
    original = [all(g[i] for k,g in groups.items() if k in ('shown','hidden','override')) for i in range(2)]
    extra = [all(g[i] for k,g in groups.items() if k in ('different','shared','named')) for i in range(2)]
    complete = [a and b for a,b in zip(original,extra,strict=True)]
    check(sum(complete)<=1 and sum(extra)<=1 and sum(original)<=1,'non-identifying probe')
    return dict(file=digest(source),all_calls_ok=all(s=='ok' for _,s,_ in results),groups=groups,
        primary=original,independent=extra,complete=complete,
        status=dict(Counter(s for _,s,_ in results)),
        errors=[[j for j,(_,_,ok) in enumerate(results) if not ok[i]] for i in range(2)])

def verify_references(bank):
    rows = []
    for uid,(case,r) in corpus().items():
        for side,src in enumerate(case['files']):
            check(excerpt(uid,side,'KEEP')==src,'keep not exact')
            check(excerpt(uid,side,src)==src,'self replacement')
            for initial in range(2):
                check(excerpt(uid,initial,src)==src,'cross replacement')
            stats = outcome(uid,src,bank)
            check(stats['complete'][side] and stats['all_calls_ok'],f'{uid}/{side} reference error {stats}')
            rows.append((uid,side,sum(stats['status'].values())))
    return rows
