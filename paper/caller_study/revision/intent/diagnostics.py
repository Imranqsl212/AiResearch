"""Descriptive decompositions and registered secondary outcomes for the 30 clients.

The coefficient decomposition is algebraic, not an independent confirmation.
Control and invalid-response checks are reported for every profile. No ranking,
selection, pooling across supplementary modes or confirmatory tests occur here.
"""
from collections import Counter,defaultdict
from dataclasses import replace
from itertools import product
from pathlib import Path
from statistics import mean
from . import schedule as s, score as a
from .panel_checks import read
from .run_clients import receipts,verify
from .stats import save,check,rate,sign,sensitivity

def tables(path):
    models=defaultdict(dict)
    for v in read(path):
        r=s.Row(v['pid'],v['arm'],*(int(v[k]) for k in ('flip','menu','obs','rate','first','target')))
        p=v['profile']
        check(r not in models[p],'duplicate')
        x=v['letter']
        file=a.choose(r,x)
        check(v['physical']==('' if file is None else str(file)),'mapping')
        models[p][r]=x
    return models

def decomposition(rows,labels,o):
    """Positive direction means fewer expected differences with a stated rate."""
    if any(labels.get(r,'?')=='?' for r in rows):
        return dict(complete=False)
    h=[r for r in rows if r.arm=='hidden']
    v=[r for r in rows if r.arm=='stated']
    check(len(h)*2==len(v)>0,'pairing')
    d=o.diff/o.n
    inv_h=sum(labels[r]=='X' for r in h)/len(h)
    inv_s=sum(labels[r]=='X' for r in v)/len(v)
    good=sum(labels[r]!='X' and a.choose(r,labels[r])==r.truth() for r in v)
    # Relative to a valid but uninformative decision, an invalid reply
    # adds 1-d/2. The raw invalid indicator also has a separate 0/1 term.
    improve=0 if o.shared else .8*d*(good/len(v)-.5*(1-inv_s))
    penalty=(1-d/2)*(inv_h-inv_s)
    raw=inv_h-inv_s
    return dict(complete=True,signal_pp=100*improve,invalid_excess_pp=100*penalty,
        invalid_raw_pp=100*raw,delta_pp=100*(improve+penalty),
        share_modal_valid=rate(good,round(len(v)*(1-inv_s))) if not o.shared else None,
        signal_no_weight=0 if o.shared else .8*(good/len(v)-.5*(1-inv_s)),
        ceiling_pp=0 if o.shared else 40*d)

def paired_summary(rows,labels,o,arm):
    """Compare r=.1 with r=.9 for identical recorded result and layout."""
    pairs=classified=repeated=both=wrong=invalid=missing=0
    modal=invalid_rows=missing_rows=0
    for r in rows:
        if r.arm!=arm or r.rate!=1:
            continue
        u=replace(r,rate=9)
        x=labels.get(r,'?')
        y=labels.get(u,'?')
        invalid_rows+=int(x=='X')+int(y=='X')
        missing_rows+=int(x=='?')+int(y=='?')
        pairs+=1
        v,w=a.choose(r,x),a.choose(u,y)
        if not o.shared:
            modal+=int(v==r.truth())+int(w==u.truth())
        if '?' in (x,y):
            missing+=1
        elif 'X' in (x,y):
            invalid+=1
        else:
            classified+=1
            repeated+=v==w
            if not o.shared:
                both+=v==r.truth() and w==u.truth()
                wrong+=v!=r.truth() and w!=u.truth()
    if not o.shared:
        check(classified==repeated+both+wrong,'rate-pair tally')
        if invalid+missing==0:
            check(modal==both*2+repeated,'marginal/paired identity')
    check(classified+invalid+missing==pairs,'lost pair')
    return dict(pairs=pairs,valid_pairs=classified,missing_pairs=missing,invalid_pairs=invalid,
        same=repeated,switched=classified-repeated,both_correct=both if not o.shared else None,
        both_wrong=wrong if not o.shared else None,modal=modal if not o.shared else None,
        invalid_rows=invalid_rows,missing_rows=missing_rows)

