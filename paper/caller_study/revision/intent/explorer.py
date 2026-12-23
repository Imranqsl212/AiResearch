"""Build an offline interactive supplement exclusively from verified observations."""
import csv
import json
from pathlib import Path
from .legacy_extract import inputs
from .panel import cases,ROOT
from .run_clients import verify,receipts
from .stats import check
from .schedule import grid,BITS,ARMS,plan,digest,PROFILES

def rows(path):
    with path.open(encoding='utf8') as f:
        yield from csv.DictReader(f)

def load(path):
    return json.loads(path.read_bytes())

def format_read(x):
    if x[0]=='decoder_error':
        return x[1]
    def show(v):
        t,z=v
        if t=='dict':
            return '{'+', '.join(show(k)+': '+show(w) for k,w in z)+'}'
        if t=='list':
            return '['+', '.join(map(show,z))+']'
        if t=='bytes':
            return repr(bytes.fromhex(z))
        return repr(z)
    return show(x[1])

def witness(old):
    cells=old/'cells'
    sites=load(cells/'roster.json')
    subset={j:(q,msg) for j,(q,msg) in enumerate(inputs(sites,'display'))
            if q.pid=='R027' and q.arm=='literal_posterior'}
    check(len(subset)==32,'incomplete archived factorial')
    traces={}
    for r in rows(old/'Witness/consumers.csv'):
        key=''.join([r['probe'],str(int(r['setting']=='True')),str(int(r['decoder']=='raw_bytes'))])
        check(key not in traces and int(r['trace_entries'])>0,'decoder trace')
        traces[key]=dict(hex=r['hex'],read=format_read(json.loads(r['read'])),file=r['target'])
    check(len(traces)==16,'decoder coverage')
    public={}
    for r in rows(old.parent/'Diagnostics/kombu_receivers.csv'):
        setting=str(int(r['binary_type']=='True'))
        if r['case']=='upstream':
            check(r['matches']=='1' and setting not in public,'public comparison')
            public[setting]=int(r['observed_bytes'])
            continue
        key=r['case']+setting
        baseline=traces[key+'0']
        check(len(baseline['hex'])==2*int(r['observed_bytes']) and key+'2' not in traces,
              'MessagePack size or identity')
        val=baseline['read']
        if r['status']=='DecodeError':
            check(r['inner']==val,'exception chain')
            val='DecodeError ('+val+')'
        else:
            check(r['status']=='value' and not r['inner'],'client success')
        traces[key+'2']=dict(baseline,read=val,correct=r['matches']=='1')
    check(len(traces)==24 and public=={'0':158,'1':156},'Kombu coverage')
    prompts={}
    def index(r):
        return ''.join(map(str,r[2:]))
    for q,m in subset.values():
        prompts[index(q)]=m
    profiles={}
    labels={}
    for file in sorted(cells.glob('*-display.json')):
        rec=load(file)
        check(len(rec['choices'])==9600,'display length')
        p=rec['profile']
        labels[p]=rec['model']
        profiles[p]={index(q):rec['choices'][i] for i,(q,_) in subset.items()}
    check(len(profiles)==15,'profile coverage')
    for r in rows(old/'Witness/replies.csv'):
        p=next(p for p,name in labels.items() if name==r['model'])
        key='1910'+r['prompt']
        check(profiles[p][key]==r['choice'] and
              prompts[key]==(old/'Witness'/('prompt'+r['prompt']+'.txt')).read_text(),
              'witness failed')
    return dict(traces=traces,public=public,prompts=prompts,profiles=profiles,labels=labels)

def follow_up(folder,calibration,specs,dictionary):
    """Store supplemental replies by the corresponding main prompt number.

    Two of the schedules have the exact primary text. The Boolean response
    is represented by file number, which need not equal the Boolean value.
    """
    result={}
    for mode in ('table','repeat','value','reason'):
        src=folder/(mode+'_ledger.csv')
        if not src.is_file():
            continue
        expected=('think',) if mode=='reason' else PROFILES
        tasks={}
        for i,(q,text) in enumerate(plan(calibration,mode),1):
            if q.arm not in ARMS:
                continue
            k=q.key().rsplit('.',1)[0]
            sequence,base=specs[k]
            lines=[dictionary.setdefault(s,len(dictionary)) for s in text.split('\n')]
            check((lines==base)==(mode in ('reason','repeat')),'incorrect alternative prompt')
            check(i not in tasks,'duplicate matched index')
            tasks[i]=(k,sequence,lines if lines!=base else None,digest(text))
        seen=set()
        for r in rows(src):
            if r['arm'] not in ARMS:
                continue
            i=int(r['sequence'])
            p=r['profile']
            k,sequence,lines,h=tasks[i]
            check(k=='.'.join(r[a] for a in ('pid','arm','flip','menu','obs','rate','first')) and
                  r['prompt_sha256']==h,'matched prompt key')
            check(p in expected and (i,p) not in seen,'profile or duplicate choice')
            seen.add((i,p))
            x=r['physical']
            if x:
                check(x in ('0','1') and r['state']=='valid' and
                      r['letter']=='AB'[int(x)^int(r['flip'])],'file selection')
            else:
                x=r['letter']
                check(x in ('X','?'),'missing label')
            a=result.setdefault(sequence,{}).setdefault(mode,
                [i,lines,['']*len(expected),[False]*len(expected)])
            j=expected.index(p)
            a[2][j]=x
            a[3][j]=r['finish']=='length'
        check(len(seen)==len(tasks)*len(expected),'incomplete matched ledger')
    return result


