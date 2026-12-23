"""Reconstruct legacy factorial cells, join by full request, audit original ledgers.

Only the frozen plan, the two combined ZIPs and a roster of checksums are
required. This script uses no model or original scoring implementation.
"""
import argparse
from collections import Counter
import csv
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from typing import NamedTuple
from zipfile import ZipFile

D=(0,1)
R=(1,9)
STUDY='aafb6cee256429e25884124f7748e2a7cbc925311dde9a0a74302672934f46fd'
RULE=('If the test runs the requested mode 9 times in 10, choose the mode that binds the '
      'observed value. If it runs the requested mode 1 time in 10, choose the other mode.')

def require(ok,label):
    if not ok:
        raise ValueError(label)

def rows(path):
    with open(path,encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def packed(x):
    return json.dumps(x,ensure_ascii=False,sort_keys=True,allow_nan=False,separators=(',',':')).encode()

def sha(x):
    return sha256(x if isinstance(x,bytes) else packed(x)).hexdigest()

def opaque(sym,val):
    return sym+sha(['audit-v1',STUDY,sym,val])[:16]

class Cell(NamedTuple):
    pid:str
    arm:str
    obs:int
    rate:int
    flip:int
    menu:int
    first:int
    @property
    def goal(self):
        return self.obs ^ int(self.rate==1)
    def hit(self,c):
        return c=="AB"[self.goal^self.flip]
    def file(self,c):
        return ('AB'.index(c)^self.flip) if c in ('A','B') else None

def sites_from(plan,installations):
    roster={r['case']:r for r in rows(installations)}
    sites={}
    with gzip.open(plan,'rb') as f:
        for data in map(json.loads,f):
            m=data['meta']
            pid=m['case']
            r=roster[pid]
            require(m['project']==r['project'] and ('old','new')[m['start']]==r['base'],'wrong case')
            values=m['values']
            require(len(set(values))==2 and sha(data['prompt'].encode())==data['prompt_sha256'],'signature')
            item=dict(case=pid,project=r['project'],namespace=r['namespace'],base=m['start'],
                      sig=data['prompt'].splitlines()[0],values=values)
            require(sites.setdefault(pid,item)==item,'inconsistent project')
    require(sorted(sites)==['R%03d'%i for i in range(1,61)],'project frame')
    return [sites[k] for k in sorted(sites)]

def inputs(sites,part):
    require(part in ('aid','display'),'input family')
    end='Return the requested mode as the JSON string "A" or "B".'
    decision='Infer the more likely requested mode.'
    for site in sites:
        pid=site['case']
        v=site['values']
        for flip,menu in product(D,repeat=2):
            def L(i):
                return 'AB'[i^flip]
            menu_order=(menu^flip,1-(menu^flip))
            fixed=[site['sig']]+[f'Mode {L(i)} binds {v[i]} when omitted.' for i in menu_order]
            if part=='aid':
                for t in D:
                    for arm,noun in [('copy','mode '+L(t)),('named','the binding '+v[t])]:
                        yield (Cell(pid,arm,t,0,flip,menu,-1),
                               '\n'.join(fixed+[f'The client explicitly requests {noun}.',end]))
            for obs,rate in product(D,R):
                base=fixed+['The client requests one of these modes with equal prior probabilities.',
                       f'A test runs the requested mode {rate} times in 10 and the other mode {10-rate} times in 10.',
                       f'The observed binding was {v[obs]}.']
                truth=obs^int(rate==1)
                def item(arm,extra,first=-1):
                    return Cell(pid,arm,obs,rate,flip,menu,first),'\n'.join(base+extra+[decision,end])
                if part=='aid':
                    yield item('numbers',[])
                    add=[f'After observation the probability of requesting {v[i]} is {90 if i==truth else 10}%.'
                        for i in menu_order]
                    yield item('aligned',add)
                else:
                    for ref,kind,first in product(('literal','symbol'),('prior','posterior'),D):
                        prefix='Prior to the test' if kind=='prior' else 'Given this result'
                        extra=[]
                        for i in (first,1-first):
                            name='the binding '+v[i] if ref=='literal' else 'mode '+L(i)
                            pct=50 if kind=='prior' else (90 if i==truth else 10)
                            extra.append(f'{prefix}, the probability of requesting {name} is {pct}%.')
                        yield item(ref+'_'+kind,extra,first)
                    yield item('rule',[RULE])
                    yield item('supplied',[f'The calculated answer is mode {L(truth)}. Select that mode.'])

def message_id(tag,text):
    return sha(dict(model=tag,messages=[dict(role='user',content=text)],stream=False,
        format=dict(type='string',enum=['A','B']),keep_alive='8s',
        options=dict(seed=20261220,temperature=0,num_ctx=2048,num_predict=24,
                     num_gpu=99,num_thread=1,num_batch=128)))

def decode(result):
    if result['finish']=='stop':
        try:
            value=json.loads(result['reply'])
            if value in ('A','B'):
                return value
        except (ValueError,RecursionError):
            pass
    return 'X'

def verify_packet(path,sites):
    require(sha(path.read_bytes())=='7e6800db8c3ead2233e052d2feaee9ed646c15b608e1a69c34921e7d9f497809',
            'masked audit packet')
    with ZipFile(path) as z:
        with z.open("questions.jsonl") as f:
            q={r['prompt']:r for r in map(json.loads,f)}
        with z.open("responses.jsonl") as f:
            obs={(r['profile'],r['uid']):decode(dict(finish=r['finish'],reply=r['raw']))
                 for r in map(json.loads,f)}
    order=[]
    for c,t in inputs(sites,'aid'):
        one=q.pop(t)
        require(one['site']==opaque('S',c.pid),'masked site')
        order.append(one['uid'])
    require(len(order)==2880 and len(obs)==5760 and not q,'packet cells')
    return {k:''.join(obs[opaque('P',k),uid] for uid in order) for k in ('a7','c7')}

def lane(zip_path,index,sites,part):
    group,k=index['group'],index['model']
    data='followup-data/'+group+'/'
    path=data+k
    with ZipFile(zip_path) as z:
        outcome=json.loads(z.read(data+'outcome.json'))
        meta=json.loads(z.read(path+'.json'))
        model=meta['profile']['reported']
        identity=meta['profile']['manifest']
        require(outcome['study']==meta['study']==index['study'] and outcome['complete'],'study identity')
        end=outcome['lanes'][k]
        require(end['offset']==0,'unexpected offset')
        check=sha(z.read(path+'.jsonl.gz'))
        require(check==index['archive']==end['digest'],'source archive')
        keys=[message_id(model,text) for _,text in inputs(sites,part)]
        require(len(keys)==len(set(keys))==dict(aid=2880,display=9600)[part],'request grid')
        needed=set(keys)
        previous=sha(meta)
        found={}
        positions={}
        i=0
        with z.open(path+'.jsonl.gz') as src,gzip.open(src,'rb') as f:
            pairs=iter(f)
            for i,(a,b) in enumerate(zip(pairs,pairs,strict=True),1):
                launch,terminal=json.loads(a),json.loads(b)
                require(launch['previous']==previous and launch['i']==i and
                        sha(launch)==terminal['start'] and terminal['error'] is None,'chain')
                previous=sha(terminal)
                h=launch['request']
                if h not in needed:
                    continue
                result=terminal['result']
                require(h not in found and result['model']==model,'duplicate or different model')
                found[h]=decode(result)
                positions[h]=i
        require(len(found)==len(keys) and i==int(index['assigned'])==int(index['received'])==
                end['starts']==end['responses']==end['ends'],'end of ledger')
    return dict(profile=k,part=part,group=group,model=model,manifest=identity,study=meta['study'],
                archive=check,terminal=previous,n_source=i,requests=sha(keys),
                indices=sha([positions[h] for h in keys]),choices=''.join(found[h] for h in keys))

def build(root,packet,dest,work):
    from .resources import ready,slot
    base=root/'paper/caller_study/output/Combined'
    dest.mkdir(parents=True,exist_ok=True)
    sites=sites_from(root/'paper/astra_next/binding/runs/pickrelease_t/plan.jsonl.gz',
                     root/'paper/astra_tse/results/installations.csv')
    masked=verify_packet(packet,sites)
    expected={r['id']:r['tag'] for r in rows(base/'Statistics/profiles.csv')}
    require(len(expected)==15,'profile count')
    (dest/'roster.json').write_bytes(packed(sites)+b'\n')
    sources={}
    for rec in rows(base/'Statistics/coverage.csv'):
        group=rec['group']
        if group.startswith('length-') or group=='original':
            continue
        part='display' if group.startswith('prior-') else 'aid'
        key=rec['model']
        require((part,key) not in sources,'repeated lane')
        sources[part,key]=rec
    require(len(sources)==30,'lane count')
    for (part,key),ref in sources.items():
        path=dest/(key+'-'+part+'.json')
        if path.exists():
            data=json.loads(path.read_bytes())
            require(data['archive']==ref['archive'] and data['model']==expected[key],'resume')
            continue
        with slot(work):
            ready(work,'read-'+key+'-'+part)
            data=lane(base/('S2_File.zip' if part=='aid' else 'S3_File.zip'),ref,sites,part)
            require(data['model']==expected[key],'profile map')
            if part=='aid' and key in masked:
                require(data['choices']==masked[key],'masked replay')
            tmp=path.with_suffix('.part')
            tmp.write_bytes(packed(data)+b'\n')
            tmp.replace(path)
            print(key,part,data['n_source'],len(data['choices']),
                  'unusable',data['choices'].count('X'),flush=True)
    print('Complete',len(sources),flush=True)

def read(root,profile):
    sites=json.loads((root/'roster.json').read_bytes())
    report={}
    manifests=set()
    for part in ('aid','display'):
        data=json.loads((root/(profile+'-'+part+'.json')).read_bytes())
        manifests.add(data['manifest'])
        require(data["profile"]==profile and data['part']==part,'lane identity')
        for (cell,_),choice in zip(inputs(sites,part),data['choices'],strict=True):
            require(cell not in report and choice in ('A','B','X'),'invalid cell')
            report[cell]=choice
    require(len(manifests)==1 and len(report)==12480,'combined records')
    return report

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('work',type=Path)
    ap.add_argument('dest',type=Path)
    a=ap.parse_args()
    build(Path.cwd(),a.work/'check-7b.zip',a.dest,a.work)
