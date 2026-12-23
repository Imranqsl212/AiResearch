"""Follow an actual matched pair from requests to code and receiver observations.

Selection of the worked example was exploratory, after looking at outcomes.
"""
from pathlib import Path
from zipfile import ZipFile
import gzip
import json
import sys
from .legacy_extract import rows,inputs,message_id,sha,packed,Cell,opaque
from .stats import check,save

def evidence(site,archive,out,model):
    base='followup-data/prior-seven/'+model
    meta=json.loads(archive.read(base+'.json'))
    tag=meta['profile']['reported']
    cells=[Cell('R027','literal_posterior',1,9,1,0,first) for first in (0,1)]
    pair={key:t for key,t in inputs([site],'display') if key in cells}
    texts=[pair[c] for c in cells]
    lines=[t.splitlines() for t in texts]
    check(lines[0][6:8]==lines[1][7:5:-1] and lines[0][:6]==lines[1][:6] and lines[0][8:]==lines[1][8:],
               'the only difference must be row order')
    want=[message_id(tag,t) for t in texts]
    with archive.open(base+'.jsonl.gz') as src,gzip.open(src,'rb') as f:
        taken={}
        stream=iter(f)
        previous=sha(meta)
        for i,(a,b) in enumerate(zip(stream,stream,strict=True),1):
            first,last=map(json.loads,[a,b])
            check(first['previous']==previous and first['i']==i and last['start']==sha(first),'chain')
            previous=sha(last)
            h=first['request']
            if h in want:
                j=want.index(h)
                result=last['result']
                reply=json.loads(result['reply'])
                check(result['finish']=='stop' and result['model']==tag and reply in ('A','B') and
                      j not in taken and reply=='BA'[j],'observed reply')
                file=cells[j].file(reply)
                taken[j]=dict(position=i,requested_sha256=h,launch_sha256=sha(first),
                            terminal_sha256=previous,model=tag,manifest=meta['profile']['manifest'],
                            quant=meta['profile']['quant'],template=meta['profile']['template'],
                            interface=meta['profile']['version'],observed_utc=last['utc'],
                            audit_key=opaque('P',model),prompt=j,choice=reply,
                            setting=site['values'][file],variant=('new_patch','new')[file],
                            requested_setting_probability=(0.1,0.9)[file])
    check(len(taken)==2,'missing pair')
    for j in (0,1):
        dest=out/f'prompt{j}.txt'
        if dest.exists():
            check(dest.read_bytes()==texts[j].encode(),'profile prompt drift')
        else:
            dest.write_bytes(texts[j].encode())
    return [taken[j] for j in (0,1)]

def witness(out,source,transcript=None):
    dest=out/'Witness'
    dest.mkdir(exist_ok=True)
    sites=json.loads((out/'cells/roster.json').read_bytes())
    site,=[r for r in sites if r['case']=='R027']
    check(site['values']==['False','True'] and site['base']==1,'wrong program')
    with ZipFile(transcript or source/'output/Combined/S3_File.zip') as z:
        table=[row for k in ('c7','a7') for row in evidence(site,z,dest,k)]
    save(dest/'replies.csv',table)
    decoder=[r for r in rows(out/'decoder_probes.csv') if r['package']=='msgpack' and r['group']=='fresh']
    trace=[]
    with gzip.open(source/'records/new_calls.jsonl.gz','rb') as f:
        for a,b in map(json.loads,f):
            t=a['task']
            if t['case']!='R027' or t['choice'] is not None or t['side']!='new':
                continue
            check(b['start']==sha(a) and len(b['call']['seen'])>0,'untraced caller')
            idx=t['probe']
            for r in decoder:
                if int(r['probe'])!=idx:
                    continue
                opt=int(not t['edit'])
                val=b['call']['observation']
                check(val[0]=='ok','no bytes')
                trace.append(dict(position=t['position'],variant=t['variant'],setting=site['values'][opt],
                      target=t['target'],tree=t['tree'],probe=idx,trace_entries=len(b['call']['seen']),
                      launch=sha(a),terminal=sha(b),call_utc=b['utc'],hex=val[1],
                      decoder=r['decoder'],read=r['after' if opt else 'before']))
    check(len(trace)==16,'missing link')
    save(dest/'consumers.csv',trace)
    print('Matched evidence',[(r['position'],r['choice'],r['setting']) for r in table])

if __name__=='__main__':
    witness(*map(Path,sys.argv[1:]))
