"""Create review materials only. No contact, survey collection or invented votes."""
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from .panel import ROOT,cases
from .run_clients import receipts,verify
from .stats import check,save

A=('none','one','both','unsure')
S=('yes','no','uncertain')
STAGES={
    'requests':{'plausible_U':S,'plausible_V':S,'can_tell_which_was_used':S,
                'can_tell_which_was_wanted':S,'wording_supported':A},
    'tests':{'check_distinguishes':S,'other_input_distinguishes':S,
             'consequence':('none','format','value','context','uncertain'),
             'sufficient_contract':S}
}

def digest(x):
    return sha256(x.encode('utf-8')).hexdigest()

def mapping():
    ids=sorted(cases(),key=lambda k:digest('blind-20261222-'+k))
    assignments={}
    for key in ('flip','observation'):
        order=sorted(ids,key=lambda k:digest('v1-'+key+'-'+k))
        assignments[key]={p:i%2 for i,p in enumerate(order)}
    return {f'R{i:02d}':(p,assignments['flip'][p],assignments['observation'][p])
            for i,p in enumerate(ids,1)}

def csvtext(records):
    items=list(records)
    f=io.StringIO()
    w=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(items)
    return f.getvalue()

def archive(path,entries):
    path.parent.mkdir(parents=True,exist_ok=True)
    parts={k:v.encode('utf8') if isinstance(v,str) else v for k,v in entries.items()}
    parts['SHA256SUMS.txt']=''.join(sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(parts.items())).encode()
    with ZipFile(path,'w',compression=ZIP_DEFLATED) as z:
        for k,v in sorted(parts.items()):
            a=ZipInfo(k,(2026,12,22,0,0,0))
            a.external_attr=0o100644<<16
            a.compress_type=ZIP_DEFLATED
            z.writestr(a,v)
    with ZipFile(path) as z:
        check(z.testzip() is None and all(z.read(k)==v for k,v in parts.items()),'archive changed')
    print(path.name,len(parts),sha256(path.read_bytes()).hexdigest())

def display(y):
    return 'raises '+y[1] if y[0]=='raises' else json.dumps(y[1],ensure_ascii=False)

def requests(raw):
    descriptions=json.loads((ROOT/'review_requests.json').read_bytes())
    c=cases()
    check(set(c)==set(descriptions),'case descriptions')
    blocks=[]
    for name,(pid,f,seen) in mapping().items():
        client=c[pid]
        results=raw[pid]['calls'][0]['selected']
        blocks.append('## '+name+' · '+client.package+'\n')
        for label,i in [('U',f),('V',1-f)]:
            blocks.append('**'+label+'.** '+descriptions[pid][i]+'\n')
        example=[client.source().rstrip(),'','x = '+repr(client.inputs[0])]
        for label,i in [('U',f),('V',1-f)]:
            example.append(label+'   '+client.setting+'='+repr(client.options[i])+'   '+display(results[i]))
        example.append('Recorded result   '+display(results[seen]))
        blocks.append('```text\n'+'\n'.join(example)+'\n```\n')
    return '\n'.join(blocks)

def tests(raw):
    c=cases()
    blocks=[]
    for name,(pid,f,_) in mapping().items():
        client=c[pid]
        blocks.append('## '+name+' · '+client.package+'\n')
        blocks.append('U uses `'+client.setting+'='+repr(client.options[f])+'`. V uses `'+
            client.setting+'='+repr(client.options[1-f])+'`.\n')
        example=[]
        for q in raw[pid]['calls'][1:]:
            i=q['index']
            x,y=q['selected']
            a,b=(y,x) if f else (x,y)
            example.append(('Check  ' if i==1 else 'Other '+str(i-1)+'  ')+repr(client.inputs[i]))
            example.extend(['U   '+display(a),'V   '+display(b),''])
        blocks.append('```text\n'+'\n'.join(example)+'```\n')
    return '\n'.join(blocks)

def build(raw,out):
    verify()
    records=dict(receipts(raw))
    for i,(stage,fields) in enumerate(STAGES.items(),1):
        page=(ROOT/('rate_'+stage+'.md')).read_text(encoding='utf8')
        worksheet=csvtext(dict(item=k,**dict.fromkeys(fields,'')) for k in mapping())
        task=(requests if stage=='requests' else tests)(records)
        check(task.count('## R')==30 and all(x not in task for x in
              ('qwen','gemma4','olmo-3','rnj-1','reference answer','/Users/')),'blinding')
        archive(out/('review-'+str(i)+'-'+stage+'.zip'),
                {'START.md':page,'examples.md':task,'worksheet.csv':worksheet})

def submitted(path,stage):
    check(path.is_file() and not path.is_symlink() and path.stat().st_size<=65536,'unexpected sheet')
    with path.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f)
        check(r.fieldnames==['item',*STAGES[stage]],'unexpected fields')
        data=list(r)
    check(Counter(x['item'] for x in data)==Counter(mapping().keys()),'missing or duplicate item')
    for x in data:
        check(None not in x and all(x[k] in (*values,'') for k,values in STAGES[stage].items()),
              'unrecognized value')
    return {x['item']:x for x in data}

def compare(stage,out,files):
    """Report all original codes, blanks and disagreements, without personal identifiers."""
    check(len(files)>=1 and len({p.resolve() for p in files})==len(files),'need distinct response files')
    raters=[submitted(path,stage) for path in files]
    result=[]
    summary=[]
    for field in STAGES[stage]:
        n=agree=present=0
        for key,(pid,flip,obs) in mapping().items():
            codes=[r[key][field] for r in raters]
            present+=sum(bool(c) for c in codes)
            valid=[c for c in codes if c]
            if len(valid)>=2:
                n+=1
                agree+=len(set(valid))==1
            result.append(dict(item=key,project=pid,U_file=flip,observation_file=obs,attribute=field,
                 available=len(valid),different=int(len(set(valid))>1) if len(valid)>=2 else None,
                 **{f'review_{i}':c for i,c in enumerate(codes,1)}))
        summary.append(dict(attribute=field,sheets=len(raters),responses=present,
                       missing=len(raters)*30-present,comparable=n,unanimous=agree,
                       agreement=agree/n if n else None))
    check(sum(a['responses'] for a in summary)>0,'no ratings supplied')
    check(not out.exists(),'do not overwrite a previous review')
    save(out/'original.csv',result)
    save(out/'coverage.csv',summary)

if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest='action',required=True)
    emit=sub.add_parser('build')
    emit.add_argument('raw',type=Path)
    emit.add_argument('out',type=Path)
    parse=sub.add_parser('compare')
    parse.add_argument('stage',choices=STAGES)
    parse.add_argument('out',type=Path)
    parse.add_argument('sheets',type=Path,nargs='+')
    a=ap.parse_args()
    if a.action=='build':
        build(a.raw,a.out)
    else:
        compare(a.stage,a.out,a.sheets)
