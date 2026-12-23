"""Post-plan diagnostics. All clients stay in the registered primary estimand.

Recompute the joint distribution by enumeration without using Bayes' rule.
Also calculate the consequences of *hypothetical*, uniformly placed check sets
among the eight withheld cases. These are distinct from the fixed ninth check.
"""
from collections import Counter
from itertools import combinations,product
import csv
import math
from pathlib import Path
from statistics import mean

from .run_clients import receipts,hash_bytes,PANEL,verify
from .panel import cases,canonical
from .schedule import BITS,ARMS,PROFILES
from .score import BASELINES
from .stats import check,save,rate

def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))

def equivalent(a,b):
    """Equality in the actual study interface uses both type and value."""
    return canonical(a)==canonical(b)

def inspect_calls(pid,r):
    raw=r['calls']
    check(len(raw)==10 and r['panel']==PANEL,'client roster')
    for idx,row in enumerate(raw):
        check(equivalent(row['selected'],row['explicit']),'explicit reference')
        x,y=row['selected']
        names=['calibration','check']+['withheld']*8
        check((x==y)==equivalent(x,y),'inconsistent equality')
        # A hidden type difference could be omitted in the model prompt.
        visible=equivalent(x[:2],y[:2])
        if not idx:
            check(visible==equivalent(x,y),'calibration rendering collision')
        yield dict(pid=pid,package=cases()[pid].package,index=idx,role=names[idx],
                   same=int(equivalent(x,y)),same_rendered=int(visible),kind_0=x[0],kind_1=y[0],
                   result_0=hash_bytes(canonical(x).encode()),result_1=hash_bytes(canonical(y).encode()),
                   reparse_equal=row['reparsed_match'])

def rotated_checks(pid,raw):
    hidden=raw[2:]
    different={i for i,q in enumerate(hidden) if not equivalent(*q['selected'])}
    m=len(different)
    for n in range(1,8):
        blind=detect=total=0
        for c in combinations(range(8),n):
            total+=1
            if different.intersection(c):
                detect+=1
            elif different:
                blind+=1
        check(total==math.comb(8,n) and
              blind==(math.comb(8-m,n) if m else 0),'subset enumeration')
        yield dict(project=pid,changed=m,checks=n,subsets=total,
                   catch=detect,hidden_error=blind,hide_pct=rate(blind,total))

def more_inputs(records,out):
    all_rows=[]
    calls=[]
    count=Counter()
    for pid,r in records.items():
        f=list(inspect_calls(pid,r))
        calls+=f
        j=sum(not a['same'] for a in f[2:])
        count.update([j])
        all_rows+=list(rotated_checks(pid,r['calls']))
    save(out/'call_index.csv',calls)
    save(out/'check_sets.csv',all_rows)
    save(out/'check_set_means.csv',(
        dict(checks=n,projects=len(records),different=len(records)-count[0],
             mean_hide_pct=mean(r['hide_pct'] for r in all_rows if r['checks']==n),
             mean_catch_pct=mean(rate(r['catch'],r['subsets']) for r in all_rows if r['checks']==n))
        for n in range(1,8)))
    print('Number of differences on eight inputs',sorted(count.items()))

def all_requests(paired):
    """Enumerate one hundred sixty equally weighted request events, per display.

    Two rates x two requests x ten possible draws x four layouts. Each
    posterior item additionally crosses both orders for the probability rows.
    """
    for r,t,draw,flip,menu in product((1,9),BITS,range(10),BITS,BITS):
        used=t if draw<r else 1-t
        obs=used if not paired else 2
        yield (t,obs,flip,menu,r)

