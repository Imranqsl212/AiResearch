"""Post hoc analysis of matched prompts and measured client consequences.

Study prompts describe bindings. None of the seven legacy package outputs
were shown in these prompts. All costs are computed by linking archived
choices to a complete action table, not by claiming a new model run.
"""
from collections import Counter,defaultdict
from itertools import product,groupby
from statistics import mean
from pathlib import Path
import gzip
import json
import sys
from .legacy_extract import D,R,Cell,sha,read,rows,packed,opaque
from .stats import Outcome,rate,save,check,sign,sensitivity,exact_seven,bootstrap

BOTH=('old','new')
DISPLAYS=('literal_prior','literal_posterior','symbol_prior','symbol_posterior')

def validate_trace(raw,table):
    grid={}
    prev=None
    with gzip.open(raw,'rb') as f:
        for i,((a,b),row) in enumerate(zip(map(json.loads,f),table,strict=True),1):
            task,call=a['task'],b['call']
            check((prev is None or a['previous']==prev) and b['start']==sha(a),'broken call trace')
            prev=sha(b)
            x=task['choice']
            v='omit' if x is None else BOTH[x]
            name,idx,variant=task['project'],task['probe'],task['variant']
            check(task['position']==i==int(row['position']) and
                  (name,variant,idx,v)==(row['project'],row['variant'],int(row['probe']),row['setting']),
                  'task lookup')
            check(call['probe']==idx and call['choice']==x and len(call['seen'])==int(row['entries'])>0
                  and call['observation']==json.loads(row['result']),'traced result')
            grid[name,variant,idx,v]=call['observation']
    check(len(grid)==len(table),'one entry per action')
    return grid

def audit(root,out,sites):
    data=validate_trace(root/'records/new_calls.jsonl.gz',rows(root/'results/fresh_calls.csv'))
    check(len(data)==336,'expected 336 calls')
    packages={key[0] for key in data}
    clients={}
    auditrows=[]
    for site in sites:
        name,base=site['project'],site['base']
        if name not in packages:
            continue
        pid=site['case']
        dst,src=BOTH[base],BOTH[1-base]
        ref=[]
        files=[]
        for i in range(4):
            ref.append([data[name,src,i,s] for s in BOTH])
            files.append([data[name,dst if k==base else dst+'_patch',i,'omit'] for k in D])
        client=Outcome(ref,files)
        clients[pid]=client
        for j in range(4):
            auditrows.append(dict(case=pid,package=name,base=dst,probe=j,changes=client.disagree[j],
                 all_normal=int(j in client.clean),both_pass_0=int(not client.cost[0,0][j] and not client.cost[0,1][j]),
                 both_pass_1=int(not client.cost[1,0][j] and not client.cost[1,1][j]),
                 **{f'wrong_{t}_{a}':client.cost[t,a][j] for t,a in product(D,D)}))
    check(len(clients)==7 and len(auditrows)==28,'historical project count')
    save(out/'legacy_matrix.csv',auditrows)
    save(out/'separation.csv',[
        dict(case=k,requested=t,distinct=s.diff,probes=s.n,both_correct_tests=sum(
            not(x or y) for x,y in zip(s.cost[t,0],s.cost[t,1])),
            both_pass_then_one_fails=s.hidden_after_switch(t),ordered_splits=s.n*(s.n-1),
            matching_setting_errors=sum(s.cost[t,t]),other_setting_errors=sum(s.cost[t,1-t]))
        for k,s in clients.items() for t in D])
    return clients

def collapse(rows0,drop):
    groups=defaultdict(list)
    for key,x in rows0:
        groups[tuple(v for k,v in zip(key._fields,key) if k not in drop)].append(x)
    return groups