def panel(stats,ledger):
    local=cases()
    items={}
    calibration={}
    for k,r in receipts(stats/'Receipts'):
        c=local[k]
        calls=r['calls']
        calibration[k]=calls[0]['selected']
        outcome=[[('raises '+v[1]) if v[0]=='raises' else json.dumps(v[1],ensure_ascii=False)
                  for v in row['selected']] for row in calls]
        same=[row['selected'][0]==row['selected'][1] for row in calls]
        check(same==[x==y for x,y in outcome],'rendering would mask a type distinction')
        pair_path=stats/'Readback'/(k+'.json')
        projections=None
        if pair_path.exists():
            projections=[dict(equal=x['keys_ignored_equal'],out=[json.dumps(y,ensure_ascii=False,
                          sort_keys=True) for y in x['output']]) for x in load(pair_path)['pairs']]
        items[k]=dict(name=c.package,setting=c.setting,options=[repr(v) for v in c.options],
            code=c.source(),args=[repr(v) for v in c.inputs],out=outcome,same=same,read=projections,
            files=[r['client_files'][f'client{i}.py'] for i in BITS])
    # A single shared dictionary keeps the byte-exact one-turn prompts offline.
    models={}
    dictionary={}
    specs={}
    for sequence,(q,msg) in enumerate(plan(calibration),1):
        if q.arm not in ARMS:
            continue
        k=q.key().rsplit('.',1)[0]
        lines=[dictionary.setdefault(line,len(dictionary)) for line in msg.split('\n')]
        specs[k]=[sequence,lines]
    keys=list(dictionary)
    check(all('\n'.join(keys[j] for j in lines)==msg
              for q,msg in plan(calibration) if q.arm in ARMS
              for _,lines in [specs[q.key().rsplit('.',1)[0]]]),'display prompt changed')
    if ledger and ledger.is_file():
        for r in rows(ledger):
            if r['arm'] not in ARMS:
                continue
            key='.'.join(r[k] for k in ('pid','arm','flip','menu','obs','rate','first'))
            arr=models.setdefault(r['profile'],{})
            check(key not in arr,'duplicate prompt')
            i,lines=specs[key]
            check(i==int(r['sequence']) and digest('\n'.join(keys[j] for j in lines))==r['prompt_sha256'],
                  'selected message does not agree with ledger')
            arr[key]=r['letter']
    expected={'.'.join(r.key().split('.')[:-1]) for k,x in items.items()
              for r in grid(k,x['same'][0]) if r.arm in ARMS}
    check(all(set(d)==expected for d in models.values()),'panel grid mismatch')
    extras=follow_up(ledger.parent,calibration,specs,dictionary) if ledger and ledger.is_file() else {}
    return dict(items=items,lines=list(dictionary),prompts=specs,extra=extras,profileOrder=PROFILES,
                models={k:d for k,d in models.items() if set(d.values())!={'?'}})

def build(stats,out,ledger=None):
    verify()
    data=dict(archive=witness(stats/'Legacy'),panel=panel(stats,ledger))
    external=[r for r in rows(stats/'Diagnostics/toml_summary.csv') if r['scope']=='new']
    check({r['reader'] for r in external}=={'tomllib','tomlkit'} and
          len(external)==2 and all(t['disagreement']=='0' for t in external),'TOML readers')
    counts={tuple(map(int,(t['distinct'],t['exact_0'],t['exact_1'],t['normalized_1']))) for t in external}
    (n,kept,other,changed),=counts
    check(n==kept==other+changed,'external TOML outcomes')
    data['external']=dict(n=n,kept=[kept,other],changed=changed)
    payload=json.dumps(data,ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')
    source=(ROOT/'explorer.template.html').read_text(encoding='utf8')
    check(source.count('@@DATA@@')==1,'template')
    doc=source.replace('@@DATA@@',payload)
    check(len(doc.encode())<950000,'file too large')
    out.write_text(doc,encoding='utf8')
    print(len(doc.encode()),'bytes.',len(data['archive']['profiles']),'archived and',
          len(data['panel']['models']),'new profiles with replies.')

if __name__=='__main__':
    import sys
    build(*map(Path,sys.argv[1:]))
