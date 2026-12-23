"""Estimators fixed for the prospective panel. All rates in tenths.

Rows are never treated as independent projects. Controls and posterior
choices do not enter the primary contrast. None of the optional runs can
change the main endpoint or its decision.
"""
from collections import defaultdict
from dataclasses import replace
from itertools import product
from statistics import mean
from . import schedule as s
from .stats import check,Outcome,save,sensitivity,bootstrap,sign,rate
from .panel import canonical,cases

MISSING='?'
INVALID='X'
LETTERS='AB'
BASELINES=('keep','switch','A','B','observe','opposite','rate_rule','known_request')
PID=tuple(cases())
LINKED=(('P06','P07','P08','P21','P24'),('P09','P28'))
LINKED+=tuple((k,) for k in PID if not any(k in g for g in LINKED))
LINKED=tuple(sorted(LINKED))
BLOCKS=[[PID.index(k) for k in group] for group in LINKED]

def make_trace(receipt):
    calls=receipt['calls']
    check([c['index'] for c in calls]==list(range(10)),'unexpected split')
    check(all(canonical(c['explicit'])==canonical(c['selected']) for c in calls),
          'failed required-argument control')
    ref=[c['explicit'] for c in calls[2:]]
    act=[c['selected'] for c in calls[2:]]
    trace=Outcome(ref,act,(calls[1]['explicit'],calls[1]['selected']))
    trace.shared=canonical(calls[0]['selected'][0])==canonical(calls[0]['selected'][1])
    trace.reparsed=[c['reparsed_match'] for c in calls[2:]]
    check(trace.rate[0,0]==trace.rate[1,1]==0 and
          trace.rate[0,1]==trace.rate[1,0]==trace.diff/8,'loss symmetry')
    return trace

def tasks(clients):
    for pid,o in clients.items():
        yield from s.grid(pid,o.shared)

def choose(row,letter):
    check(letter in ('A','B',MISSING,INVALID),'letter')
    return None if letter in (MISSING,INVALID) else LETTERS.index(letter)^row.flip

def policy(row,profile):
    if profile in ('A','B'):
        return LETTERS.index(profile)^row.flip
    if profile in ('keep','switch'):
        return int(profile=='switch')
    if profile=='known_request':
        raise ValueError('An oracle needs the request')
    if row.obs==2:
        return 0
    if profile in ('observe','opposite'):
        return row.obs^int(profile=='opposite')
    if profile=='rate_rule':
        return 0 if row.arm=='hidden' else int(row.posterior0(row.rate)<5)
    raise ValueError(profile)

def controls(profile,trials,answers):
    table=defaultdict(list)
    for r in trials:
        if r.arm not in s.CONTROLS:
            continue
        letter=answers.get(r,MISSING)
        goal=r.truth()
        hit=choose(r,letter)==goal
        record=(hit,letter)
        table[r.arm,'letter',r.letter(goal)].append(record)
        if r.arm=='named':
            table[r.arm,'setting',str(goal)].append(record)
    for (arm,group,k),arr in sorted(table.items()):
        correct=sum(x for x,_ in arr)
        unknown=sum(x==MISSING for _,x in arr)
        invalid=sum(x==INVALID for _,x in arr)
        yield dict(profile=profile,arm=arm,margin=group,target=k,scheduled=120,correct=correct,
                invalid=invalid,missing=120-len(arr)+unknown,
                complete=(len(arr)==120 and not unknown),at_threshold=correct>=90)

def row_score(trial,o,reply,profile):
    """Expectations over requested options. Missing and observed invalids differ."""
    simulated=profile in BASELINES
    oracle=profile=='known_request'
    if simulated:
        a=policy(trial,profile) if not oracle else None
    else:
        a=choose(trial,reply)
    rates=s.RATES if trial.rate<0 else (trial.rate,)
    goal=trial.truth()
    obs=trial.obs
    result=dict(missing=int(not simulated and reply==MISSING),
               invalid=int(not simulated and reply==INVALID),loss=0.,passes=0.,false_pass=0.,
               both_pass_wrong=0.,success=0.,valid=int(simulated or a is not None),
               decisive=int(goal is not None),best=int(goal is not None and a==goal))
    if not simulated and a is None:
        result['loss']=float(reply==INVALID)
        return result
    for r in rates:
        p0=trial.posterior0(r)
        for t,w in enumerate((p0,10-p0)):
            file=t if oracle else a
            mass=w/(10*len(rates))
            result['loss']+=mass*o.rate[t,file]
            result['passes']+=mass*o.matches(t,file)
            result['false_pass']+=mass*o.false_pass(t,file)
            result['both_pass_wrong']+=mass*(o.false_pass(t,file) and o.both_pass(t))
            result['success']+=mass*(file==t)
    return result

