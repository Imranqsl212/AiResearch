"""Exploratory downstream read of all archived MessagePack and simplejson cases.

No new model inference. Preserve the earlier encoder outputs. Observe client
values or failure classes under two fixed decoders, without modifying inputs.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import json
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from .legacy_analysis import validate_trace
from .legacy_extract import rows,sha,packed,read,Cell,D,R
from .stats import save,check

ARCHIVE='3b60763c1373dd60f398488069bcdc703cd08a711477b5d480eecc9f9626f47e'
SOURCE='https://files.pythonhosted.org/packages/4d/f2/bfb55a6236ed8725a96b0aa3acbd0ec17588e6a2c3b62a93eb513ed8783f/msgpack-1.1.2.tar.gz'
ROOT=Path(__file__).resolve().parent
NAMES=('msgpack','simplejson')
COUNTS={'fresh':(4,4),'source':(23,2)}

def collect(root):
    selected=[]
    for group,counts in COUNTS.items():
        table=rows(root/'results'/(group+'_calls.csv'))
        raw=(root/'records'/('new_calls.jsonl.gz' if group=='fresh' else 'source_calls.jsonl.gz'))
        data=validate_trace(raw,table)
        for package,n in zip(NAMES,counts):
            for i in range(n):
                pair=[data[package,s,i,'omit'] for s in ('new_patch','new')]
                check(pair==[data[package,'old',i,s] for s in ('old','new')],'cross-version check')
                selected.append(dict(group=group,package=package,probe=i,candidates=pair))
    check(len(selected)==33,'all probes')
    return selected

def read_results(archive,inputs):
    check(archive.stat().st_size==173581 and sha(archive.read_bytes())==ARCHIVE,'archive hash')
    with TemporaryDirectory(prefix='typed-reader-') as d:
        p=Path(d)/'pure.zip'
        with tarfile.open(archive,'r:gz') as f,ZipFile(p,'w') as w:
            for name in ('__init__','exceptions','ext','fallback'):
                path='msgpack/'+name+'.py'
                item=f.getmember('msgpack-1.1.2/'+path)
                check(item.isfile() and 0<item.size<120000,path)
                w.writestr(path,f.extractfile(item).read())
        result=subprocess.run([sys.executable,'-I','-B','-S',str(ROOT/'reader.py')],cwd=d,
              env={'LANG':'C','LC_ALL':'C','MSGPACK_PUREPYTHON':'1'},
              input=packed(inputs),capture_output=True,timeout=15)
        if result.returncode:
            raise RuntimeError(result.stderr.decode()[-750:])
        data=json.loads(result.stdout)
        check(data['isolation']=='read-only-v1' and data['version']=='1.1.2','decoder identity')
        return data

def aggregate(out,data):
    summaries=[]
    for pkg in NAMES:
        for group in COUNTS:
            subset=[r for r in data['results'] if r['group']==group and r['package']==pkg]
            for mode in sorted({r['decoder'] for r in subset}):
                items=[r for r in subset if r['decoder']==mode]
                check(len(items)==COUNTS[group][NAMES.index(pkg)],'read coverage')
                q=Counter()
                for r in items:
                    q['wire_or_error_changes']+=r['wire_changes']
                    q['read_changes']+=r['read_changes']
                    q['two_normal_different']+=int(r['read_changes'] and r['before_status']==r['after_status']=='value')
                    q['only_one_value']+=int((r['before_status']=='value')!=(r['after_status']=='value'))
                    q['both_failed']+=int(r['before_status']!='value' and r['after_status']!='value')
                summaries.append(dict(package=pkg,group=group,decoder=mode,inputs=len(items),**q))
    save(out/'decoder_summary.csv',summaries)
    columns=('group','package','probe','decoder','before_status','after_status',
             'wire_changes','read_changes','before','after')
    check(all(set(r)==set(columns) for r in data['results']),'decoder columns')
    save(out/'decoder_probes.csv',({c:r[c] for c in columns} for r in data['results']))

def trace_switches(out,data):
    profiles=sorted(f.name.split('-')[0] for f in (out/'cells').glob('*-aid.json'))
    events=[]
    for model in profiles:
        choices=read(out/'cells',model)
        for pid,package in [('R027','msgpack'),('R049','simplejson')]:
            for arm,obs,r,f,m in product(('literal_posterior','symbol_posterior'),D,R,D,D):
                x=Cell(pid,arm,obs,r,f,m,0)
                y=x._replace(first=1)
                a,b=x.file(choices[x]),y.file(choices[y])
                check(a in D and b in D,'missing selection')
                for s in data['results']:
                    if s['package']!=package or s['group']!='fresh' or s['decoder'] not in ('unpackb','strict_json'):
                        continue
                    events.append(dict(profile=model,case=pid,arm=arm,obs=obs,rate=r,flip=f,menu=m,
                           letter0=choices[x],letter1=choices[y],file0=a,file1=b,modal=x.goal,
                           probe=s['probe'],different_output=int(a!=b and s['wire_changes']),
                           different_read=int(a!=b and s['read_changes'])))
    save(out/'consumer_links.csv',events)
    for arm in ('literal_posterior','symbol_posterior'):
        sel=[r for r in events if r['case']=='R027' and r['arm']==arm]
        print(arm,len(sel)//4,'pairs',sum(r['file0']!=r['file1'] for r in sel)//4,'switches',
              sum(r['different_output'] for r in sel),'changed outputs',
              sum(r['different_read'] for r in sel),'changed reads')

def run(root,archive,out):
    inputs=collect(root)
    check(sha(packed(inputs))==sha(packed(collect(root))),'input identity')
    data=read_results(archive,inputs)
    result=dict(data,archive=ARCHIVE,inputs_hash=sha(inputs),source=SOURCE)
    (out/'decoder_receipt.json').write_bytes(packed(result)+b'\n')
    aggregate(out,result)
    trace_switches(out,result)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
