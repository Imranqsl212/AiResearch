"""Single notebook worker. No score keys, client files or model-written code."""
if __package__:
    from ...kaggle.worker import (check, utc, encode, sha, digest, report, write, fetch, install,
                          Service, devices, record, ThreadPoolExecutor, Path, gzip,
                          json, os, platform, shutil, sys, tempfile, time, hashlib)

def install_panel(tmp,entries):
    base=tmp/"models"
    layers={}
    for e in entries:
        name,tag=e["tag"].split(":")
        prefix="https://registry.ollama.ai/v2/library/"+name
        check(e['registry']==prefix and e['manifest_path']=='manifests/'+tag,'source mismatch')
        p=base/"manifests/registry.ollama.ai/library"/name/tag
        m=json.loads(fetch(prefix+"/manifests/"+tag,p,e["manifest"]).read_bytes())
        parts=[m['config'],*m['layers']]
        check(e['parts']==parts,'model changed')
        for item in parts:
            h=item['digest']
            check(h.startswith('sha256:') and len(h)==71,'digest syntax')
            layers[h]=(prefix+"/blobs/"+h,base/"blobs"/h.replace(':','-'),h[7:],item['size'])
    check(shutil.disk_usage(tmp).free>sum(x[-1] for x in layers.values())+9*2**30,'scratch capacity')
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda x:fetch(*x),sorted(layers.values(),key=lambda x:-x[-1])))
    report("Verified model manifests and layers",len(entries),len(layers))
    return base

def body(model,text,mode,thinking=False):
    value=mode=='value'
    reason=mode=='reason'
    check(0<len(text.encode())<3300,'prompt size')
    spec=dict(type="boolean") if value else dict(type='string',enum=['A','B'])
    msg=dict(model=model,messages=[dict(role='user',content=text)],stream=False,
             format=spec,keep_alive='1m',
             options=dict(num_ctx=4096,num_predict=768 if reason else 24,
                          num_gpu=99,num_thread=1,num_batch=128,temperature=0,seed=20261222))
    if thinking:
        msg['think']=reason
    return msg

class Machine(Service):
    def fingerprint(self,e):
        tag,=[x for x in self.api("tags")["models"] if x["digest"]==e["manifest"]]
        name=tag['name']
        check(name.lower()==e["tag"].lower(),"reported tag")
        data=self.api("show",dict(model=name,verbose=True))
        info=data.get('model_info',{})
        tokens={k:v for k,v in info.items() if k.startswith('tokenizer.')}
        return dict(model=e['tag'],reported=name,manifest=e['manifest'],
              layers=[x['digest'] for x in e['parts']],
              tokenizer_info=sha(encode(tokens)) if tokens else None,
              template=sha(data.get('template','').encode()),engine=digest(self.binary),
              version=self.version,quant=data.get('details',{}).get('quantization_level'),
              capabilities=data.get('capabilities',[]),device=self.device,
              thinking='thinking' in data.get('capabilities',[]))

    def decision(self,req,profile):
        t=time.monotonic()
        res=self.api('chat',req,timeout=360)
        elapsed=round(1000*(time.monotonic()-t))
        live,=[x for x in self.api('ps')['models'] if x['digest']==profile['manifest']]
        check(res['model']==profile['reported'] and res['done'] and live['size_vram']>0,'model or GPU drift')
        check(0<res['prompt_eval_count']<4096-req['options']['num_predict'],'context truncation')
        check(req.get('think',False) or not res['message'].get('thinking'),'unexpected reasoning mode')
        # Never retain reasoning text. Only the final channel enters the data file.
        return dict(model=res['model'],reply=res['message']['content'],finish=res.get('done_reason',''),
                    prompt_n=res['prompt_eval_count'],generated_n=res.get('eval_count',0),
                    prompt_ns=res.get('prompt_eval_duration',0),total_ns=res['total_duration'],
                    ms=elapsed,vram_mib=round(live['size_vram']/2**20))