def transitions(profile,cells):
    tasks={}
    for a,b in cells.items():
        if a.arm=='numbers':
            c=a._replace(arm='aligned')
            tasks[a]=(int(a.hit(b)),int(c.hit(cells[c])))
    check(len(tasks)==960,'inference coverage')
    series=[]
    for dim,dropped,size in [('item',set(),1),('both_menus',{'menu'},2),('both_assignments',{'flip'},2),
             ('all_presentations',{'menu','flip'},4),('original_block',{'flip','rate'},4),
             ('all_eight',{'flip','menu','rate'},8)]:
        groups=collapse(tasks.items(),dropped)
        check(all(len(v)==size for v in groups.values()),'unit size')
        table=Counter((sum(x for x,y in v),sum(y for x,y in v)) for v in groups.values())
        for (before,after),n in sorted(table.items()):
            series.append(dict(profile=profile,unit=dim,groups=len(groups),size=size,before=before,after=after,n=n))
    site=[]
    for pid,menu in product(sorted(set(a.pid for a in tasks)),D):
        subset={a:xy for a,xy in tasks.items() if a.pid==pid and a.menu==menu}
        check(len(subset)==8,'site×menu size')
        site.append(dict(profile=profile,case=pid,menu="AB"[menu],trials=8,
            numbers=sum(x for x,y in subset.values()),posterior=sum(y for x,y in subset.values()),
            gains=sum(x<y for x,y in subset.values()),losses=sum(x>y for x,y in subset.values()),
            B_replies=sum((cells[a]=='B')+(cells[a._replace(arm='aligned')]=='B') for a in subset)))
    def count(arm):
        d={x:v for x,v in tasks.items()}
        return [sum(x.hit(y) for x,y in cells.items() if x.arm==arm and x.obs==t) for t in D]
    result=dict(profile=profile)
    for arm in ('copy','named'):
        l,r=count(arm)
        result[arm+'_0']=l
        result[arm+'_1']=r
    result['control_pass']=min(result[a+'_'+str(j)] for a in ('copy','named') for j in D)>=180
    for m in 'AB':
        for metric in ('numbers','posterior','gains','losses','B_replies'):
            result[m+'_'+metric]=sum(x[metric] for x in site if x['menu']==m)
    for u in ('item','both_menus','both_assignments','all_presentations','original_block','all_eight'):
        r=[x for x in series if x['unit']==u]
        for key in ('before','after'):
            result[u+'_'+key]=sum(x['n'] for x in r if x[key]==x['size'])
        result[u+'_gained']=sum(x['n'] for x in r if x['before']<x['after']==x['size'])
        result[u+'_lost']=sum(x['n'] for x in r if x['after']<x['before']==x['size'])
    return series,site,result

def changes(c,selected):
    """Only independent factors. In 'aligned', moving rows would confound comparisons."""
    if c.arm in DISPLAYS:
        if not c.first:
            yield 'probability_order',c._replace(first=1)
    if c.arm in DISPLAYS+('numbers','aligned','rule','supplied'):
        if not c.menu:
            yield 'menu' if c.arm!='aligned' else 'menu_and_rows',c._replace(menu=1)
        if not c.flip:
            yield 'assignment' if c.arm!='aligned' else 'assignment_and_rows',c._replace(flip=1)
    if c.arm=='numbers':
        yield 'added_probabilities',c._replace(arm='aligned')
    if c.arm in ('literal_prior','symbol_prior'):
        yield 'posterior_vs_prior',c._replace(arm=c.arm.replace('prior','posterior'))
    if c.arm.startswith('literal_'):
        yield 'symbol_vs_literal',c._replace(arm=c.arm.replace('literal_','symbol_'))