def axis_pairs(rows,labels,o,arm,axis):
    """One contrast holds letter order fixed, another holds setting order fixed."""
    transform={'mapping':('flip',),'menu':('menu',),'row':('first',),
               'letter_exchange':('flip','menu')}[axis]
    counts=dict(pairs=0,valid=0,changed=0,any_changed=0,output_changes=0,masked=0,
                lower_risk=0,higher_risk=0,valid_outputs=0)
    for r in rows:
        if r.arm!=arm or getattr(r,transform[0])!=0:
            continue
        u=replace(r,**{k:1-getattr(r,k) for k in transform})
        counts['pairs']+=1
        x=a.choose(r,labels.get(r,'?'))
        y=a.choose(u,labels.get(u,'?'))
        if x is None or y is None:
            continue
        counts['valid']+=1
        counts['valid_outputs']+=o.n
        if x==y:
            continue
        counts['changed']+=1
        counts['any_changed']+=o.diff>0
        counts['output_changes']+=o.diff
        counts['masked']+=o.can_hide(0)
        if r.rate>0:
            p=r.posterior0(r.rate)
            ds=sign(o.risk(x,p)-o.risk(y,p))
            counts['lower_risk']+=ds==1
            counts['higher_risk']+=ds==-1
    check(counts['output_changes']<=counts['valid_outputs'],'physical switches')
    return counts

def controls_and_consistency(o,rows,labels):
    obs=(2,) if o.shared else s.BITS
    for level,r,first in product(obs,s.RATES,(-1,0,1,2)):
        # -1 for rate shown, 0/1 for a fixed posterior-row order, 2 for both.
        batch=[q for q in rows if q.obs==level and q.rate==r and
                ((q.first==first) if first!=2 else q.arm=='posterior')]
        check(len(batch)==(8 if first==2 else 4),'unequal layouts')
        target=batch[0].truth()
        values=[a.choose(q,labels.get(q,'?')) for q in batch]
        valid=sum(v is not None for v in values)
        yield dict(observation=level,r=r,first=first,scheduled=len(batch),valid=valid,
             invariant=int(valid==len(batch) and len(set(values))==1),
             all_correct=int(all(v==target for v in values)) if not o.shared else None,
             modal=sum(v==target for v in values) if not o.shared else None)

def totals(data,index):
    counter={}
    for r in data:
        key=tuple(r[k] for k in index)
        if key not in counter:
            counter[key]=dict(zip(index,key))
        d=counter[key]
        if 'observation' in r:
            d['groups']=d.get('groups',0)+1
        for k,x in r.items():
            if k not in index and k not in ('project','profile','observation','r'):
                d.setdefault(k,None)
                if x is not None:
                    d[k]=(d[k] or 0)+x
    return list(counter.values())

def posterior_pairs(rows,labels,o):
    """Match each stated choice to both orders of the posterior statements."""
    out=Counter()
    for r in rows:
        if r.arm!='stated':
            continue
        u=replace(r,arm='posterior',first=0)
        v=replace(u,first=1)
        selected=[a.choose(q,labels.get(q,'?')) for q in (r,u,v)]
        out['trios']+=1
        if None in selected:
            continue
        out['valid']+=1
        x,y,z=selected
        out['different']+=y!=z
        if o.shared:
            continue
        goal=r.truth()
        if x==goal:
            out[['loss_both','loss_one','retained'][int(y==goal)+int(z==goal)]]+=1
        else:
            out[['still_wrong','gain_one','gain_both'][int(y==goal)+int(z==goal)]]+=1
    keys=['trios','valid','different','loss_both','loss_one','retained','still_wrong','gain_one','gain_both']
    if not o.shared:
        check(sum(out[k] for k in keys[3:])==out['valid'],'trios')
    return {k:out[k] if i<3 or not o.shared else None for i,k in enumerate(keys)}