def series(study,root,token,node,e,deadline):
    key=e['key']
    mode=study['mode']
    profile=node.fingerprint(e)
    reason=(mode=='reason' or key=='think')
    if not reason:
        check(key!='think','unexpected head')
    pre_mode='reason' if reason else ('value' if mode=='value' else 'main')
    # Technical smoke test, unrelated to software examples. No correctness gate.
    example='Choose the letter A for clear skies. Reply with the letter only.' if pre_mode!='value' else 'Is snow cold? Respond with a JSON Boolean.'
    pre=body(profile['reported'],example,pre_mode,profile['thinking'])
    test=node.decision(pre,profile)
    summary={k:v for k,v in test.items() if k!='reply'}
    report('Model ready',key,profile['quant'],profile['capabilities'],summary)
    offset=study['offsets'][key]
    metadata=dict(profile=profile,study=token,mode=mode,preflight=summary,offset=offset)
    write(root/(key+'.json'),metadata)
    prev=sha(encode(metadata))
    total=len(study['inputs'])
    now=time.monotonic()
    with (root/(key+'.jsonl')).open('xb',buffering=0) as out:
        for i,text in enumerate(study['inputs'][offset:],offset+1):
            if time.monotonic()>=deadline:
                report('Stopping at budget',key,i-1)
                break
            msg=body(profile['reported'],text,mode,profile['thinking'])
            launch=dict(i=i,utc=utc(),request=sha(encode(msg)),previous=prev)
            signature=record(out,launch)
            try:
                result=node.decision(msg,profile)
            except Exception as exc:
                record(out,dict(start=signature,utc=utc(),result=None,error=type(exc).__name__))
                raise
            prev=record(out,dict(start=signature,utc=utc(),result=result,error=None))
            if i-offset in (1,10,50) or i%200==0 or i==total:
                per=(time.monotonic()-now)/(i-offset)
                report('Count',key,i,'of',total,round(per,3),'seconds each, ETA min',round(per*(total-i)/60,1))

def finish(study,root,token,errors):
    summary={}
    for key,offset in study['offsets'].items():
        p=root/(key+'.jsonl')
        if not p.exists():
            continue
        starts=ends=received=0
        with p.open('rb') as fd:
            for item in map(json.loads,fd):
                starts+='i' in item
                ends+='start' in item
                received+=item.get("result") is not None
        gz=p.with_suffix(".jsonl.gz")
        with p.open('rb') as src,gzip.open(gz,'xb',compresslevel=5) as f:
            shutil.copyfileobj(src,f)
        with gzip.open(gz,'rb') as f:
            check(hashlib.file_digest(f,'sha256').hexdigest()==digest(p),'lossy gzip')
        p.unlink()
        summary[key]=dict(offset=offset,starts=starts,ends=ends,received=received,digest=digest(gz))
    done=(not errors and set(summary)==set(study['offsets']) and all(
          s['starts']==s['ends']==s['received']==len(study['inputs'])-s['offset'] for s in summary.values()))
    result=dict(study=token,finished=utc(),complete=done,lanes=summary,errors=errors)
    write(root/'outcome.json',result)
    report('Outcome',result)

def run(study):
    check(0<study['seconds']<=21600,'time cap')
    deadline=time.monotonic()+min(study['seconds'],study['stop']-time.time())
    token=sha(encode(study))
    root=Path('/kaggle/working/panel')
    root.mkdir(exist_ok=False)
    report('Stage',study['mode'],'requests per profile',len(study['inputs']),'manifest',token)
    errors={}
    try:
        check(deadline>time.monotonic(),'expired')
        gpu=devices()
        check(0 in gpu and platform.machine()=='x86_64','accelerator unavailable')
        report("Devices",gpu)
        write(root/'machine.json',dict(started=utc(),study=token,python=sys.version.split()[0],
              architecture=platform.machine(),system=platform.system(),devices=gpu))
        with tempfile.TemporaryDirectory(prefix='panel-') as folder:
            tmp=Path(folder)
            with ThreadPoolExecutor(max_workers=2) as pool:
                engine=pool.submit(install,tmp,study['engine'])
                base=pool.submit(install_panel,tmp,study['assets'])
                binary,models_root=engine.result(),base.result()
            check(digest(binary)==study['binary'],'engine changed')
            n=min(2,len(gpu),len(study['assets']))
            def lane(dev):
                node=Machine(tmp,binary,models_root,dev)
                try:
                    node.start()
                    for entry in study['assets'][dev::n]:
                        if time.monotonic()>=deadline:
                            break
                        try:
                            series(study,root,token,node,entry,deadline)
                        except Exception as exc:
                            errors[entry['key']]=type(exc).__name__
                            report('Lane issue',entry['key'],type(exc).__name__,str(exc)[:155])
                finally:
                    node.stop()
            with ThreadPoolExecutor(max_workers=n) as pool:
                list(pool.map(lane,range(n)))
    except Exception as exc:
        errors['setup']=type(exc).__name__
        report('Setup issue',type(exc).__name__,str(exc)[:200])
    finally:
        finish(study,root,token,errors)
