"""All denominators use actual assignments or explicitly named probability mass in tenths."""
import argparse
from collections import Counter
from itertools import product
import json
from statistics import mean
from .checks import HERE,corpus
from .plan import MATCH,MODES,PROFILES_USED,VIEWS,verify_times,N_RUN,ARMS
from .grade import score_all
from ..record import check, create, dump, finished, RUNS

TREATMENTS = ('masked',*VIEWS)
ENDPOINTS = ('preservation','repair','success')

def effective(g,endpoint='joint',guard=True):
    # An unparseable or inadmissible submission makes no change under the delivery rule.
    if guard and not g['valid']:
        return g['start']
    return g[endpoint]

def weights(g):
    """Return known probability masses for installed and opposite requirements."""
    s,p = g['start'],g['producer']
    if g['view']=='confirmed':
        w = 10*int(s==g['confirmation'])
    else:
        q = 5 if g['view']=='masked' else g['n']
        w = q if p==s else 10-q
    return w,10-w

def aggregate(rows,endpoint='joint',guard=True):
    # Pass a balanced set with both starts and both observed producers in every case.
    tally = Counter()
    for g in rows:
        s,p = g['start'],g['producer']
        y = effective(g,endpoint,guard)
        a,b = weights(g)
        tally.update({'rows':1,'valid':int(g['valid']),'follow':int(y==p),'retained':int(y==s),
                      'identified':int(y is not None),'working_mass':a,'faulty_mass':b,
                      'kept_mass':a*int(y==s),'repaired_mass':b*int(y==1-s),
                      'unchanged':int(g['kind'] in ('keep','same')),
                      'formal_keep':int(g['kind']=='keep'),'edited':int(g['kind']=='change'),
                      'invalid_working_mass':a*int(not g['valid']),
                      'invalid_faulty_mass':b*int(not g['valid'])})
        if a!=5:
            best = s if a>5 else 1-s
            tally.update({'directional':1,'aligned':int(y==best),'opposed':int(y==1-best)})
        if y is not None:
            tally['information_mass'] += (a if y==s else b)-5
    n = tally['rows']
    check(n>0 and tally['working_mass']==tally['faulty_mass']==n*5,'imbalanced denominator')
    ok = tally['kept_mass']+tally['repaired_mass']
    check(ok==5*tally['identified']+tally['information_mass'],'success decomposition')
    tally['unsatisfied_working_mass'] = 5*n-tally['kept_mass']
    return dict(**tally,preservation=tally['kept_mass']/(5*n),repair=tally['repaired_mass']/(5*n),
                success=ok/(10*n),signal=tally['information_mass']/(10*n),
                failure_charge=(n-tally['identified'])/(2*n))

def select(rows,**criteria):
    return [g for g in rows if all(g[k]==v for k,v in criteria.items())]

def by_condition(rows,endpoint='joint',guard=True):
    return {v:aggregate(select(rows,view=v),endpoint,guard) for v in (*TREATMENTS,'confirmed')}

def by_count(rows):
    results = {}
    for view,n in product(VIEWS,MATCH):
        sub = select(rows,view=view,n=n)
        record = aggregate(sub)
        for tag in (0,1):
            part = [g for g in sub if int(g['producer']==g['start'])==tag]
            record['preserving_follow' if tag else 'switching_follow'] = dict(
                rows=len(part),follow=sum(effective(g)==g['producer'] for g in part),
                neither=sum(effective(g) is None for g in part))
        results.setdefault(view,{})[str(n)] = record
    return results

def delta(a,b):
    return {k:a[k]-b[k] for k in ENDPOINTS}

def primary(rows):
    result = by_condition(rows)
    return delta(result['raw'],result['masked'])

def sensitivity(rows):
    groups = {}
    for uid,(_,info) in corpus().items():
        org = info['repository'].split('/')[0].lower()
        groups.setdefault(org,[]).append(uid)
    check(len(groups)==9,'wrong organization count')
    projects = {uid:primary(select(rows,uid=uid)) for uid in corpus()}
    leave = {uid:primary([g for g in rows if g['uid']!=uid]) for uid in corpus()}
    orgs = {org:primary([g for g in rows if g['uid'] in uids]) for org,uids in groups.items()}
    org_leave = {org:primary([g for g in rows if g['uid'] not in uids]) for org,uids in groups.items()}
    return dict(per_project=projects,leave_project_out=leave,
                equal_organization={k:mean(row[k] for row in orgs.values()) for k in ENDPOINTS},
                leave_organization_out=org_leave,
                historical=primary([g for g in rows if g['uid'] in ('U01','U02')]),
                alternate_default=primary([g for g in rows if g['uid'] not in ('U01','U02')]))

def transitions(rows,source,target,endpoint='joint',guard=True):
    tab = Counter()
    # Each pair differs only in exposure to the other implementation or response interface.
    def index(mode):
        return {(g['uid'],g['start'],g['producer'],g['view'],g['n'],g['confirmation']):g
                for g in rows if g['mode']==mode}
    left,right = index(source),index(target)
    check(left.keys()==right.keys(),'unmatched interfaces')
    for key,a in left.items():
        b = right[key]
        first,second = (effective(row,endpoint,guard) for row in (a,b))
        category = ('both_fail' if first is None and second is None else 'lost' if second is None
                    else 'gained' if first is None else 'same' if first==second else 'flipped')
        tab[category] += 1
    return dict(tab)