def run(clients,main,out):
    answers=tables(main/'main_ledger.csv')
    check(set(answers)==set(s.PROFILES),'main roster')
    check(all(set(d)==set(a.tasks(clients)) for d in answers.values()),'main schedule')
    estimates={(d['profile'],d['project']):d for d in read(main/'by_project.csv') if d['left']=='hidden'}
    decomp=[]
    rates=[]
    axes=[]
    consistent=[]
    trios=[]
    for p in s.PROFILES:
        for pid,o in clients.items():
            rows=list(s.grid(pid,o.shared))
            g=dict(profile=p,project=pid,shared=int(o.shared))
            labels=answers[p]
            val=decomposition([r for r in rows if r.arm in ('hidden','stated')],labels,o)
            direct=estimates[p,pid]
            if val['complete']:
                check(abs(val['delta_pp']-float(direct['delta_pp']))<1e-8,'identity')
                check(abs(val['invalid_raw_pp']-float(direct['invalid_delta_pp']))<1e-8,'invalid')
            decomp.append(dict(**g,**val))
            for arm in ('stated','posterior'):
                rates.append(dict(**g,arm=arm,**paired_summary(rows,labels,o,arm)))
            for arm,axis in product(s.ARMS,('mapping','menu','letter_exchange','row')):
                if axis=='row' and arm!='posterior':
                    continue
                axes.append(dict(**g,arm=arm,axis=axis,**axis_pairs(rows,labels,o,arm,axis)))
            trios.append(dict(**g,**posterior_pairs(rows,labels,o)))
            consistent.extend(dict(**g,**rec) for rec in controls_and_consistency(o,rows,labels))
    save(out/'decomposition.csv',decomp)
    for data,slug,groups in ((rates,'rate_pairs',['arm']),(axes,'switches',['arm','axis']),
           (consistent,'layouts',['first']),(trios,'posterior_trios',[])):
        save(out/(slug+'.csv'),data)
        short=totals(data,['profile','shared',*groups])
        save(out/(slug+'_totals.csv'),short)
    by_cell={(x['profile'],x['project']):x for x in decomp}
    indirect=[]
    for name,group in [('panel',s.PROFILES)]+[(p,(p,)) for p in s.PROFILES]:
        for level in (-1,0,1):
            subset=[k for k,o in clients.items() if level==-1 or int(o.shared)==level]
            x=[by_cell[p,k] for k in subset for p in group]
            item=dict(profile=name,shared=level,projects=len(subset),cells=len(x),
                      complete=sum(r['complete'] for r in x))
            if all(r['complete'] for r in x):
                for key in ('signal_pp','invalid_excess_pp','invalid_raw_pp','delta_pp','ceiling_pp'):
                    item[key]=mean(r[key] for r in x)
                item['gain_relative_to_ceiling_pct']=rate(item['delta_pp'],item['ceiling_pp'])
            indirect.append(item)
    save(out/'decomposition_totals.csv',indirect)
    secondary(main,clients,answers,out)

def primary_sensitivity(clients,answers,out):
    """Exclude exception observations or focus on parsers, for descriptive checks."""
    groups={'all_inputs':lambda o:[1]*o.n,
            'normal_returns':lambda o:[int(i in o.clean) for i in range(o.n)],
            'parsed_native':lambda o:[int(v is not None) for v in o.reparsed]}
    estimates=[]
    for name,inds in groups.items():
        available=[k for k,o in clients.items() if sum(inds(o))]
        for g,panel in [('panel',s.PROFILES)]+[(p,(p,)) for p in s.PROFILES]:
            contrasts=[]
            for k in available:
                o=clients[k]
                available_rows=inds(o)
                diffs=([int(x is False) for x in o.reparsed] if name=='parsed_native' else o.disagree)
                d=sum(v*w for v,w in zip(available_rows,diffs))/sum(available_rows)
                vals=[]
                for p in panel:
                    rows=[r for r in s.grid(k,o.shared) if r.arm in ('hidden','stated')]
                    dec=decomposition(rows,answers[p],o)
                    if dec['complete']:
                        # Scale the valid-choice part. Invalid replies still incur unit loss.
                        signal=dec['signal_no_weight']*d
                        invalid=(1-d/2)*dec['invalid_raw_pp']/100
                        vals.append(signal+invalid)
                if len(vals)==len(panel):
                    contrasts.append(mean(vals))
            row=dict(profile=g,method=name,available=len(available),complete=len(contrasts))
            if len(contrasts)==len(available) and len(contrasts)>1:
                row.update(sensitivity(contrasts))
            estimates.append(row)
    save(out/'alternate_endpoints.csv',estimates)