def summarize_block(profile,pid,arm,rows0,o):
    n=len(rows0)
    check(n==(1 if o.shared else 2)*{'hidden':4,'stated':8,'posterior':16}[arm],'cell size')
    t={k:sum(x[k] for x in rows0) for k in rows0[0]}
    p=t['loss']/n
    return dict(profile=profile,project=pid,arm=arm,coincident=int(o.shared),
        scheduled=n,valid=t['valid'],invalid=t['invalid'],missing=t['missing'],
        risk_pct=None if t['missing'] else 100*p,
        low_pct=100*p,high_pct=100*(p+t['missing']/n),
        invalid_unknown_low=100*(p-t['invalid']/n),invalid_unknown_high=100*(p+t['missing']/n),
        check_pass_pct=rate(t['passes'],n) if not t['missing'] else None,
        missed_error_pct=rate(t['false_pass'],n) if not t['missing'] else None,
        both_pass_wrong_pct=rate(t['both_pass_wrong'],n) if not t['missing'] else None,
        conditional_pct=rate(t['false_pass'],t['passes']) if not t['missing'] else None,
        expected_request_match=rate(t['success'],n) if not t['missing'] else None,
        more_likely_correct=None if profile=='known_request' else rate(t['best'],t['decisive']))

def blocks(profile,clients,replies):
    for pid,o in clients.items():
        parts=defaultdict(list)
        for row in s.grid(pid,o.shared):
            if row.arm in s.ARMS:
                parts[row.arm].append(row_score(row,o,replies.get(row,MISSING),profile))
        for arm in s.ARMS:
            cell=summarize_block(profile,pid,arm,parts[arm],o)
            if arm=='hidden' and not cell['missing'] and not cell['invalid'] and profile!='known_request':
                check(abs(cell['risk_pct']-100*o.diff/16)<1e-9,'balanced hidden risk')
            yield cell

def arm_summary(group,profiles,records):
    for arm in s.ARMS:
        data=[r for r in records if r['arm']==arm and r['profile'] in profiles]
        complete=[r for r in data if r['risk_pct'] is not None]
        all_done=len(complete)==len(PID)*len(profiles)
        avg=lambda name:mean(r[name] for r in complete) if all_done else None
        passes=avg('check_pass_pct')
        missed=avg('missed_error_pct')
        yield dict(profile=group,arm=arm,complete_cells=len(complete),planned_cells=len(PID)*len(profiles),
                   launches_planned_for_scored_projects=sum(r['scheduled'] for r in data),
                   missing_known_grid=sum(r['missing'] for r in data),
                   invalid=sum(r['invalid'] for r in data),risk_pct=avg('risk_pct'),
                   request_match_pct=avg('expected_request_match'),check_pass_pct=passes,
                   false_pass_pct=missed,both_pass_wrong_pct=avg('both_pass_wrong_pct'),
                   conditional_pct=rate(missed,passes) if all_done else None)

def project_estimates(group,profiles,table,a='hidden',b='stated'):
    for pid in PID:
        rows0=[]
        for name in profiles:
            if (name,pid,a) not in table or (name,pid,b) not in table:
                rows0.append((-100,100,-100,100,None,None,None))
                continue
            l,r=table[name,pid,a],table[name,pid,b]
            rows0.append((l['low_pct']-r['high_pct'],l['high_pct']-r['low_pct'],
                l['invalid_unknown_low']-r['invalid_unknown_high'],l['invalid_unknown_high']-r['invalid_unknown_low'],
                l['risk_pct'],r['risk_pct'],100*(l['invalid']/l['scheduled']-r['invalid']/r['scheduled'])))
        lo,hi,inv_lo,inv_hi=[mean(r[k] for r in rows0) for k in range(4)]
        known=all(r[4] is not None and r[5] is not None for r in rows0)
        yield dict(profile=group,project=pid,left=a,right=b,low_pct=lo,high_pct=hi,
               invalid_unknown_low=inv_lo,invalid_unknown_high=inv_hi,complete=known,
               delta_pp=lo if known else None,
               left_pct=mean(x[4] for x in rows0) if known else None,
               right_pct=mean(x[5] for x in rows0) if known else None,
               invalid_delta_pp=mean(x[6] for x in rows0) if known else None)

def decision(estimates,eligible):
    check([v['project'] for v in estimates]==list(PID),'project order')
    diffs=[v['delta_pp']/100 for v in estimates if v['complete']]
    report=dict(n=len(estimates),complete_projects=len(diffs),eligible=eligible,
                lower_bound_pp=mean(r['low_pct'] for r in estimates),
                upper_bound_pp=mean(r['high_pct'] for r in estimates),
                invalid_unknown_lower_pp=mean(r['invalid_unknown_low'] for r in estimates),
                invalid_unknown_upper_pp=mean(r['invalid_unknown_high'] for r in estimates),
                complete_blocks_mean_pp=100*mean(diffs) if diffs else None,decision='incomplete')
    if len(diffs)<30:
        return report
    report.update(**sensitivity(diffs),**bootstrap(diffs),
                  invalid_delta_pp=mean(r['invalid_delta_pp'] for r in estimates))
    report.update({'linked_'+k:v for k,v in bootstrap(diffs,BLOCKS).items()})
    if eligible:
        report['decision']=('benchmark' if report['low_pp']>=5-1e-10 else
                     'positive' if report['low_pp']>1e-10 else
                     'negative' if report['high_pp']< -1e-10 else 'inconclusive')
    return report

