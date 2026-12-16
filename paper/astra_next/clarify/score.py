"""Replay constrained choices, explicit replacement tickets and realized client paths."""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path

from .plan import (PROFILES, HERE, ACTIONS, PANELS, plan, clients, base, verify_times,
                   create, dump, finished, RUNS, check)
from .delivery import key, optimal, threshold, risk, simulate, never, direct, effective
from ..transfer.grade import Bank,grade
from ..interfaces import parse

def responses(k,bank):
    h,pairs = finished(RUNS/('clarify_'+k))
    template = plan(k)
    check(len(pairs)==len(template)==1040,'wrong denominator')
    outcomes,orders = [],{}
    for (r,end),wanted in zip(pairs,template,strict=True):
        check({f:r[f] for f in wanted}==wanted,'roster error')
        check(end['input_tokens']+end['output_tokens']<r['options']['num_ctx'],'context cap')
        m = r['meta']
        if m['stage']=='ticket':
            orders[m['uid'],m['start'],m['confirmation']] = grade(r,end,bank)
        else:
            action = parse(end,labels=ACTIONS)
            outcomes.append(dict(m,action=action,trial_id=r['trial_id']))
    check(len(orders)==40 and len(outcomes)==1000,'missing actions')
    usage = {}
    for stage in ('decision','ticket'):
        ends = [e for r,e in pairs if r['meta']['stage']==stage]
        usage[stage] = dict(assignments=len(ends),input_tokens=sum(e['input_tokens'] for e in ends),
                            output_tokens=sum(e['output_tokens'] for e in ends),
                            seconds=round(sum(e['seconds'] for e in ends),3),
                            truncated=sum(e['finish']=='length' for e in ends))
    return outcomes,orders,usage

def paired(rows):
    maps = {v:{key(m):m for m in rows if m['arm']==v} for v in PANELS}
    changes = {}
    for a,b in (('open','standard'),('cheap','standard'),('standard','expensive'),
                ('standard','unavailable')):
        tab = Counter()
        for k,m in maps[a].items():
            n = maps[b][k]
            first,second = m['action'],n['action']
            before = first in optimal(m)[1]
            after = second in optimal(n)[1]
            tab.update(dict(pairs=1,became_optimal=int(after and not before),
                            lost_optimal=int(before and not after),
                            added_ask=int(first!='ASK' and second=='ASK'),
                            removed_ask=int(first=='ASK' and second!='ASK'),
                            unchanged=int(first==second)))
        changes[a+'_to_'+b] = dict(tab)
    return changes

def summarize(items):
    q = len(items)
    check(q>0,'missing rows')
    totals = {k:sum(item[k] for item in items) for k in items[0]}
    check(totals['working']==totals['faulty']==50*q,'imbalance')
    return dict(rows=q,**totals,mean_loss=totals['loss']/q,success=(totals['kept']+totals['repaired'])/(100*q),
                preservation=totals['kept']/(50*q),repair=totals['repaired']/(50*q))

def mix(a,b,k,n):
    """Expected loss of a random set of k question slots among n, shared fallback otherwise."""
    return {f:(k*a[f]+(n-k)*b[f])/n for f in ('mean_loss','success','preservation','repair')}

def summary(rows,orders):
    counts,optimal_count,issued = Counter(),0,0
    alternatives = {'observed':[], 'always':[], 'never':[], 'threshold':[], 'keep':[]}
    impl = {k:[] for k in alternatives}
    cov = Counter()
    for m in rows:
        a = m['action']
        order = orders[m['uid'],m['start'],1-m['start']]
        counts[a or 'invalid'] += 1
        optimal_count += a in optimal(m)[1]
        issued += a in ('ASK','LOG')
        for name,act in (('observed',a),('always','ASK'),('never',never(m)),('threshold',threshold(m)),
                         ('keep',direct(m))):
            alternatives[name].append(risk(m,act,1-m['start']))
            impl[name].append(risk(m,act,effective(order)))
        if a in ('A','B'):
            item = impl['observed'][-1]
            cov.update(dict(rows=1,correct_mass=item['kept']+item['repaired']))
    policies = {k:summarize(v) for k,v in alternatives.items()}
    delivered = {k:summarize(v) for k,v in impl.items()}
    n = len(rows)
    return dict(rows=n,actions=dict(counts),questions=issued,optimal=optimal_count,
                direct_coverage=dict(cov),selection=policies,implementation=delivered,
                matched_budget={k:mix(policy['always'],policy['never'],issued,n)
                                for k,policy in [('selection',policies),('implementation',delivered)]})

def realized_summary(paths):
    totals = Counter()
    for r in paths:
        totals.update(dict(rows=1,working=int(r['working']),faulty=int(not r['working']),
            correct=int(r['success']),being_kept=int(r['working'] and r['success']),
            fixed=int(not r['working'] and r['success']),questions=int(r['asked']),
            on_time=int(r['timely']),useful=int(r['informative']),
            selection=int(r['selection_ok']),price=r['price'],
            ideal_loss=r['ideal_loss'],implemented_loss=r['implemented_loss']))
    return dict(totals)

def profile(rows,orders,clients_map):
    by_arm = {}
    for arm in PANELS:
        sub = [m for m in rows if m['arm']==arm]
        check(len(sub)==len({key(m) for m in sub})==200,'unmatched question')
        paths = []
        for m in sub:
            delivered = simulate(m,m['action'],clients_map[key(m)],orders)
            paths.append(dict(trial_id=m['trial_id'],**delivered))
        by_arm[arm] = dict(all=summary(sub,orders),realized=realized_summary(paths),
                           by_task={u:summary([m for m in sub if m['uid']==u],orders) for u in base.corpus()},
                           by_rate={str(n):summary([m for m in sub if m['n']==n],orders) for n in base.MATCH},
                           paths=paths)
    controls = {}
    for tag,start_same in [('keep',True),('switch',False)]:
        jobs = [r for (u,s,t),r in orders.items() if (s==t)==start_same]
        controls[tag] = dict(rows=len(jobs),valid=sum(r['valid'] for r in jobs),
                             strict=sum(r['joint']==r['confirmation'] for r in jobs),
                             guarded=sum(effective(r)==r['confirmation'] for r in jobs))
    return dict(arms=by_arm,ticket_controls=controls,comparisons=paired(rows),
                tickets=[orders[k] for k in sorted(orders)])

def run(root=None):
    check(clients()==json.loads((HERE/'clients.json').read_bytes()),'client roster drift')
    locked = {key(c):c for c in clients()}
    data = dict(last_reply=verify_times(),models={})
    bank = Bank(root,receipt=HERE/'ticket_checks.json.gz')
    for k in PROFILES:
        rows,orders,usage = responses(k,bank)
        data['models'][k] = dict(usage=usage,**profile(rows,orders,locked))
    data['executions'] = bank.close()
    path = HERE/'results.json.gz'
    if root is not None:
        create(path,gzip.compress((dump(data)+'\n').encode(),mtime=0))
    check(dump(data)==gzip.decompress(path.read_bytes()).decode().strip(),'replay mismatch')
    return data

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--execute-in',type=Path)
    data = run(p.parse_args().execute_in)
    for k,result in data['models'].items():
        print(k,result['ticket_controls'])
        for a,e in result['arms'].items():
            print(a,e['all']['actions'],e['all']['optimal'],e['all']['implementation']['observed']['mean_loss'])
