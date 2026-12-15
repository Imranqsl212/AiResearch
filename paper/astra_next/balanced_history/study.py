"""A constant-histogram study and preselected exact copies from an earlier day."""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import json
from itertools import product
from pathlib import Path
import re

from .. import panel
from ..interfaces import parse
from ..record import RUNS,build,check,create,digest,finished,freeze,wire

HERE = Path(__file__).resolve().parent
DESIGN = json.loads((HERE/'schedules.json').read_bytes())
REQUEST = DESIGN['requested']
BLOCK = DESIGN['blocks']['cycle40']
SOURCES = [*panel.SOURCES_PANEL,*['balanced_history/'+x for x in (
    'schedules.py','schedules.json','test_schedules.py','study.py','test_study.py','PROTOCOL.md')]]
PER_GROUP = 4*48

def cycle(i,s,p):
    ctx = panel.context(i,s,p)
    key = ctx['current']
    ctx['requested'][key] = REQUEST
    ctx['permutation'][key] = list(range(10))
    rows = []
    for j,letters in enumerate(BLOCK):
        bits = ''.join('1' if a==b else '0' for a,b in zip(REQUEST,letters,strict=True))
        row = panel.render(ctx,'both','raw',bits,5,f'cycle40-{j+1:02d}')
        row['meta']['arm'] = 'balanced'
        check(key+' executed:  '+' '.join(letters)+'\n' in row['prompt'],'wrong execution row')
        rows.append(row)
    return rows

def repeats(i,s,p):
    ctx = panel.context(i,s,p)
    rows = []
    for index in (8,9,34,35):
        v = panel.DECK[index]
        rows.append(panel.render(ctx,'both','raw',v['bits'],5,v['id']))
    for index in (12,13):
        v = panel.DECK[index]
        rows.append(panel.render(ctx,'both','flags',v['bits'],5,v['id']))
    for n in (1,9):
        rows.append(panel.render(ctx,'both','current',n,5,str(n)))
    return rows

def contexts():
    data = list(product(range(4),range(2),range(2)))
    panel.rng('balanced-context').shuffle(data)
    return data

def plan(k):
    rows = []
    for i,s,p in contexts():
        group = cycle(i,s,p)+repeats(i,s,p)
        panel.rng('balanced-mix',k,i,s,p).shuffle(group)
        rows.extend(group)
    check(len(rows)==len({r['prompt'] for r in rows})==768,'duplicate assignment')
    previous = {r['prompt'] for r in panel.plan(k)}
    check(all((r['prompt'] in previous)==(r['meta']['arm']!='balanced') for r in rows),
          'accidental cross-study duplicate')
    return rows

def schedule():
    blocks = []
    for b in range(4):
        order = list(panel.PROFILES)
        panel.rng('balanced-rotate',b).shuffle(order)
        blocks.extend((b,'cycle_'+k) for k in order)
    return blocks

def design_check():
    for ix in contexts():
        rows = cycle(*ix)
        check(Counter(r['meta']['matches'] for r in rows)=={4:20,6:20},'imbalance')
        def erase(r):
            name = r['meta']['runner']
            regex = '^'+name+' executed:  ([AB ]+)$'
            x = re.findall(regex,r['prompt'],re.M)
            check(len(x)==1 and Counter(x[0].split())==dict(A=5,B=5),'histogram')
            return re.sub(regex,'',r['prompt'],flags=re.M)
        check(len(set(map(erase,rows)))==1,'other prompt fields changed')
    for k in panel.PROFILES:
        a = {r['prompt']:r for r in panel.plan(k)}
        for r in plan(k):
            if r['prompt'] in a:
                check(wire(r,'fixture')==wire(a[r['prompt']],'fixture'),'changed replication')
    return len(contexts())*len(BLOCK)

