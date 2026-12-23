"""The notebook puts the original transport above these definitions."""
if __package__:
    from ..kaggle.worker import (Service, Path, ThreadPoolExecutor, check, devices, digest, encode,
        gzip, hashlib, install, json, models, os, platform, preflight, record, report, sha,
        shutil, sys, tempfile, time, utc, write)


class Node(Service):
    def api(self,route,data=None,timeout=120):
        return super().api(route,data,480 if route=="chat" else timeout)


def body(name,row):
    text,alphabet,constrained,seed,temp,limit = row
    check(alphabet in ("AB","BA","XY","YX","ABQ") and
          len(text.encode())+limit+512<2048,"request envelope")
    result = dict(model=name,messages=[dict(role="user",content=text)],stream=False,
                  options=dict(seed=seed,temperature=temp,num_ctx=2048,num_predict=limit,
                               num_gpu=99,num_thread=1,num_batch=128),keep_alive="8s")
    if constrained:
        result["format"]=dict(type="string",enum=list(alphabet))
    return result


def collect(study,root,node,entry,stop,token):
    f = entry["family"]
    profile = node.fingerprint(entry)
    tests = preflight(node,profile,study["preflight"])
    meta = dict(profile=profile,study=token,preflight=tests)
    write(root/(f+".json"),meta)
    prev = sha(encode(meta))
    t = time.monotonic()
    offset = study["offsets"][f]
    total = len(study["inputs"])
    with (root/(f+".jsonl")).open("xb",buffering=0) as file:
        for index,row in enumerate(study["inputs"][offset:],offset+1):
            if time.monotonic()>=stop:
                report("Time reserve",f,index-1)
                break
            payload = body(profile["reported"],row)
            start = dict(i=index,utc=utc(),request=sha(encode(payload)),previous=prev)
            launch = record(file,start)
            try:
                result = node.chat(payload,profile)
            except Exception as exc:
                record(file,dict(start=launch,utc=utc(),result=None,error=type(exc).__name__))
                raise
            prev = record(file,dict(start=launch,utc=utc(),result=result,error=None))
            count=index-offset
            if count in (1,10,100) or count%500==0 or index==total:
                sec=(time.monotonic()-t)/count
                report(f,index,"of",total,"seconds/item",round(sec,4),
                       "ETA min",round(sec*(total-index)/60,1),prev[:10])


def seal(study,root,token,errors):
    details={}
    for f,offset in study["offsets"].items():
        src = root/(f+".jsonl")
        if not src.exists():
            continue
        starts=ends=responses=0
        with src.open("rb") as file:
            for row in map(json.loads,file):
                starts+="i" in row
                ends+="start" in row
                responses+=row.get("result") is not None
        dst=src.with_suffix(".jsonl.gz")
        with src.open("rb") as a,gzip.open(dst,"xb",compresslevel=5) as b:
            shutil.copyfileobj(a,b)
        with gzip.open(dst,"rb") as file:
            check(hashlib.file_digest(file,"sha256").hexdigest()==digest(src),"compression")
        src.unlink()
        details[f]=dict(offset=offset,starts=starts,ends=ends,responses=responses,digest=digest(dst))
    complete = (len(details)==len(study["offsets"]) and not errors and all(
        row["starts"]==row["ends"]==row["responses"]==len(study["inputs"])-row["offset"]
        for row in details.values()))
    outcome=dict(study=token,finished=utc(),lanes=details,complete=complete,errors=errors)
    write(root/"outcome.json",outcome)
    report("Finished",outcome)


def run(study):
    deadline=time.monotonic()+study["seconds"]
    token=sha(encode(study))
    root=Path("/kaggle/working/choice")
    root.mkdir(exist_ok=False)
    report("Study",token,"items per profile",len(study["inputs"]))
    errors={}
    try:
        gpu=devices()
        check(len(gpu)>=1 and platform.machine()=="x86_64","accelerator")
        write(root/"machine.json",dict(started=utc(),study=token,python=sys.version.split()[0],
               architecture=platform.machine(),system=platform.system(),devices=gpu))
        report("Devices",gpu)
        with tempfile.TemporaryDirectory(prefix="choice-") as folder:
            tmp=Path(folder)
            with ThreadPoolExecutor(max_workers=2) as pool:
                exe=pool.submit(install,tmp,study["engine"])
                layers=pool.submit(models,tmp,study["assets"])
                binary,base=exe.result(),layers.result()
            check(digest(binary)==study["binary"],"binary changed")
            def lane(i):
                node=Node(tmp,binary,base,i)
                try:
                    node.start()
                    for entry in study["assets"][i::n]:
                        if time.monotonic()>=deadline:
                            break
                        f=entry["family"]
                        try:
                            collect(study,root,node,entry,deadline,token)
                        except Exception as exc:
                            errors[f]=type(exc).__name__
                            report("Lane halted",f,type(exc).__name__,str(exc)[:200])
                finally:
                    node.stop()
            n=min(2,len(gpu),len(study["assets"]))
            with ThreadPoolExecutor(max_workers=n) as pool:
                list(pool.map(lane,range(n)))
    except Exception as exc:
        errors["setup"]=type(exc).__name__
        report("Setup issue",type(exc).__name__,str(exc)[:300])
    finally:
        seal(study,root,token,errors)