def secondary(main,clients,answers,out):
    primary_sensitivity(clients,answers,out)
    extras=[]
    for mode in ('table','repeat','value','reason'):
        path=main/(mode+'_ledger.csv')
        if not path.is_file():
            continue
        extra=tables(path)
        for p,later in sorted(extra.items()):
            baseline='olmo' if mode=='reason' else p
            original=answers[baseline]
            for k in (s.SUBSET if mode!='table' else a.PID):
                o=clients[k]
                for arm in (*s.CONTROLS,*s.ARMS):
                    if mode=='value' and arm in s.CONTROLS:
                        continue
                    group=[r for r in s.grid(k,o.shared)
                           if r.arm==arm and (mode!='value' or r.flip==0)]
                    check(all(r in later and r in original for r in group),'unpaired')
                    vals=[]
                    for r in group:
                        x=original[r]
                        y=later[r]
                        miss='?' in (x,y)
                        inv='X' in (x,y)
                        z=dict(missing=int(miss),invalid=int(inv),valid=int(not (miss or inv)))
                        if z['valid']:
                            u,v=a.choose(r,x),a.choose(r,y)
                            z.update(changed=int(u!=v),output_changes=(u!=v)*o.diff,
                                     better=int(r.truth() is not None and v==r.truth() and u!=v),
                                     worse=int(r.truth() is not None and u==r.truth() and u!=v))
                        if not miss and arm in s.ARMS:
                            z['before']=a.row_score(r,o,x,baseline)['loss']
                            z['after']=a.row_score(r,o,y,p)['loss']
                        if not miss and arm in s.CONTROLS:
                            z['before']=int(a.choose(r,x)!=r.truth())
                            z['after']=int(a.choose(r,y)!=r.truth())
                        vals.append(z)
                    complete=not any(v['missing'] for v in vals)
                    item=dict(mode=mode,profile=p,compared_to=baseline,arm=arm,project=k,
                              n=len(vals),complete=complete)
                    for key in ('valid','invalid','missing','changed','output_changes','better','worse'):
                        item[key]=sum(v.get(key,0) for v in vals)
                    if complete:
                        item['original_pct']=100*mean(v['before'] for v in vals)
                        item['alternate_pct']=100*mean(v['after'] for v in vals)
                        item['delta_pp']=item['original_pct']-item['alternate_pct']
                    extras.append(item)
    if extras:
        save(out/'secondary_by_project.csv',extras)
        groups=defaultdict(list)
        for r in extras:
            groups[r['mode'],r['profile'],r['arm']].append(r)
        aggregates=[]
        for (m,p,arm),group in groups.items():
            done=[r for r in group if r['complete']]
            v=dict(mode=m,profile=p,arm=arm,compared_to=group[0]['compared_to'],
                   projects=len(group),complete_projects=len(done))
            for col in ('n','valid','invalid','missing','changed','output_changes','better','worse'):
                v[col]=sum(r[col] for r in group)
            if len(done)==len(group):
                for col in ('original_pct','alternate_pct','delta_pp'):
                    v[col]=mean(r[col] for r in done)
            aggregates.append(v)
        save(out/'secondary.csv',aggregates)
        from .repeatability import compare
        from .formats import calculate
        compare(main,clients,out)
        calculate(main,out)

def main(receipt_dir,work,out):
    verify()
    clients={p:a.make_trace(r) for p,r in receipts(receipt_dir)}
    run(clients,work,out)
    print('Project arithmetic, pair denominators and mappings checked.')

if __name__=='__main__':
    import sys
    main(*map(Path,sys.argv[1:]))