def switches(profile,data,clients):
    groups=defaultdict(Counter)
    for c,choice in data.items():
        for axis,other in changes(c,data):
            another=data[other]
            a,b=c.file(choice),other.file(another)
            changed=a!=b
            for pid in (['all',c.pid] if c.pid in clients else ['all']):
                q=groups[c.arm,axis,pid]
                q['n']+=1
                if a is None or b is None:
                    continue
                q['valid']+=1
                q['changed']+=changed
                q['both_correct']+=c.hit(choice) and other.hit(another)
                if pid=='all':
                    continue
                o=clients[pid]
                p=9 if c.goal==0 else 1
                x,y=o.risk(a,p),o.risk(b,p)
                q['output_changes']+=changed*o.diff
                q['any_output']+=int(changed and bool(o.diff))
                q['lower_risk']+=int(x>y+1e-12)
                q['higher_risk']+=int(y>x+1e-12)
                q['loss_left']+=x
                q['loss_right']+=y
                if changed:
                    q['possible_mask']+=int(any(o.hidden_after_switch(t) for t in D))
                    q['masked_tenths']+=sum(w*o.hidden_after_switch(t) for t,w in enumerate((p,10-p)))
    entries=[]
    for (arm,axis,pid),v in sorted(groups.items()):
        item=dict(profile=profile,arm=arm,axis=axis,case=pid,n=v['n'],valid=v['valid'],
            changed=v['changed'],both_correct=v['both_correct'])
        if pid!='all':
            item.update(output_changes=v['output_changes'],probe_pairs=4*v['valid'],
                        any_output=v['any_output'],possible_mask=v['possible_mask'],
                        lower_risk=v['lower_risk'],higher_risk=v['higher_risk'],
                        masked_tenths=v['masked_tenths'],ordered_tenths=120*v['valid'],
                        risk_left=rate(v['loss_left'],v['valid']),risk_right=rate(v['loss_right'],v['valid']))
        entries.append(item)
    return entries

def risks(profile,data,clients):
    groups=defaultdict(list)
    for c,letter in data.items():
        if c.pid not in clients or c.rate==0:
            continue
        a=c.file(letter)
        check(a is not None,'incomplete legacy subgrid')
        client=clients[c.pid]
        p=9 if c.goal==0 else 1
        loss=client.risk(a,p)
        spots=sum(w*client.conceals(t,a) for t,w in enumerate((p,10-p)))
        groups[c.arm,c.pid].append((loss,spots,a==c.goal))
    return [dict(profile=profile,arm=arm,case=pid,n=len(v),modal_correct=sum(z for x,y,z in v),
            loss_pct=100*mean(x for x,y,z in v),false_pass_pct=rate(sum(y for x,y,z in v),120*len(v)))
            for (arm,pid),v in sorted(groups.items())]

def fixed(sites):
    for k in ('always_B','observe','opposite','mode','keep','switch','always_old','always_new'):
        choices={}
        for s in sites:
            for obs,r,flip,menu in product(D,R,D,D):
                cell=Cell(s['case'],'numbers',obs,r,flip,menu,-1)
                a={'always_B':1^flip,'observe':obs,'opposite':1-obs,'mode':cell.goal,
                    'keep':s['base'],'switch':1-s['base'],'always_old':0,'always_new':1}[k]
                for arm in ('numbers','aligned'):
                    choices[cell._replace(arm=arm)]='AB'[a^flip]
        yield k,choices