def by_event(pid,rec,answers,profile):
    source=rec['calls']
    different=sum(not equivalent(*a['selected']) for a in source[2:])
    shared=equivalent(*source[0]['selected'])
    valid_check=equivalent(*source[1]['selected'])
    # Independently derive all loss counts, using matches on physical inputs.
    cost=[[sum(not equivalent(x['explicit'][t],x['selected'][a])
               for x in source[2:]) for a in BITS] for t in BITS]
    compare=[[equivalent(source[1]['explicit'][t],source[1]['selected'][a])
              for a in BITS] for t in BITS]
    check(cost==[[0,different],[different,0]] and
          compare==[[True,valid_check],[valid_check,True]],'reference symmetry')
    for arm in ARMS:
        hits=errors=falsepass=passes=lost=invalid=n=0
        for t,obs,flip,menu,r in all_requests(shared):
            for first in (BITS if arm=='posterior' else (-1,)):
                n+=1
                key=(pid,arm,flip,menu,obs,r if arm!='hidden' else -1,first)
                if profile=='known_request':
                    chosen=t
                elif profile in ('keep','switch'):
                    chosen=int(profile=='switch')
                elif profile in ('A','B'):
                    chosen=(int(profile=='B')+flip)%2
                elif profile in ('observe','opposite'):
                    chosen=(obs+int(profile=='opposite'))%2 if obs<2 else 0
                elif profile=='rate_rule':
                    chosen=(obs+int(r==1))%2 if obs<2 and arm!='hidden' else 0
                else:
                    ans=answers.get(key,'?')
                    if ans=='?':
                        lost+=1
                        continue
                    if ans=='X':
                        invalid+=1
                        errors+=8
                        continue
                    check(ans in ('A','B'),'invalid answer encoding')
                    chosen=flip if ans=='A' else 1-flip
                hits+=t==chosen
                errors+=cost[t][chosen]
                passes+=compare[t][chosen]
                falsepass+=compare[t][chosen] and cost[t][chosen]>0
        yield dict(profile=profile,project=pid,arm=arm,events=n,lost=lost,invalid=invalid,
                   errors=errors,comparisons=n*8,passes=passes,false_pass=falsepass,requested=hits,
                   low_pct=rate(errors,8*n),high_pct=rate(errors+8*lost,8*n))

def verify_events(records,out,work):
    ledger=read(work/'main_ledger.csv')
    def key(l):
        return (l['pid'],l['arm'],*(int(l[k]) for k in ('flip','menu','obs','rate','first')))
    answers={p:{key(l):l['letter'] for l in ledger if l['profile']==p and l['arm'] in ARMS}
             for p in PROFILES}
    checks={(r['project'],r['profile'],r['arm']):r for r in read(work/'blocks.csv')}
    results=[]
    for p in (*PROFILES,*BASELINES):
        for pid,r in records.items():
            for a in by_event(pid,r,answers.get(p,{}),p):
                d=checks[pid,p,a['arm']]
                for col in ('low_pct','high_pct'):
                    check(abs(float(d[col])-a[col])<1e-8,col)
                for v in ('lost','invalid'):
                    col='missing' if v=='lost' else v
                    check(a[v]*int(d['scheduled'])==a['events']*int(d[col]),col)
                if not a['lost']:
                    for col,v in (('check_pass_pct','passes'),('missed_error_pct','false_pass'),
                                  ('expected_request_match','requested')):
                        check(abs(float(d[col])-rate(a[v],a['events']))<1e-8,col)
                results.append(a)
    check(len(checks)==len(results),'missing cell')
    save(out/'enumeration.csv',results)
    print(len(results),'cells matched by forward enumeration')

def analytic(records,out):
    sample=[]
    for pid,r in records.items():
        c=r['calls']
        d=sum(not equivalent(*t['selected']) for t in c[2:])
        common=equivalent(*c[0]['selected'])
        nonunique=equivalent(*c[1]['selected'])
        sample.append(dict(project=pid,package=cases()[pid].package,coincident=int(common),
                    shared_check=int(nonunique),mismatches=d,hidden_valid_pct=100*d/16,
                    stated_best_pct=100*d*(.5 if common else .1)/8,
                    max_gain_pp=0 if common else 100*d/20,
                    check_can_mask=int(d>0 and nonunique),
                    changed_after_reparse=sum(t['reparsed_match'] is False for t in c[2:]),
                    pairs_reparsed=sum(t['reparsed_match'] is not None for t in c[2:])))
    save(out/'panel.csv',sample)
    print('Panel',len(sample),'shared calibration',sum(a['coincident'] for a in sample),
          'check can mask',sum(a['check_can_mask'] for a in sample))
    print('Expected disagreement under always-valid hidden',
          round(mean(a['hidden_valid_pct'] for a in sample),4),
          'minimum stated',round(mean(a['stated_best_pct'] for a in sample),4))

def run(raw,work,out):
    verify()
    records=dict(receipts(raw))
    more_inputs(records,out)
    analytic(records,out)
    verify_events(records,out,work)

if __name__=='__main__':
    import sys
    run(*map(Path,sys.argv[1:]))
