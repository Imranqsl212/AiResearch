"""Validate private notebook outputs against the locked design, then score locally.

No network calls. Keep invalid terminal answers distinct from lost launches.
A second receipt cannot overwrite a launch, even one without a usable answer.
The hashes check consistency and provenance, not remote hardware attestation.
"""
import argparse
from datetime import datetime
import gzip
import json
from pathlib import Path
import re
from . import schedule,score
from .accelerator import body
from .package import BINARY,ENGINE,STOP,configuration,layout,ordered,worker
from .run_clients import require,receipts,verify
from .stats import save

FIRST='2026-12-22T14:25:00Z'  # first full minute after OSF's displayed registration minute

def timestamp(value):
    dt=datetime.fromisoformat(value)
    require(dt.tzinfo and dt.utcoffset().total_seconds()==0,'non-UTC time')
    return dt.timestamp()

def obj(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=200000,'unexpected JSON')
    raw=path.read_bytes()
    item=json.loads(raw)
    require(raw==worker.encode(item)+b'\n','noncanonical object '+path.name)
    return item

def check_profile(meta,asset,machine):
    p=meta['profile']
    require(p['engine']==BINARY and p['version']==ENGINE['version'],'engine')
    require(p['model']==asset['tag'] and p['reported'].lower()==p['model'].lower(),'tag')
    require(p['manifest']==asset['manifest'] and
            p['layers']==[l['digest'] for l in asset['parts']],'layers')
    require(str(p['device']) in machine['devices'],'GPU')
    require(p['thinking']==('thinking' in p['capabilities']),'reasoning mode')
    require(re.fullmatch('[a-f0-9]{64}',p['template']) and
            (p['tokenizer_info'] is None or re.fullmatch('[a-f0-9]{64}',p['tokenizer_info'])),
            'template/tokenizer')
    require(meta['preflight']['model']==p['reported'] and meta['preflight']['vram_mib']>0,
            'preflight unavailable')
    return p

def raw_rows(path,limit):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<16000000,
            'unexpected ledger')
    with gzip.open(path,'rb') as f:
        for i,x in enumerate(iter(lambda:f.readline(16384),b''),1):
            require(i<=limit*2 and x.endswith(b'\n'),'row count or size')
            r=json.loads(x)
            require(worker.encode(r)==x[:-1],'noncanonical ledger')
            yield r,worker.sha(x[:-1])

def result_value(answer,row,mode):
    # Convert the Boolean variant to the letter selecting the same physical file
    # in its source layout. The raw answer remains in the output archive.
    v=schedule.parse(answer,mode)
    if v is None:
        return score.INVALID
    return row.letter(schedule.chosen(row,v,mode))

def read_lane(path,meta,summary,items,began,finished,stop):
    require(worker.digest(path)==summary['digest'],'compressed ledger changed')
    mode=meta['mode']
    p=meta['profile']
    prev=worker.sha(worker.encode(meta))
    offset=meta['offset']
    require(summary['offset']==offset and offset<=len(items),'offset')
    stream=iter(raw_rows(path,len(items)-offset))
    last=began
    starts=ends=received=0
    for launch,token in stream:
        i=offset+starts+1
        require(set(launch)=={'i','utc','request','previous'} and launch['i']==i
                and launch['previous']==prev,'broken launch chain')
        at=timestamp(launch['utc'])
        require(last<=at<=finished and at<stop,'launch timestamp')
        row,text=items[i-1]
        msg=body(p['reported'],text,mode,p['thinking'])
        require(launch['request']==worker.sha(worker.encode(msg)),'request mismatch')
        starts+=1
        t=next(stream,None)
        end=None
        why='no_terminal'
        label=score.MISSING
        if t is not None:
            end,prev=t
            require(set(end)=={'start','utc','result','error'} and end['start']==token,
                    'foreign terminal')
            ends+=1
            last=timestamp(end['utc'])
            require(at<=last<=finished,'terminal time')
            r=end['result']
            if r is None:
                require(bool(end['error']),'unrecorded interruption')
                why='error'
            else:
                require(end['error'] is None and r['model']==p['reported'] and
                        r['vram_mib']>0 and 0<r['prompt_n']<4096-msg['options']['num_predict']
                        and isinstance(r['reply'],str),'invalid device, context or response')
                received+=1
                label=result_value(r['reply'],row,mode)
                why='invalid' if label==score.INVALID else 'valid'
        yield row,dict(i=i,launch=launch['utc'],request=launch['request'],state=why,letter=label,
                       raw=end['result']['reply'] if end and end['result'] else None,
                       terminal=end['utc'] if end else '',finish=end['result']['finish']
                       if end and end['result'] else '')
    require((starts,ends,received)==tuple(summary[k] for k in ('starts','ends','received')),
            'inconsistent coverage')

