"""Exploratory severity of disagreements in files passing the fixed check.

Use the independent event enumeration. Each project has the same number of
events for a given arm, irrespective of whether calibration is informative.
"""
from collections import defaultdict
from fractions import Fraction as F
from random import Random
from statistics import mean

from .stats import check, rate, save
from .panel_checks import read

PROFILES = ('gemma', 'olmo', 'rnj')
ARMS = ('hidden', 'stated', 'posterior')


def exposure(events, summary):
    """Counts on the common denominator of all event × withheld-input pairs."""
    check(int(events['invalid']) == int(events['lost']) == 0, 'requires valid file choices')
    n, errors, passes, missed = (int(events[k]) for k in ('events','errors','passes','false_pass'))
    check(n * 8 == int(events['comparisons']), 'comparison count')
    d = int(summary['mismatches'])
    check(errors == (n - int(events['requested'])) * d, 'mismatch count')
    joint = missed * d
    check(joint == errors * int(summary['shared_check']), 'same request at check and output')
    check(0 <= joint <= min(errors, passes * 8) and max(errors, passes * 8) <= n * 8,
          'joint probabilities')
    return n * 8, errors, passes * 8, joint


def combine(cells):
    check(len({v[0] for v in cells}) == 1, 'project weighting')
    return tuple(map(sum, zip(*cells)))


def ratios(cells):
    n, errors, passes, joint = combine(cells)
    return dict(loss_pct=rate(errors,n), pass_pct=rate(passes,n), joint_pct=rate(joint,n),
                detected_pct=rate(errors-joint,n), mismatch_given_pass=rate(joint,passes),
                passed_given_mismatch=rate(joint,errors))


def indices(n):
    rng = Random(20261222)
    for _ in range(10000):
        yield [rng.randrange(n) for _ in range(n)]


def intervals(cells):
    """Never condition on the bootstrap denominators being positive."""
    result = {}
    values = [[], []]
    for draw in indices(len(cells)):
        _,errors,passes,joint = map(sum, zip(*(cells[i] for i in draw)))
        for seq, denom in zip(values,(passes,errors)):
            if denom:
                seq.append(100 * joint / denom)
    for prefix, seq in zip(('given_pass','given_mismatch'), values):
        result[prefix+'_defined'] = len(seq)
        if len(seq) == 10000:
            seq.sort()
            result[prefix+'_low'], result[prefix+'_high'] = seq[249], seq[9749]
    return result


def split(before, after, d, both):
    """Loss of the second display minus the first, in units of 1/80."""
    check(len(before) == len(after) and set(before)==set(after), 'unmatched posterior')
    moves = []
    for k, x in before.items():
        y=after[k]
        if x == y or not both or d == 0:
            continue
        check({x,y} == {0,1}, 'file switch')
        _,_,obs,r=k
        check(obs in (0,1,2) and r in (1,9), 'posterior coordinates')
        # A switch is costly when it abandons the more likely request.
        mass=5 if obs == 2 else r if obs == x else 10-r
        moves.append((mass-(10-mass))*d)
    return dict(pairs=len(before), both_pass_switches=len(moves),
                higher=sum(v>0 for v in moves), lower=sum(v<0 for v in moves),
                equal=sum(v==0 for v in moves), net80=sum(moves), absolute80=sum(map(abs,moves)))


def order_effect(main, out, projects):
    sets=defaultdict(lambda: [{},{}])
    for r in read(main/'main_ledger.csv'):
        if r['arm']!='posterior':
            continue
        data=sets[r['profile'],r['pid']][int(r['first'])]
        k=tuple(int(r[v]) for v in ('flip','menu','obs','rate'))
        check(k not in data and r['state']=='valid','invalid or duplicate letter pair')
        data[k]=int(r['physical'])
    old={(r['profile'],r['project']):r for r in read(out/'transitions.csv')
         if r['axis']=='row' and r['arm']=='posterior'}
    check(sets.keys()==old.keys(), 'paired coverage')
    records=[]
    for (p, pid),(before,after) in sorted(sets.items()):
        d=int(projects[pid]['mismatches'])
        a=split(before,after,d,int(projects[pid]['shared_check']))
        b=old[p,pid]
        check(a['both_pass_switches']==int(b['masked']) and a['pairs']==int(b['valid']) and
              a['net80']==(int(b['introduced10'])-int(b['resolved10']))*d,'pair reconciliation')
        records.append(dict(profile=p,project=pid,**a))
    final=[]
    for p in (*PROFILES,'panel'):
        chosen=[r for r in records if p=='panel' or r['profile']==p]
        row=dict(profile=p)
        for k in ('pairs','both_pass_switches','higher','lower','equal'):
            row[k]=sum(r[k] for r in chosen)
        check(row['higher']+row['lower']+row['equal']==row['both_pass_switches'],'directions')
        for name,k in [('signed_pp','net80'),('absolute_pp','absolute80')]:
            row[name]=float(100*mean(F(r[k],80*r['pairs']) for r in chosen))
        final.append(row)
    save(out/'passing_order_by_project.csv',records)
    save(out/'passing_order.csv',final)


def calculate(main,out):
    projects={r['project']:r for r in read(out/'panel.csv')}
    entries=read(out/'enumeration.csv')
    if any(int(r['invalid']) or int(r['lost']) for r in entries):
        return
    groups=defaultdict(dict)
    for r in entries:
        pid=r['project']
        keep=groups[r['profile'],r['arm']]
        check(pid not in keep,'duplicate project')
        keep[pid]=exposure(r,projects[pid])
    for arm in ARMS:
        groups['panel',arm]={pid:combine([groups[p,arm][pid] for p in PROFILES]) for pid in projects}
    old={(r['profile'],r['arm']):r for r in read(main/'risks.csv')}
    result=[]
    for (p,arm),rows in sorted(groups.items()):
        check(set(rows)==set(projects) and len(rows)==30,'incomplete panel')
        cells=[rows[pid] for pid in sorted(projects)]
        v=ratios(cells)
        ref=old[p,arm]
        check(abs(float(ref['risk_pct'])-v['loss_pct'])<1e-8 and
              abs(float(ref['check_pass_pct'])-v['pass_pct'])<1e-8,'workload risk')
        if p in ('panel','rate_rule'):
            v.update(intervals(cells))
        result.append(dict(profile=p,arm=arm,projects=len(rows),**v))
    save(out/'passing.csv',result)
    order_effect(main, out, projects)