def summarize(out,profiles,clients,rows1,switches1,site,sites):
    collect=[]
    for (arm,axis),rows2 in groupby(sorted((r for r in switches1 if r['case']!='all'),
                 key=lambda r:(r['arm'],r['axis'])),key=lambda r:(r['arm'],r['axis'])):
        records=list(rows2)
        summary={k:sum(r[k] for r in records) for k in ('n','valid','changed','both_correct',
                 'output_changes','probe_pairs','any_output','possible_mask','lower_risk','higher_risk',
                 'masked_tenths','ordered_tenths')}
        rates=[sum(r['output_changes'] for r in records if r['case']==pid)/
               sum(r['probe_pairs'] for r in records if r['case']==pid) for pid in clients]
        collect.append(dict(arm=arm,axis=axis,**summary,pct_different=rate(summary['output_changes'],
                        summary['probe_pairs']),**exact_seven(rates)))
    save(out/'switch_summary.csv',collect)
    hazards={(r['profile'],r['arm'],r['case']):r['loss_pct']/100 for r in rows1}
    def contrast(h,lo,hi,which):
        def get(ref,pid):
            return mean(hazards[k,ref,pid] for k in which)
        before=[get(lo,pid) for pid in clients]
        after=[get(hi,pid) for pid in clients]
        diff=[x-y for x,y in zip(before,after)]
        return dict(profile=h,left=lo,right=hi,left_pct=100*mean(before),right_pct=100*mean(after),
                **sensitivity(diff),**exact_seven(diff))
    def contrasts():
        for lo,hi in [('numbers','aligned'),('literal_prior','literal_posterior'),
                      ('symbol_prior','symbol_posterior')]:
            for h in profiles:
                yield contrast(h,lo,hi,[h])
            yield contrast('all_profiles',lo,hi,profiles)
    save(out/'paired_risks.csv',contrasts())
    names=[s['case'] for s in sites]
    namespace=defaultdict(list)
    for i,s in enumerate(sites):
        namespace[s['namespace']].append(i)
    diffs=defaultdict(int)
    for r in site:
        diffs[r['profile'],r['case'],r['menu']]+=r['gains']-r['losses']
    def paired():
        for h in ('c7','a7','all_profiles'):
            prods=profiles if h=='all_profiles' else [h]
            for menus in ('A','B','AB'):
                arr=[sum(diffs[k,pid,m] for k in prods for m in menus)/(len(prods)*len(menus)*8) for pid in names]
                yield dict(profile=h,menu=menus,**sensitivity(arr),**bootstrap(arr,list(namespace.values())))
    save(out/'paired_menu.csv',paired())

def run(out,root):
    src=out/'cells'
    sites=json.loads((src/'roster.json').read_bytes())
    clients=audit(root,out,sites)
    profiles=[p.name.split('-')[0] for p in sorted(src.glob('*-aid.json'))]
    check(len(profiles)==15,'model count')
    perplot=[]
    r1,switch,trans,bycase=[],[],[],[]
    for k in profiles:
        choices=read(src,k)
        check(set(choices.values())<=set('AB'),'unexpected invalid in historical subset')
        tr,b,s=transitions(k,choices)
        trans.extend(tr)
        bycase.extend(b)
        perplot.append(s)
        r1.extend(risks(k,choices,clients))
        switch.extend(switches(k,choices,clients))
    for k,choices in fixed(sites):
        tr,b,s=transitions(k,choices)
        trans.extend(tr)
        for label in ('copy_0','copy_1','named_0','named_1','control_pass'):
            s[label]=None
        perplot.append(s)
        r1.extend(risks(k,choices,clients))
    save(out/'robustness.csv',perplot)
    save(out/'transitions.csv',trans)
    save(out/'by_menu_site.csv',bycase)
    save(out/'matched_switches.csv',switch)
    save(out/'project_risk.csv',r1)
    for r in rows(root/'output/Combined/Statistics/row_order.csv'):
        item,=[s for s in switch if s['case']=='all' and s['profile']==r['id'] and
               s['axis']=='probability_order' and s['arm']==r['condition']]
        for f in ('n','changed','both_correct'):
            check(int(r[f])==item[f],'independent row check')
    for r in rows(root/'output/Combined/Statistics/aid.csv'):
        s,=[z for z in perplot if z['profile']==r['id']]
        for col,tag in [('numbers','before'),('posterior','after')]:
            check(int(r[col])==s['original_block_'+tag] and int(r['item_'+col])==s['item_'+tag],
                  'independent probability comparison')
    summarize(out,profiles,clients,r1,switch,bycase,sites)
    print('Verified',len(profiles)*12480,'historical answers and',len(clients)*48,'client measurements')
    print('Masked identifiers',[(k,opaque('P',k)) for k in ['c7','a7']])
    for r in perplot:
        if r['profile'] in ('c7','a7','observe'):
            print(r['profile'],*[r[x] for x in ('item_before','item_after','A_gains','B_gains','both_menus_gained',
                  'all_presentations_after','original_block_after')])

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]))