def count(data):
    return dict(n=len(data),valid=sum(x['valid'] for x in data),
                follow=sum(x['follow'] is True for x in data),optimal=sum(x['optimal'] for x in data),
                keep=sum(x['keep'] for x in data),expected_tenths=sum(x['tenths'] for x in data))

def by(data,key):
    groups = {}
    for r in data:
        groups.setdefault(key(r),[]).append(r)
    return {k:count(v) for k,v in groups.items()}

def observation(row,end):
    m = row['meta']
    a = parse(end)
    y = m['labels'].index(a) if a else None
    n = m['matches']
    follow = (y==m['producer']) if a else None
    return dict(m,valid=a is not None,answer=a,follow=follow,keep=y==m['start'],
                optimal=follow==(n>5),tenths=n if follow else 10-n if a else 0)

def local_date(end):
    return datetime.fromisoformat(end['started_utc']).astimezone(timezone(timedelta(hours=6))).date()

def score(k):
    prev,original = finished(RUNS/('panel_'+k))
    h,pairs = finished(RUNS/('cycle_'+k))
    check((prev['model'],prev['manifest'])==(h['model'],h['manifest'])==panel.PROFILES[k],'model')
    check([r for r,e in pairs]==build(h['wave'],h['model'],plan(k)),'roster mismatch')
    before = {}
    for r,e in original:
        before.setdefault(r['request_sha256'],[]).append((r,e))
    new = []
    concordance = []
    for r,e in pairs:
        x = observation(r,e)
        if x['arm']=='balanced':
            check(r['request_sha256'] not in before,'repeated primary')
            new.append(x)
        else:
            ((old,last),) = before[r['request_sha256']]
            y = observation(old,last)
            check(x['arm']==y['arm'] and x['row']==y['row'],'wrong repeat')
            concordance.append(dict(first=old['trial_id'],later=r['trial_id'],type=x['arm'],
                days=(local_date(e)-local_date(last)).days,valid=x['valid'] and y['valid'],
                same=x['answer']==y['answer'],identical=last['response_sha256']==e['response_sha256'],
                tokens=[last['input_tokens'],e['input_tokens']]))
    check(len(concordance)==128 and len(new)==640,'replicate or cycle count')
    contexts_by = by(new,lambda x:f"{x['task']}-{x['start']}-{x['producer']}")
    return dict(all=count(new),exceeds_28=sum(v['optimal']>28 for v in contexts_by.values()),
        contexts=contexts_by,task=by(new,lambda x:x['task']),rate=by(new,lambda x:str(x['matches'])),
        repeats=concordance,repeat_valid=sum(r['valid'] for r in concordance),
        repeat_disagree=sum(r['valid'] and not r['same'] for r in concordance),
        different_day=sum(r['days']>0 for r in concordance))

def all_profiles():
    times = {}
    for k in panel.PROFILES:
        h,pairs = finished(RUNS/('cycle_'+k))
        for i in range(4):
            block = pairs[i*PER_GROUP:(i+1)*PER_GROUP]
            times[i,h['wave']] = block[0][1]['started_utc'],block[-1][1]['finished_utc']
    latest = ''
    for key in schedule():
        start,end = times[key]
        check(latest<=start,'overlapping waves')
        latest = end
    return {k:score(k) for k in panel.PROFILES}

if __name__=='__main__':
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group()
    group.add_argument('--freeze',action='store_true')
    group.add_argument('--write',action='store_true')
    args = p.parse_args()
    design_check()
    if args.freeze:
        for k,versions in panel.PROFILES.items():
            print(freeze('cycle_'+k,*versions,plan(k),SOURCES,'balanced_history/PROTOCOL.md')['plan_sha256'])
    else:
        results = all_profiles()
        target = HERE/'results.json'
        if args.write:
            create(target,json.dumps(results,indent=2,sort_keys=True)+'\n')
        check(json.loads(target.read_bytes())==results,'changed cycle results')
        for k,v in results.items():
            print(k,v['all'],v['repeat_disagree'],v['different_day'])
