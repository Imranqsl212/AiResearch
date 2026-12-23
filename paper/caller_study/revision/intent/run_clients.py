"""Verify and run the fixed clients on a Mac, one calibrated project per child."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile
from .panel import cases,canonical,files,info,ROOT
from . import resources
from .compat import RETRY,CORE
from ..github_sample.maccontrol import utc

LOCK={
    'panel.py':'94079ab16911f46d904680926818d3f5c8383d79e1eabc3021120600f0675b53',
    'schedule.py':'bfe57f908dd9121c8100b74a1400c8d5e2d65d4fe71aff6e4220411e319ee319',
    'packages.json':'868b0db2daf6798fe240b822e502a864777d18a892965f4ce884bb2ee69d98af',
    'models.json':'a43ce58b24df43d6dcb020986817a4b7b707f22a8bad461fffb757bd32128337'}
PANEL='900b856ddeebee3e1be29d4e9a8316935ee2e1b7de9c094b6508c060923e18fe'
DEPS={'P06':['webencodings'],'P07':['webencodings','six'],
      'P08':['beautifulsoup4','soupsieve','typing-extensions','six'],
      'P21':['six'],'P24':['six'],'P25':['wcwidth'],'P28':['idna']}

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def hash_bytes(b):
    return sha256(b).hexdigest()

def verify():
    require(sys.version_info[:2]==(3,11),'CPython 3.11 only')
    for name,h in LOCK.items():
        require(hash_bytes((ROOT/name).read_bytes())==h,'Changed '+name)
    require(hash_bytes(canonical(info()).encode())==PANEL,'Panel changed')
    return {r['package']:r for r in json.loads((ROOT/'packages.json').read_bytes())}

def wheel(folder,record):
    p=folder/record['filename']
    require(p.is_file() and not p.is_symlink() and p.stat().st_size==record['size'] and
            hash_bytes(p.read_bytes())==record['sha256'],p.name)
    with ZipFile(p) as z:
        for f in z.namelist():
            require('..' not in Path(f).parts and not f.startswith('/') and
                    not f.endswith(('.so','.dll','.dylib','.pth','.pyc')),p.name)
    return str(p.resolve())

def driver(pid):
    require(hash_bytes((ROOT/'isolated.py').read_bytes())==CORE,'core driver changed')
    return (ROOT/('compat.py' if pid in RETRY else 'isolated.py')).resolve()

def child(folder,task):
    if task['pid']=='P23':
        with tempfile.TemporaryDirectory(dir=folder.resolve(),prefix='pinned-data-') as d:
            return _child(folder,dict(task,data_folder=d))
    return _child(folder,task)

def _child(folder,task):
    proc=subprocess.run([sys.executable,'-I','-B','-S',str(driver(task['pid']))],
               cwd=folder,timeout=20,env={'LANG':'C','LC_ALL':'C','TZ':'UTC','PATH':'/usr/bin:/bin'},
               input=canonical(task).encode(),capture_output=True)
    if proc.returncode:
        raise RuntimeError(str(proc.returncode)+' '+proc.stderr.decode('utf-8','replace')[-1000:])
    require(len(proc.stdout)<300000,'Unexpected result size')
    value=json.loads(proc.stdout)
    require(value['isolation']=='read-only-v1','Sandbox check failed')
    return value

def check_receipt(pid,r):
    require(r['pid']==pid and r['panel']==PANEL and r['passes']==2 and
            [row['index'] for row in r['calls']]==list(range(10)),'Audit metadata')
    for a in r['calls']:
        require(len(a['selected'])==2 and a['selected']==a['explicit'],'Mismatch with reference')
    require(hash_bytes(canonical(r['calls']).encode())==r['trace'],'Changed receipt')
    require(r['driver']==hash_bytes(driver(pid).read_bytes()),'driver mismatch')
    c=cases()[pid]
    expected={'client0.py':c.source(0),'client1.py':c.source(1),'explicit.py':c.source(),
              'split.json':canonical(dict(calibration=c.inputs[0],check=c.inputs[1],withheld=c.inputs[2:]))+'\n'}
    require(r['client_files']=={k:hash_bytes(v.encode()) for k,v in expected.items()},
            'client files no longer match design')
    for call in r['calls']:
        for out in call['selected']:
            if out[0]=='raises':
                require(out[1] in c.exceptions and len(out)==2,'unplanned exception')
            else:
                require(out[0]=='value' and len(out)==3 and len(out[2])==64,'invalid observation')

def receipts(out):
    for pid in cases():
        r=json.loads((out/(pid+'.json')).read_bytes())
        check_receipt(pid,r)
        yield pid,r

def atomic(path,payload):
    p=path.with_suffix(path.suffix+'.part')
    p.write_text(canonical(payload)+'\n',encoding='ascii')
    p.replace(path)

def execute(work,save,preflight=False,selected=()):
    catalog=verify()
    folder=work/'clients'
    progress=work/'executions'
    progress.mkdir(exist_ok=True)
    files(folder)
    if preflight:
        with resources.slot(work):
            resources.ready(work,'isolated-preflight')
            for r in catalog.values():
                wheel(work/'wheels',r)
            print('Verified release hashes',len(catalog))
            print(child(folder/'P01',dict(pid='preflight',wheels=[])))
        return
    save.mkdir(parents=True,exist_ok=True)
    fails=[]
    for pid,c in cases().items():
        if selected and pid not in selected:
            continue
        target=save/(pid+'.json')
        if target.exists():
            check_receipt(pid,json.loads(target.read_bytes()))
            continue
        paths=[wheel(work/'wheels',catalog[n]) for n in [c.package,*DEPS.get(pid,[])]]
        observations=[]
        source={p.name:hash_bytes(p.read_bytes()) for p in sorted((folder/pid).iterdir())}
        for j,order in enumerate(([0,1],[1,0])):
            label=f'{pid}-{j}'
            log=progress/(label+'.json')
            if log.exists():
                rec=json.loads(log.read_bytes())
                require(rec['client_files']==source and rec['driver']==hash_bytes(driver(pid).read_bytes()),
                        'Driver or file changed within repeat')
            else:
                with resources.slot(work):
                    resources.ready(work,label)
                    begin=utc()
                    try:
                        out=child(folder/pid,dict(pid=pid,wheels=paths,options=c.options,
                                       exceptions=c.exceptions,order=order))
                    except (RuntimeError,ValueError,subprocess.TimeoutExpired) as err:
                        with (progress/'failures.jsonl').open('a') as f:
                            print(canonical(dict(project=pid,j=j,utc=begin,error=str(err))),file=f)
                        print('Failure',label,str(err)[-174:],flush=True)
                        fails.append(label)
                        break
                    rec=dict(out,started=begin,ended=utc(),client_files=source,
                             driver=hash_bytes(driver(pid).read_bytes()))
                    require(out['peak_kib']<120*1024,'Pause after large memory use')
                    atomic(log,rec)
                    print(label,out['peak_kib'],'KiB',out['cpu_ms'],'ms',flush=True)
            observations.append(rec)
        if len(observations)!=2:
            continue
        v,u=observations
        require(canonical(v['calls'])==canonical(u['calls']),pid+' different on repetition')
        result=dict(v,passes=2,panel=PANEL,repeat_start=u['started'],repeat_end=u['ended'],
            repeat_peak_kib=u['peak_kib'],repeat_cpu_ms=u['cpu_ms'],
            trace=hash_bytes(canonical(v['calls']).encode()))
        check_receipt(pid,result)
        atomic(target,result)
    if fails:
        raise SystemExit('Technical failures: '+','.join(fails))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--preflight',action='store_true')
    p.add_argument('--select',nargs='+',choices=list(cases()))
    args=p.parse_args()
    execute(args.work,args.out,args.preflight,args.select)