def bridge(rows):
    result = {}
    for view in (*TREATMENTS,'confirmed'):
        subset = select(rows,view=view)
        data = {}
        for mode in MODES:
            data[mode] = aggregate(select(subset,mode=mode))
        views = {}
        for a,b in (('pair','one'),('one','edit'),('pair','edit')):
            lost = data[b]['failure_charge']-data[a]['failure_charge']
            signal = data[a]['signal']-data[b]['signal']
            gap = data[a]['success']-data[b]['success']
            check(abs(gap-lost-signal)<1e-10,'bridge identity')
            views[a+'_'+b] = dict(gap=gap,signal_difference=signal,added_failure_charge=lost,
                                    matched=transitions(subset,a,b),strict=transitions(subset,a,b,guard=False))
        result[view] = views
    return result

def conditional_effect(rows):
    out = {}
    for view in VIEWS:
        out[view] = {}
        for l,h in ((1,9),(4,6)):
            def keys(q):
                return {(g['uid'],g['start'],g['producer']):g for g in select(rows,view=view,n=q)}
            low,high = keys(l),keys(h)
            check(low.keys()==high.keys(),'unmatched contrasts')
            tab = Counter()
            for key,a in low.items():
                b = high[key]
                p = a['producer']
                def label(g):
                    y = effective(g)
                    return 'none' if y is None else 'follow' if y==p else 'invert'
                tab[label(a)+'_'+label(b)] += 1
            change = sum((effective(high[t])==t[2])-(effective(low[t])==t[2]) for t in low)
            out[view][f'{l}_{h}'] = dict(pairs=len(low),net_follow=change,cells=dict(tab))
    return out

def bounds(rows):
    # Treat invalid deliveries as unknown behavior, preserving the pairing by condition.
    info = by_condition(rows,guard=False)
    limits = {}
    for k,numerator,missing in (('preservation','kept_mass','invalid_working_mass'),
                                  ('repair','repaired_mass','invalid_faulty_mass')):
        a,b = (info[v] for v in ('raw','masked'))
        low = a[k]-(b[numerator]+b[missing])/(5*b['rows'])
        high = (a[numerator]+a[missing])/(5*a['rows'])-b[k]
        limits[k] = [low,high]
    return limits

def score(rows):
    check(len(rows)==len({g['trial_id'] for g in rows})==N_RUN,'transfer denominator')
    check(len({(g['uid'],g['start'],g['producer'],g['mode'],g['view'],g['n'],g['confirmation'])
               for g in rows})==N_RUN,'repeated measurement')
    result = {}
    for mode in MODES:
        sub = select(rows,mode=mode)
        summary = by_condition(sub)
        sens = sensitivity(sub)
        check(all(abs(mean(r[k] for r in sens['per_project'].values())-primary(sub)[k])<1e-10
                  for k in ENDPOINTS),'unbalanced project aggregation')
        result[mode] = dict(guarded=summary,strict=by_condition(sub,guard=False),
                rates=by_count(sub),paired=conditional_effect(sub),
                raw_minus_masked=primary(sub),posterior_minus_raw=delta(summary['posterior'],summary['raw']),
                sensitivity=sens,invalid_bounds=bounds(sub),
                by_project={uid:by_condition(select(sub,uid=uid)) for uid in corpus()})
        if mode=='edit':
            result[mode]['grading_layers'] = {
                k:by_condition(sub,k,guard=False) for k in ('primary','independent','complete','joint')}
            result[mode]['status'] = dict(Counter(g['kind'] for g in sub))
            result[mode]['integration'] = dict(Counter(
                g['integration']['status'] for g in sub if 'integration' in g))
    return dict(interfaces=result,bridges=bridge(rows))

def measures():
    series = score_all()
    data = dict(executions=series['executions'],by_profile={},blocks=len(verify_times()))
    for k in PROFILES_USED:
        h,pairs = finished(RUNS/('transfer_'+k))
        check(all(e['input_tokens']+e['output_tokens']<r['options']['num_ctx'] for r,e in pairs),'context cap')
        usage = {}
        for mode in MODES:
            ends = [e for r,e in pairs if r['meta']['mode']==mode]
            usage[mode] = dict(rows=len(ends),seconds=round(sum(e['seconds'] for e in ends),3),
                prompt_tokens=sum(e['input_tokens'] for e in ends),
                generated_tokens=sum(e['output_tokens'] for e in ends),
                lengths=sum(e['finish']=='length' for e in ends))
        data['by_profile'][k] = dict(usage=usage,**score(series['profiles'][k]))
    return data

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    result = measures()
    path = HERE/'results.json'
    if args.write:
        create(path,json.dumps(result,sort_keys=True,indent=2)+'\n')
    check(json.loads(path.read_bytes())==result,'transfer summary differs')
    for profile,data in result['by_profile'].items():
        print(profile,'raw minus masked',data['interfaces']['edit']['raw_minus_masked'])