def read_run(folder,receipt_dir):
    """Folder has public-safe local.json, submitted.json and result/panel/*."""
    local=obj(folder/'local.json')
    mode=local['mode']
    submitted=json.loads((folder/'submitted.json').read_bytes())
    if 'bundle' in local:
        from . import series_set
        series_set.verify(local,receipt_dir)
        require(local['slug']==local['parent']+'-'+mode and mode in series_set.MODES,'series name')
    require(submitted['data']==dict(study=local.get('bundle',local['study']),version=1),'ambiguous revision')
    require(timestamp(FIRST)<=timestamp(local['created'])<=timestamp(submitted['utc'])<STOP,
            'must follow registration')
    study=configuration(mode,receipt_dir,local['cap']-220,STOP-240,local['offsets'],local.get('loader'))
    token=worker.sha(worker.encode(study))
    require(local['study']==token and len(study['inputs'])==local['count'] and
            sorted(local['profiles'])==sorted(study['offsets']),'study identity')
    if (folder/'upload/run.ipynb').exists():
        require(worker.digest(folder/'upload/run.ipynb')==local['notebook'],'notebook changed')
    root=folder/'result/panel'
    outcome=obj(root/'outcome.json')
    finished=timestamp(outcome['finished'])
    require(outcome['study']==token and timestamp(local['created'])<=finished,'outcome identity')
    require(set(outcome['lanes'])<=set(study['offsets']),'foreign lane')
    require(all((root/(k+'.jsonl.gz')).exists()==(k in outcome['lanes'])
                for k in study['offsets']),'hidden ledger')
    expected=not outcome['errors'] and set(study['offsets'])==set(outcome['lanes']) and all(
        s['starts']==s['ends']==s['received']==len(study['inputs'])-s['offset']
        for s in outcome['lanes'].values())
    require(outcome['complete'] is expected,'inconsistent outcome flag')
    data={}
    if not outcome['lanes']:
        return local,outcome,data
    machine=obj(root/'machine.json')
    began=timestamp(machine['started'])
    require(machine['study']==token and machine['architecture']=='x86_64' and
            timestamp(local['created'])<=began<=finished,'worker identity')
    items=ordered(receipt_dir,mode)
    for asset in study['assets']:
        key=asset['key']
        if key not in outcome['lanes']:
            continue
        meta=obj(root/(key+'.json'))
        require(meta['study']==token and meta['mode']==mode and meta['offset']==study['offsets'][key],
                'lane identity')
        profile=check_profile(meta,asset,machine)
        if 'loader' in study:
            from .rnj_loader import RNJ_BLOB,RNJ_HEADER,RNJ_LOADER,RNJ_OPTION
            mark=profile.get('loader',{})
            expect=dict(loader=RNJ_LOADER,blob=RNJ_BLOB,option=RNJ_OPTION,header=RNJ_HEADER,
                        layers=32,advertised_window=32768,mask=[0]*32)
            require(key=='rnj' and all(mark.get(k)==x for k,x in expect.items()) and
                    all(re.fullmatch('[a-f0-9]{64}',mark.get(f,'')) for f in ('server','launcher')),
                    'missing Rnj runtime record')
        else:
            require('loader' not in profile, 'unexpected loader')
        ledger=dict(read_lane(root/(key+'.jsonl.gz'),meta,outcome['lanes'][key],items,
                              began,finished,study['stop']))
        require(len(ledger)==outcome['lanes'][key]['starts'],'duplicate calls')
        data[key]=(profile,ledger)
    return local,outcome,data

