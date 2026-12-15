"""Prospective replay of deployment rules on fixed deliveries. No model calls or code execution."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from ..record import ROOT,RUNS,dump,create,check,finished
from ..transfer import grade
from ..transfer.checks import corpus,excerpt,wrapped
from ..transfer.score import aggregate,select,effective,weights
from ..interfaces import parse
from .rules import read,decide,screen,compatibility

HERE = Path(__file__).resolve().parent
VIEWS = ('masked','raw','count','posterior')

def key(m):
    return m['uid'],m['start'],m['producer'],m['view'],m['n']

def inspect(row,end,bank):
    """Construct an admission observation using the diagnostic call and no hidden expected outputs."""
    m = row['meta']
    uid,s = m['uid'],m['start']
    before = corpus()[uid][0]['files'][s]
    arguments = read(row['prompt'],None).arguments
    def result(source,kwargs):
        return bank(wrapped(uid,source),[arguments,kwargs])
    original = result(before,{})
    check(original['status']=='ok','installed function failed')
    e = read(row['prompt'],original['output'])
    answer = parse(end,'fence')
    source = excerpt(uid,s,answer) if answer is not None else None
    if source is None or source==before:
        return e,'no_change','no_change'
    returned = result(source,{})
    opt = corpus()[uid][1].get('option')
    inputs = [{opt['name']:v} for v in opt['values']] if opt else []
    initial,proposed = ([result(src,x) for x in inputs] for src in (before,source))
    return e,screen(e,returned),compatibility(e,returned,initial,proposed)

def replace(g,apply):
    return dict(g,joint=effective(g) if apply else g['start'],valid=True,
                kind=g['kind'] if apply and g['valid'] else 'keep')

def counterfactual(g,e,visible,options):
    check(e.same==(g['start']==g['producer']) and e.matches==g['n'],'public evidence differs')
    simple,extended = visible=='pass',options=='pass'
    check(not extended or simple,'nesting')
    if effective(g)==1-g['start']:
        check(extended,'successful repair lost by necessary condition')
    return {
        'delivery':replace(g,True),
        'visible':replace(g,simple),
        'overrides':replace(g,extended),
        'overrides_likely':replace(g,extended and decide(e,6)),
        'overrides_strong':replace(g,extended and decide(e,9)),
        'keep':replace(g,False),
    }

def views(groups):
    all_summary = {k:aggregate(group) for k,group in groups.items()}
    project_summary = {u:{k:aggregate(select(group,uid=u)) for k,group in groups.items()}
                       for u in corpus()}
    return dict(all=all_summary,projects=project_summary)

def evaluate(rows,pairs,bank):
    files = {r['trial_id']:(r,e) for r,e in pairs if r['meta']['mode']=='edit'}
    all_views,actions = {},[]
    for view in VIEWS:
        raw = select(rows,mode='edit',view=view)
        groups = {}
        tally = Counter()
        for g in raw:
            row,end = files[g['trial_id']]
            e,visible,options = inspect(row,end,bank)
            applied = counterfactual(g,e,visible,options)
            for k,v in applied.items():
                groups.setdefault(k,[]).append(v)
            a,b = weights(g)
            tally[visible] += 1
            if visible!=options:
                tally[options] += 1
            if options!='pass' and g['kind']=='change' and g['joint'] is None:
                tally['failed_edits_intercepted'] += 1
                tally['saved_working_mass'] += a
            actions.append(dict(trial_id=g['trial_id'],visible=visible,options=options,
                                posterior_switch=e.switch_tenths))
        data = views(groups)
        baseline = data['all']['delivery']
        for k in ('visible','overrides'):
            now = data['all'][k]
            check(now['repaired_mass']==baseline['repaired_mass'],'repair difference')
            check(now['kept_mass']>=baseline['kept_mass'],'harm')
        check(data['all']['overrides']['kept_mass']-baseline['kept_mass']==tally['saved_working_mass'],
              'interception identity')
        all_views[view] = dict(data,diagnostics=dict(tally))
    return dict(arms=all_views,decisions=actions)

def orders(rows,decisions,tickets):
    """A replay of a coordinator dispatching the measured tickets. No counterfactual model sends."""
    lookups = {(g['uid'],g['start'],g['confirmation']):g for g in tickets}
    scores = {v['trial_id']:v['posterior_switch'] for v in decisions}
    result = {}
    for arm in VIEWS:
        groups,counts = {},Counter()
        by_mode = {m:{key(g):g for g in select(rows,mode=m,view=arm)} for m in ('one','pair')}
        for g in select(rows,mode='edit',view=arm):
            s = g['start']
            job = lookups[g['uid'],s,1-s]
            v = scores[g['trial_id']]
            switch = {'pair':effective(by_mode['pair'][key(g)])!=s,
                      'one':effective(by_mode['one'][key(g)])!=s,
                      'copy':g['producer']!=s,'always':True,'keep':False,
                      'likely':v>=6,'strong':v>=9}
            for name,change in switch.items():
                counts[name] += int(change)
                if change:
                    applied = dict(g,valid=True,kind=job['kind'],joint=effective(job))
                else:
                    applied = replace(g,False)
                groups.setdefault(name,[]).append(applied)
        result[arm] = dict(views(groups),change_orders=dict(counts))
    return result

def run(tickets=False):
    data = grade.score_all()['profiles']
    bank = grade.Bank()
    if tickets:
        from ..clarify import score as cscore
        jobs = cscore.run()['models']
    summary = {}
    for k,rows in data.items():
        h,pairs = finished(RUNS/('transfer_'+k))
        filtered = evaluate(rows,pairs,bank)
        if tickets:
            summary[k] = orders(rows,filtered['decisions'],jobs[k]['tickets'])
        else:
            summary[k] = filtered
    return summary

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--tickets',action='store_true')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    result = run(args.tickets)
    target = HERE/('order_replay.json.gz' if args.tickets else 'filter_replay.json.gz')
    if args.write:
        create(target,gzip.compress((dump(result)+'\n').encode(),mtime=0))
    check(json.loads(gzip.decompress(target.read_bytes()))==result,'rule comparison mismatch')
    for k,v in result.items():
        raw = v['raw'] if args.tickets else v['arms']['raw']
        print(k,{tag:[val['preservation'],val['repair']] for tag,val in raw['all'].items()})
