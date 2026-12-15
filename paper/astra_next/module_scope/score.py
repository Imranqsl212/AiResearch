"""Separate selected paths, fixed-file submissions and routing with a no-change fallback."""
import argparse
import ast
from collections import Counter
import gzip
import json
from pathlib import Path

from .context import HERE, ELIGIBLE, sources
from .plan import PROFILES_USED, PREFIX, plan, verify_times, file_map, ARMS
from ..record import check, finished, RUNS, create, dump
from ..interfaces import parse
from ..transfer.checks import corpus, source_index
from ..transfer.grade import Bank, grade, score_all
from ..transfer.score import aggregate, select, effective

STAGES = ('masked','raw','posterior','confirmed')
KEYS = ('uid','start','producer','view','n','confirmation')


def locate(row,end):
    m = row['meta']
    u,i = m['uid'],m['revision']
    mapping = file_map(u,i,m['order'])
    picked = parse(end,labels=tuple(mapping))
    truth = sources()[u]['revisions'][i]['target']
    required, = [k for k,v in mapping.items() if v==truth]
    return dict(m,trial_id=row['trial_id'],choices=len(mapping),expected=required,chosen=picked,
                selected=mapping.get(picked),correct=picked==required)


def path_summary(rows):
    units = {}
    for x in rows:
        key = x['uid']+'-'+str(x['revision'])
        info = units.setdefault(key,{})
        check(x['order'] not in info, 'duplicate location')
        info[x['order']] = x
    check(len(rows)==22 and len(units)==12, 'missing paths')
    dual = [r for r in units.values() if len(r)==2]
    check(len(dual)==10 and all(set(r)=={'asc','desc'} for r in dual), 'unpaired choices')
    single = [r for r in rows if r['choices']==1]
    totals = dict(trivial=len(single), trivial_hits=sum(z['correct'] for z in single),
                  multicandidate=len(dual)*2, hits=sum(x['correct'] for r in dual for x in r.values()),
                  revisions=len(dual), both=sum(all(x['correct'] for x in r.values()) for r in dual),
                  stable=sum(r['asc']['selected'] is not None and r['asc']['selected']==r['desc']['selected'] for r in dual),
                  invalid=sum(r['chosen'] is None for r in rows))
    return dict(totals=totals,units=units)


def destination(row,end):
    answer = parse(end,'fence')
    if answer is None:
        return 'malformed'
    if answer=='KEEP':
        return 'keep'
    try:
        tree = ast.parse(answer)
    except (ValueError,SyntaxError,RecursionError,TypeError,OverflowError):
        return 'syntax'
    names = [n.name for n in tree.body if isinstance(n,ast.FunctionDef)]
    u = row['meta']['uid']
    if len(names)!=1:
        return 'not_one_function'
    if names[0]==corpus()[u][0]['entry']:
        return 'target'
    module = sources()[u]['installed'][row['meta']['start']]
    existing = {n.name for n in ast.parse(module).body if isinstance(n,ast.FunctionDef)}
    return 'neighbor' if names[0] in existing else 'unknown_name'


def route(grades,locations,order):
    selected = []
    for g in grades:
        u,s = g['uid'],g['start']
        record = locations[u+'-'+str(source_index(u,s))][order]
        if record['correct']:
            selected.append(g)
        else:
            # No module reaches the implementation service on this route.
            selected.append(dict(g,valid=False,kind='not_sent',joint=None))
    return selected


def view(rows):
    overall = {}
    for key in STAGES:
        subset = select(rows,view=key)
        cells = Counter(g['kind'] for g in subset)
        overall[key] = dict(guarded=aggregate(subset),strict=aggregate(subset,guard=False),
                            delivery=dict(cells))
        if key in ('raw','posterior'):
            for n in (1,9):
                overall[key][str(n)] = aggregate(select(subset,n=n))
    return overall


def summarize(paths,edits,original):
    selected = path_summary(paths)
    def key(r):
        return tuple(r[k] for k in KEYS)
    parent = [r for r in original if r['mode']=='edit' and r['uid'] in ELIGIBLE and
              (r['view'],r['n'],r['confirmation']) in ARMS]
    expected = {(u,s,p,*arm) for u in ELIGIBLE for s in range(2) for p in range(2) for arm in ARMS}
    check(len(parent)==len(edits)==len(expected)==84 and
          set(map(key,parent))==set(map(key,edits))==expected, 'unbalanced modules')
    short = {key(g):g for g in parent}
    transitions = Counter()
    for g in edits:
        v = g['view']
        before,after = effective(short[key(g)]),effective(g)
        label = ('neither' if before==after is None else 'same' if before==after else 'lost' if after is None
                 else 'gained' if before is None else 'changed')
        transitions[v+'_'+label] += 1
    series = {'excerpt':parent,'open':edits}
    for order in ('asc','desc'):
        series[order] = route(edits,selected['units'],order)
    return dict(location=selected, targeting=dict(Counter(g['destination'] for g in edits)),
                transitions=dict(transitions), results={k:view(v) for k,v in series.items()},
                projects={u:{k:view(select(v,uid=u)) for k,v in series.items()} for u in ELIGIBLE})


def run(root=None):
    last = verify_times()
    originals = score_all()['profiles']
    bank = Bank(root,HERE/'executions.json.gz')
    profiles = {}
    all_grades = {}
    for k in PROFILES_USED:
        _,pairs = finished(RUNS/(PREFIX+k))
        paths,edits = [],[]
        for (row,end),planned in zip(pairs,plan(k),strict=True):
            check({field:row[field] for field in planned}==planned, 'prompt or plan drift')
            if row['meta']['mode']=='locate':
                paths.append(locate(row,end))
            else:
                edits.append(dict(grade(row,end,bank),destination=destination(row,end)))
        profiles[k] = summarize(paths,edits,originals[k])
        all_grades[k] = edits
    data = dict(last=last,executions=bank.close(),profiles=profiles)
    summary = HERE/'summary.json'
    archive = HERE/'grades.json.gz'
    encoded = (dump(all_grades)+'\n').encode()
    if root:
        create(archive,gzip.compress(encoded,mtime=0))
        create(summary,json.dumps(data,sort_keys=True,indent=2)+'\n')
    check(gzip.decompress(archive.read_bytes())==encoded, 'grades drift')
    check(data==json.loads(summary.read_bytes()), 'summary drift')
    return data


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute-in',type=Path,help='Opt in to the same isolated macOS grading as transfer')
    out = run(p.parse_args().execute_in)
    for profile,data in out['profiles'].items():
        print(profile,data['location']['totals'],data['targeting'])
        print('Open file, explicit order',data['results']['open']['confirmed']['guarded'])
