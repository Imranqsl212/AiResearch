"""One explicit operation on one private Kaggle notebook. No unattended queue."""
from argparse import ArgumentParser
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re
import sys

def ensure(ok,msg):
    if not ok:
        raise ValueError(msg)

def checkpoint(root,phase,data):
    with (root/(phase+'.json')).open('x') as fd:
        json.dump(dict(utc=datetime.now(timezone.utc).isoformat(),data=data),fd,indent=2)
        fd.write('\n')

def quota(api,cap=0):
    q=api.quota_view()
    for name,acct in (('GPU',q.gpu_quota),('TPU',q.tpu_quota)):
        room=int((acct.total_time_allowed-acct.time_used-acct.time_reserved).total_seconds())
        print(name,'available_seconds',room,'paid',acct.is_pay_to_scale_enabled,flush=True)
        if cap:
            ensure(not acct.is_pay_to_scale_enabled and room>=3600+(cap+240 if name=='GPU' else 0),
                   'insufficient free headroom')
    return q

def push(api,root,target,local,expected):
    p=root/'upload'
    ensure(set(f.name for f in p.iterdir())=={'run.ipynb','kernel-metadata.json'},'foreign file')
    for field,name in [('notebook','run.ipynb'),('metadata','kernel-metadata.json')]:
        ensure(not (p/name).is_symlink() and hashlib.sha256((p/name).read_bytes()).hexdigest()==local[field],
               'upload drift')
    meta=json.loads((p/'kernel-metadata.json').read_bytes())
    ensure(meta['id']==target and meta['is_private'] is True and meta['enable_gpu'] is True and
           meta['enable_tpu'] is False and meta['enable_internet'] is True and meta['code_file']=='run.ipynb'
           and not any(v for k,v in meta.items() if k.endswith('_sources')),'privacy check')
    cap=local['cap']
    ensure(local['notebook']==expected and 600<=cap<=21600,'identity or duration changed')
    enough=(datetime(2026,12,22,21,30,tzinfo=timezone.utc)-datetime.now(timezone.utc)).total_seconds()
    ensure(enough>=cap+60,'time limit')
    quota(api,cap)
    token=None
    for _ in range(10):
        page=api.kernels_list_with_response(mine=True,page_size=100,page_token=token)
        ensure(all(k.ref.casefold()!=target for k in page.kernels),'existing notebook')
        token=page.next_page_token
        if not token:
            break
    ensure(not token,'incomplete listing')
    checkpoint(root,'requested',dict(cap=cap,notebook=expected))
    response=api.kernels_push(str(p),timeout=str(cap),acc='NvidiaTeslaT4')
    if response is None or response.error:
        reason=str(getattr(response,"error","No error text"))
        reason=re.sub(r'https?://\S+|\S+@\S+|[A-Za-z0-9_-]{29,}', '[redacted]',reason)
        print('Not accepted by Kaggle',reason[:450])
        raise RuntimeError('Inspect the notebook list before any further action')
    ensure(response.version_number==1,'unexpected revision')
    checkpoint(root,'submitted',dict(version=response.version_number,study=local['study']))
    print('Submitted',target,'version',response.version_number,'cap',cap,flush=True)

def check(api,target,root,action):
    status=api.kernels_status(target).status.name
    print(target,status,flush=True)
    if action in ('log','get'):
        log=api.kernels_logs(target)
        (root/'kaggle.log').write_text(log)
        try:
            data=json.loads(log)
            lines=[r.get('data','') for r in data if isinstance(r,dict)]
        except (ValueError,TypeError):
            lines=log.splitlines()
        for item in [r for r in lines if re.search('Stage |Devices |Model ready|Count |Outcome |Verified |Ollama |[Ii]ssue|Stopping at|[Ee]rror|[Ff]ailed',r)][-8:]:
            print(re.sub(r'https?://\S+','[source]',item.strip())[:295])
    if action=='get':
        ensure(status=='COMPLETE','not completed')
        out=root/'result'
        out.mkdir(exist_ok=True)
        pattern=r'^(?:(?:table|repeat|value)/)?panel/(?:olmo|gemma|rnj|think|machine|outcome)\.json(?:l\.gz)?$'
        files=[]
        more=None
        # The private suite has up to 18 study files plus platform artifacts.
        for _ in range(4):
            group,more=api.kernels_output(target,path=str(out),file_pattern=pattern,force=False,quiet=True,
                                          page_token=more,page_size=20)
            files.extend(group)
            if not more:
                break
        ensure(not more and len(set(files))==len(files),'incomplete result')
        print('Retrieved',len(files),'files')
    if action!='status':
        quota(api)

def main():
    arg=ArgumentParser(description=__doc__)
    arg.add_argument('root',type=Path)
    arg.add_argument('owner')
    arg.add_argument('action',choices=['push','status','log','get'])
    arg.add_argument('notebook',nargs='?')
    a=arg.parse_args()
    local=json.loads((a.root/'local.json').read_bytes())
    ensure(re.fullmatch(r'client-defaults-(?:equipment|main|repeat|table|value|reason|suite)-[a-z0-9]{3,12}',local['slug']),
           'unexpected project')
    from kaggle import api
    owner=api.config_values.get(api.CONFIG_NAME_USER,'').casefold()
    ensure(owner and owner==a.owner,'login changed')
    target=owner+'/'+local['slug']
    if a.action=='push':
        push(api,a.root,target,local,a.notebook)
    else:
        check(api,target,a.root,a.action)
if __name__=='__main__':
    try:
        main()
    except Exception as exc:
        # Do not echo request URLs, signed download links, user configuration or headers.
        print('Cloud operation stopped',type(exc).__name__,str(exc)[:130] if isinstance(exc,(ValueError,RuntimeError))
               and not re.search('http|[Tt]oken|[Hh]eader|[Aa]uth',str(exc)) else '',flush=True)
        sys.exit(1)