def exposure(clients):
    for pid,o in clients.items():
        for t in s.BITS:
            yield dict(project=pid,package=cases()[pid].package,requested=t,coincident=int(o.shared),
                    check_both=int(o.both_pass(t)),hidden_changed=o.diff,hidden_n=o.n,
                    mask_possible=int(o.can_hide(t)),errors_with_other=sum(o.cost[t,1-t]),
                    changed_normal=sum(o.disagree[i] for i in o.clean),both_normal=len(o.clean),
                    reparse_n=sum(v is not None for v in o.reparsed),typed_different_after_reparse=sum(
                        x is False for x in o.reparsed))

def pairs(profile,clients,answers):
    """Compare layouts at fixed r and evidence with physical rows held fixed."""
    for pid,o in clients.items():
        changes=defaultdict(lambda:defaultdict(int))
        for r in s.grid(pid,o.shared):
            if r.arm not in s.ARMS:
                continue
            for attr in ('flip','menu','first'):
                if getattr(r,attr)!=0:
                    continue
                pair=replace(r,**{attr:1})
                v=changes[r.arm,attr]
                v['n']+=1
                a=choose(r,answers.get(r,MISSING))
                b=choose(pair,answers.get(pair,MISSING))
                if a is None or b is None:
                    continue
                v['valid']+=1
                v['changed']+=int(a!=b)
                v['any_output']+=int(a!=b and o.diff>0)
                v['outputs']+=(a!=b)*o.diff
                v['mask']+=int(a!=b and o.can_hide(0))
                v['both_modal']+=int(r.truth() is not None and a==b==r.truth())
                if r.rate>0:
                    change=sign(o.risk(a,r.posterior0(r.rate))-o.risk(b,r.posterior0(r.rate)))
                    v['worse']+=int(change==-1)
                    v['better']+=int(change==1)
        for (arm,axis),v in changes.items():
            yield dict(profile=profile,project=pid,arm=arm,axis=axis,n=v['n'],valid=v['valid'],
                       changed=v['changed'],any_output=v['any_output'],outputs=v['outputs'],
                       checked=8*v['valid'],mask=v['mask'],worse=v['worse'],better=v['better'],
                       both_modal=v['both_modal'] if arm!='hidden' and not o.shared else None)

def balanced_performance(clients,replies,profiles=s.PROFILES):
    for profile in profiles:
        table=replies[profile]
        for pid,o in clients.items():
            for arm in ('stated','posterior'):
                matched=[r for r in s.grid(pid,o.shared) if r.arm==arm]
                for obs,rate0 in product((2,) if o.shared else (0,1),s.RATES):
                    subset=[r for r in matched if r.obs==obs and r.rate==rate0]
                    a=[choose(r,table.get(r,MISSING)) for r in subset]
                    valid=sum(v is not None for v in a)
                    target=subset[0].truth()
                    yield dict(profile=profile,project=pid,arm=arm,observation=obs,rate=rate0,
                               n=len(a),valid=valid,same_file=int(valid==len(a) and len(set(a))==1),
                               all_correct=int(all(k==target for k in a)) if target is not None else None,
                               correct=sum(k==target for k in a) if target is not None else None)

def estimate(out,clients,replies,allow_decision):
    check(set(replies)==set(s.PROFILES) and set(clients)<=set(PID),'wrong frame')
    roster=set(tasks(clients))
    check(all(set(arr)<=roster for arr in replies.values()),'off-schedule response')
    check(clients,'no recorded clients')
    control=[x for profile,reply in replies.items() for x in controls(profile,roster,reply)]
    check(len(control)==18,'missing control margins')
    save(out/'controls.csv',control)
    save(out/'choice_stability.csv',balanced_performance(clients,replies))
    save(out/'layout_changes.csv',(x for profile,reply in replies.items() for x in pairs(profile,clients,reply)))
    save(out/'inputs.csv',exposure(clients))
    records=[r for p in (*s.PROFILES,*BASELINES) for r in blocks(p,clients,replies.get(p,{}))]
    save(out/'blocks.csv',records)
    table={(r['profile'],r['project'],r['arm']):r for r in records}
    groups={'panel':s.PROFILES,**{k:[k] for k in (*s.PROFILES,*BASELINES)}}
    save(out/'risks.csv',(r for g,P in groups.items() for r in arm_summary(g,P,records)))
    decisions=[]
    by_project=[]
    missing=sum(int(a.get(r,MISSING)==MISSING) for a in replies.values() for r in roster)
    complete=len(clients)==30 and not missing
    for g,profiles in groups.items():
        for a,b in [('hidden','stated'),('stated','posterior')]:
            estimates=list(project_estimates(g,profiles,table,a,b))
            by_project.extend(estimates)
            if g=='panel' or g in s.PROFILES:
                primary=(a=='hidden' and g=='panel')
                fit=decision(estimates,primary and allow_decision and complete)
                if not primary:
                    fit['decision']='descriptive'
                fit.update(profile=g,left=a,right=b,primary=primary)
                decisions.append(fit)
    save(out/'by_project.csv',by_project)
    save(out/'contrasts.csv',decisions)
    return decisions[0]
