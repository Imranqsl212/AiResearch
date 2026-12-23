"""Three supplementary schedules on one allocation. No cross-run conversation state.

Every child has its own verified record chain. Only the model store and engine
are shared. The reasoning profile always has its own dedicated allocation.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import inspect
import json
from pathlib import Path
import re
import shutil
from . import package as pkg
from .package import worker,STOP,require

MODES=("table","repeat","value")

def run_suite(bundle):
    studies=bundle['variants']
    base=studies[0]
    check([s['mode'] for s in studies]==['table','repeat','value'],'schedule set')
    check(all(all(s.get(k)==base.get(k) for k in
              ['assets','loader','seconds','engine','binary','stop','offsets']) for s in studies),'storage scope')
    check(0<base['seconds']<=21600,'clock')
    end=time.monotonic()+min(base['seconds'],base['stop']-time.time())
    roots=[]
    for s in studies:
        path=Path('/kaggle/working')/s['mode']/'panel'
        path.mkdir(parents=True,exist_ok=False)
        roots.append(path)
    completed=set()
    try:
        check(end>time.monotonic(),'expired')
        gpu=devices()
        check(0 in gpu and platform.machine()=='x86_64','accelerator unavailable')
        report('Devices',gpu)
        with tempfile.TemporaryDirectory(prefix='separate-') as d:
            tmp=Path(d)
            with ThreadPoolExecutor(max_workers=2) as pool:
                engine=pool.submit(install,tmp,base['engine'])
                assets=pool.submit(install_panel,tmp,base['assets'])
                binary,models_root=engine.result(),assets.result()
            check(digest(binary)==base['binary'],'engine changed')
            options=prepare_rnj(binary,models_root,base) if base.get('loader') else None
            n=min(2,len(gpu),len(base['assets']))
            for s,root in zip(studies,roots):
                token=sha(encode(s))
                mode=s['mode']
                if time.monotonic()>=end:
                    break
                report('Stage',mode,'requests per profile',len(s['inputs']),'manifest',token)
                write(root/'machine.json',dict(started=utc(),study=token,python=sys.version.split()[0],
                      architecture=platform.machine(),system=platform.system(),devices=gpu))
                runtime=tmp/mode
                runtime.mkdir()
                if options and options[1].exists():
                    options[1].unlink()
                errors={}
                def lane(dev):
                    node=Machine(runtime,binary,models_root,dev)
                    try:
                        if options:
                            node.rnj_options=options
                        node.start()
                        for entry in s['assets'][dev::n]:
                            if time.monotonic()>=end:
                                break
                            try:
                                series(s,root,token,node,entry,end)
                            except Exception as exc:
                                errors[entry['key']]=type(exc).__name__
                                report('Lane issue',mode,entry['key'],type(exc).__name__,str(exc)[:140])
                    finally:
                        node.stop()
                try:
                    with ThreadPoolExecutor(max_workers=n) as pool:
                        list(pool.map(lane,range(n)))
                except Exception as exc:
                    errors['setup']=type(exc).__name__
                    report('Setup issue',mode,type(exc).__name__,str(exc)[:140])
                finish(s,root,token,errors)
                completed.add(mode)
    except Exception as exc:
        report('Setup issue',type(exc).__name__,str(exc)[:130])
    finally:
        for s,root in zip(studies,roots):
            if s['mode'] not in completed and not (root/'outcome.json').exists():
                reason='clock' if time.monotonic()>=end else 'setup'
                finish(s,root,sha(encode(s)),{'setup':reason})

def manifest(receipt,cap,offsets,loader):
    require(1000<=cap<=13000 and not any(offsets.values()),"first supplemental pass")
    stages=[pkg.configuration(mode,receipt,cap-220,STOP-240,offsets,loader) for mode in MODES]
    return dict(variants=stages,**({"loader":loader} if loader else {}))

def generate(bundle):
    book=json.loads(pkg.notebook(bundle))
    # Retain the original installation, fingerprint, prompt body, per-model runner,
    # startup validation and finalization. Replace only the outer run function.
    script=pkg.runner(bundle.get("loader")).split("\ndef run(study):")[0]+"\n\n"+inspect.getsource(run_suite)
    require("def series(" in script and "def finish(" in script and "def run(study):" not in script
            and bool("def verify_rnj(" in script)==bool(bundle.get("loader")),"orchestration")
    require(not pkg.PRIVATE.search(script),"source review")
    book["cells"][0]=pkg.cell(script)
    book["cells"][-1]=pkg.cell("run_suite(study)\n")
    for cell in book["cells"]:
        compile("".join(cell["source"]),"study","exec")
    return worker.encode(book)

def pack(root,owner,receipts,cap,adapted,primary):
    from .ingest import gather
    from .schedule import PROFILES
    records,_,_=gather(primary,receipts)
    n=len(pkg.ordered(receipts,"main"))
    require(n==2076 and all(len(records.get(("main",p),{}))==n for p in PROFILES),"main not finished")
    require(re.fullmatch(r"c22u[0-9]{1,2}",root.name) and re.fullmatch("[a-z0-9]{3,35}",owner),"name")
    require(datetime.now(timezone.utc).timestamp()+cap+120<=STOP,"after stop")
    if adapted:
        from .rnj_loader import RNJ_LOADER
        offsets={"rnj":0}
        loader=RNJ_LOADER
    else:
        offsets={"gemma":0,"olmo":0}
        loader=None
    require(not any(records.get((mode,p)) for mode in MODES for p in offsets),"previous launch")
    bundle=manifest(receipts,cap,offsets,loader)
    slug="client-defaults-suite-"+root.name
    meta=dict(id=owner+"/"+slug,title=slug.replace("-"," ").title(),kernel_type="notebook",language="python",
              code_file="run.ipynb",is_private=True,enable_gpu=True,enable_tpu=False,enable_internet=True,
              machine_shape="NvidiaTeslaT4",dataset_sources=[],competition_sources=[],kernel_sources=[],model_sources=[])
    book=generate(bundle)
    require(len(book)<3500000,"notebook size")
    path=root/"upload"
    path.mkdir(parents=True)
    (path/"run.ipynb").write_bytes(book)
    (path/"kernel-metadata.json").write_bytes(worker.encode(meta)+b"\n")
    rec=dict(mode="suite",slug=slug,cap=cap,study=worker.sha(worker.encode(bundle)),
        count=sum(len(v["inputs"]) for v in bundle["variants"]),profiles=list(offsets),offsets=offsets,
        notebook=worker.sha(book),metadata=worker.digest(path/"kernel-metadata.json"),created=worker.utc())
    if loader:
        rec["loader"]=loader
    (root/"local.json").write_bytes(worker.encode(rec)+b"\n")
    print(json.dumps(rec),len(book),"bytes")

def verify(local,receipts):
    full=manifest(receipts,local["cap"],local["offsets"],local.get("loader"))
    require(worker.sha(worker.encode(full))==local["bundle"] and
            worker.sha(generate(full))==local["notebook"],"collection fingerprint")
    s=full["variants"][MODES.index(local["mode"])]
    require(worker.sha(worker.encode(s))==local["study"],"stage identity")

def split(root,receipts):
    outer=json.loads((root/"local.json").read_bytes())
    submitted=json.loads((root/"submitted.json").read_bytes())
    require(submitted["data"]==dict(study=outer["study"],version=1),"original notebook")
    bundle=manifest(receipts,outer["cap"],outer["offsets"],outer.get("loader"))
    require(worker.sha(worker.encode(bundle))==outer["study"] and
        worker.digest(root/"upload/run.ipynb")==worker.sha(generate(bundle))==outer["notebook"],"submission")
    for s in bundle["variants"]:
        m=s["mode"]
        token=worker.sha(worker.encode(s))
        base=root/"result"/m/"panel"
        done=json.loads((base/"outcome.json").read_bytes())
        require(done["study"]==token,"outcome")
        dest=root.parent/(root.name+m[0])
        local=dict(outer,mode=m,study=token,bundle=outer["study"],parent=outer["slug"],
                   slug=outer["slug"]+"-"+m,count=len(s["inputs"]))
        expected={"local.json":worker.encode(local)+b"\n"}
        for name in ("privacy.json","submitted.json","upload/run.ipynb"):
            expected[name]=(root/name).read_bytes()
        for f in base.iterdir():
            require(not f.is_symlink() and re.fullmatch(r"(?:gemma|olmo|rnj|outcome|machine)\.json(?:l\.gz)?",f.name),
                    "unexpected output")
            expected["result/panel/"+f.name]=f.read_bytes()
        for name,content in expected.items():
            fn=dest/name
            fn.parent.mkdir(exist_ok=True,parents=True)
            if fn.exists():
                require(fn.read_bytes()==content,"prior file")
            else:
                fn.write_bytes(content)
        print(dest.name,m,done["complete"],[(k,f["starts"],f["received"]) for k,f in done["lanes"].items()])

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["pack","split"])
    p.add_argument("root",type=Path)
    p.add_argument("receipts",type=Path)
    p.add_argument("runs",nargs="*",type=Path)
    p.add_argument("--owner")
    p.add_argument("--cap",type=int,default=5400)
    p.add_argument("--adapted",action="store_true")
    a=p.parse_args()
    if a.action=="pack":
        pack(a.root,a.owner,a.receipts,a.cap,a.adapted,a.runs)
    else:
        split(a.root,a.receipts)
