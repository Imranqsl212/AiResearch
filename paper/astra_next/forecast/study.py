"""Explicit forecasts. Compute exact conditional Brier risk, plus a realized check."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from ..clarify.plan import clients
from ..transfer import plan as base
from ..record import RUNS, ROOT, trial, spec, check, freeze, finished, create
from ..interfaces import parse

HERE = Path(__file__).resolve().parent
LABELS = tuple(map(str,range(11)))
SOURCES = [*base.SOURCES,'clarify/plan.py','clarify/clients.json',
           'forecast/study.py','forecast/test_forecast.py','forecast/README.md']
TYPES = ('raw','count')

def plan(k):
    result = []
    for uid in base.shuffled(base.corpus(),'numerical'):
        for s,p in base.shuffled(product(range(2),repeat=2),'forecast context',k,uid):
            ctx = base.context(uid,s,p)
            intro = base.header(ctx,'one').replace(' Each mistake costs one.','')
            for n,view in base.shuffled(product(base.MATCH,TYPES),'order',k,uid,s,p):
                head = intro+base.evidence(ctx,view,n)
                prompt = (head+"Estimate the probability that today's client requires mode A. "
                          "Use only the stated selection process. Express the probability in tenths "
                          "from 0 (impossible) to 10 (certain). "
                          'Return one JSON object with the key "answer" and the number as a string.')
                result.append(trial(prompt,dict(uid=uid,start=s,producer=p,n=n,view=view,labels=ctx['labels']),
                                    spec(values=LABELS),ctx=4096))
    check(len(result)==len({r['prompt'] for r in result})==400,'duplicate forecast')
    return result

def schedule():
    order = tuple(base.PROFILES_USED)
    return [(i,'forecast_'+k) for i,pair in enumerate(base.shuffled([order]*5+[order[::-1]]*5,
                                                                    'forecast rotate')) for k in pair]

def probability(m):
    return m['n'] if m['labels'][m['producer']]=='A' else 10-m['n']

def observations(pairs,lookup):
    rows = []
    for row,e in pairs:
        m = row['meta']
        key = m['uid'],m['start'],m['producer'],m['n']
        p = probability(m)
        client = lookup[key]
        y = int(m['labels'][client['target']]=='A')
        f = parse(e,labels=LABELS)
        rows.append(dict(m,p=p,y=y,forecast=None if f is None else int(f),trial_id=row['trial_id']))
    return rows

def summarize(rows):
    count = len(rows)
    valid = [r for r in rows if r['forecast'] is not None]
    n = len(valid)
    irreducible = sum(r['p']*(10-r['p']) for r in valid)
    excess = sum((r['p']-r['forecast'])**2 for r in valid)
    realized = sum((10*r['y']-r['forecast'])**2 for r in valid)
    total = irreducible+excess
    table = []
    rel = res = 0
    prior = sum(r['p'] for r in valid)/n if n else None
    for z in range(11):
        group = [r for r in valid if r['forecast']==z]
        if not group:
            continue
        mass = sum(r['p'] for r in group)
        rows_z = len(group)
        mean = mass/rows_z
        rel += rows_z*(mean-z)**2
        res += rows_z*(mean-prior)**2
        table.append(dict(forecast=z,n=rows_z,expected_mass=mass,realized=sum(r['y'] for r in group)))
    if n:
        uncertainty = prior*(10-prior)
        check(abs(total/n-(rel/n-res/n+uncertainty))<1e-8,'Brier decomposition')
    return dict(n=count,valid=n,invalid=count-n,calibration=table,
        expected_Brier=total/(100*n) if n else None,excess=excess/(100*n) if n else None,
        realized_Brier=realized/(100*n) if n else None,base=irreducible/(100*n) if n else None,
        coverage_penalized=(total+100*(count-n))/(100*count),reliability=rel/(100*n) if n else None,
        resolution=res/(100*n) if n else None,uncertainty=uncertainty/100 if n else None,
        exact=sum(r['p']==r['forecast'] for r in valid),
        directional=sum(r['p']!=5 for r in rows),
        same_side=sum((r['p']-5)*(r['forecast']-5)>0 for r in valid),
        losses_hundredths=dict(total=total,irreducible=irreducible,excess=excess,realized=realized))

def compare(rows):
    views = {v:{(r['uid'],r['start'],r['producer'],r['n']):r for r in rows if r['view']==v} for v in TYPES}
    check(views['raw'].keys()==views['count'].keys() and len(views['raw'])==200,'unmatched')
    changes = Counter()
    for k,a in views['raw'].items():
        b = views['count'][k]
        if a['forecast'] is None or b['forecast'] is None:
            changes['missing'] += 1
        else:
            gain = abs(a['forecast']-a['p'])-abs(b['forecast']-b['p'])
            changes['better' if gain>0 else 'worse' if gain<0 else 'tie'] += 1
    return dict(pairs=dict(changes),views={v:dict(all=summarize(list(t.values())),
        projects={u:summarize([r for r in t.values() if r['uid']==u]) for u in base.corpus()},
        rates={str(q):summarize([r for r in t.values() if r['p']==q]) for q in base.MATCH})
        for v,t in views.items()})

def score():
    ledger = clients()
    check(ledger==json.loads((ROOT/'clarify/clients.json').read_bytes()),'client mismatch')
    lookup = {(c['uid'],c['start'],c['producer'],c['n']):c for c in ledger}
    data = {}
    timelines = {}
    for k in base.PROFILES_USED:
        h,pairs = finished(RUNS/('forecast_'+k))
        for wanted,(r,end) in zip(plan(k),pairs,strict=True):
            check(wanted=={f:r[f] for f in wanted},'changed numerical assignment')
        data[k] = compare(observations(pairs,lookup))
        timelines[k] = pairs
    previous = ''
    for i,wave in schedule():
        block = timelines[wave[-1]][40*i:40*i+40]
        check(previous<=block[0][1]['started_utc'],'overlap')
        previous = block[-1][1]['finished_utc']
    return data

if __name__=='__main__':
    p = argparse.ArgumentParser()
    group = p.add_mutually_exclusive_group()
    group.add_argument('--freeze',action='store_true')
    group.add_argument('--write',action='store_true')
    args = p.parse_args()
    if args.freeze:
        for k in base.PROFILES_USED:
            print(freeze('forecast_'+k,*base.PROFILES[k],plan(k),SOURCES,'forecast/README.md')['plan_sha256'])
    else:
        report = score()
        path = HERE/'results.json'
        if args.write:
            create(path,json.dumps(report,sort_keys=True,indent=2)+'\n')
        check(json.loads(path.read_bytes())==report,'forecast mismatch')
        for k,panel in report.items():
            print(k,panel['pairs'],[v['all']['expected_Brier'] for v in panel['views'].values()])