def merge(records,profiles,mode,key,profile,ledger,offset):
    identity={k:v for k,v in profile.items() if k not in ('device',)}
    require(profiles.setdefault(key,identity)==identity,'profile fingerprint changed')
    sink=records.setdefault((mode,key),{})
    require(offset==len(sink),'gap or repeated launch')
    for row,entry in ledger.items():
        require(row not in sink and entry['i']==len(sink)+1,'out of order')
        sink[row]=entry

def gather(folders,receipt_dir):
    records={}
    profiles={}
    runs=[]
    names=set()
    latest_main=0
    first_extra=STOP+1
    for folder in folders:
        local,outcome,data=read_run(folder,receipt_dir)
        require(local['slug'] not in names,'duplicate run')
        names.add(local['slug'])
        mode=local['mode']
        if mode=='main':
            latest_main=max(latest_main,timestamp(outcome['finished']))
        elif mode!='equipment':
            first_extra=min(first_extra,timestamp(local['created']))
        for k,offset in local['offsets'].items():
            summary=outcome['lanes'].get(k,{})
            if k in data:
                p,lane=data[k]
                merge(records,profiles,mode,k,p,lane,offset)
            runs.append(dict(name=local['slug'],mode=mode,profile=k,digest=local['study'],
                   loader=local.get('loader','default'),
                   finished=outcome['finished'],offset=offset,planned=local['count']-offset,
                   launched=summary.get('starts',0),terminal=summary.get('received',0),
                   issue=outcome['errors'].get(k,outcome['errors'].get('setup',''))))
    if first_extra<=STOP:
        planned=len(ordered(receipt_dir,'main'))
        require(latest_main<first_extra and all(
            len(records.get(('main',k),{}))==planned for k in schedule.PROFILES),'early secondary')
    return records,profiles,runs

def planned_tables(mode,items,records):
    for key in layout(mode):
        observed=records.get((mode,key),{})
        for i,(r,text) in enumerate(items,1):
            data=observed.get(r,{})
            label=data.get('letter',score.MISSING)
            yield dict(profile=key,sequence=i,**vars(r),prompt_sha256=schedule.digest(text),
                       state=data.get('state','unlaunched'),letter=label,
                       physical=score.choose(r,label),launch=data.get('launch',''),
                       request=data.get('request',''),terminal=data.get('terminal',''),
                       finish=data.get('finish',''))

def replies(records,mode):
    return {k:{r:entry['letter'] for r,entry in records.get((mode,k),{}).items()}
            for k in layout(mode)}

def validate(receipt_dir,out,folders):
    verify()
    clients={}
    for pid,r in receipts(receipt_dir):
        require(timestamp(FIRST)<=timestamp(r['started'])<=timestamp(r['ended'])
                <=timestamp(r['repeat_start'])<=timestamp(r['repeat_end']),'client time')
        clients[pid]=score.make_trace(r)
    records,profiles,runs=gather(folders,receipt_dir)
    if runs:
        save(out/'jobs.csv',runs)
    if profiles:
        out.mkdir(exist_ok=True,parents=True)
        (out/'fingerprints.json').write_bytes(worker.encode(profiles)+b'\n')
    for mode in schedule.FORMATS:
        if mode!='main' and mode not in {r['mode'] for r in runs}:
            continue
        items=ordered(receipt_dir,mode)
        save(out/(mode+'_ledger.csv'),planned_tables(mode,items,records))
        print(mode,len(items),'per profile',[(k,len(records.get((mode,k),{}))) for k in layout(mode)])
    fit=score.estimate(out,clients,replies(records,'main'),bool(runs))
    print(json.dumps(fit,sort_keys=True))
    return clients,records

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('receipt_dir',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('runs',type=Path,nargs='*',help='Chronological list, only submitted notebooks')
    a=ap.parse_args()
    validate(a.receipt_dir,a.out,a.runs)
