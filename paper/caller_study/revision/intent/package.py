"""Prepare one bounded, private notebook. No network calls or account state."""
import argparse
import base64
from datetime import datetime,timezone
import inspect
import json
from pathlib import Path
import re
import zlib
from ...kaggle import worker
from . import accelerator
from .run_clients import verify,receipts,require,ROOT
from .schedule import plan,FORMATS

ENGINE=dict(version="0.35.0",size=1427765407,
            sha256="1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525")
BINARY="0b0650a962dda61ec0598141ea11e3b688d225e926c9c00bc2c299d0ed34c4f8"
TAGS={"olmo":"olmo-3:7b-instruct","rnj":"rnj-1:8b","gemma":"gemma4:e4b","think":"olmo-3:7b-think"}
MODES=("equipment",*FORMATS)
STOP=int(datetime(2026,12,22,21,30,tzinfo=timezone.utc).timestamp())
PRIVATE=re.compile(r'(?i)/users/|/home/|/var/folders/|\b[\w.+-]+@[\w.-]+\.[a-z]{2,}\b|'
                   r'api[_-]?key|private key|authorization:|password=|file://|kaggle_username')

def runner(loader=None):
    preamble=Path(worker.__file__).read_text().split("def check(")[0]
    parts=[preamble]
    for f in (worker.check,worker.utc,worker.encode,worker.sha,worker.digest,worker.report,worker.write,
              worker.fetch,worker.install,worker.Service,worker.devices,worker.record):
        parts.append(inspect.getsource(f))
    core=Path(accelerator.__file__).read_text()
    core=core[core.index('def install_panel'):]
    if loader:
        from .rnj_loader import RNJ_LOADER,attach
        require(loader==RNJ_LOADER,'loader')
        core=attach(core)
    parts.append(core)
    text='\n\n'.join(parts)
    compile(text,'worker.py','exec')
    require(not PRIVATE.search(text),"unexpected local information")
    return text

def catalog():
    items={i["tag"]:i for i in json.loads((ROOT/'models.json').read_bytes())}
    require(set(items)==set(TAGS.values()),'model roster')
    return {k:dict(items[tag],key=k) for k,tag in TAGS.items()}

def layout(mode):
    if mode=='equipment':
        return ['gemma','rnj','olmo','think']
    if mode=='reason':
        return ['think']
    return ['gemma','rnj','olmo']

def ordered(folder,mode):
    if mode=='equipment':
        return []
    cal={pid:r['calls'][0]['selected'] for pid,r in receipts(folder)}
    return list(plan(cal,mode))

def configuration(mode,folder,seconds,stop,offsets=None,loader=None):
    verify()
    require(mode in MODES and 360<=seconds<=21600 and 0<stop<=STOP,'timing or mode')
    items=ordered(folder,mode)
    expected=layout(mode)
    offsets=offsets if offsets is not None else dict.fromkeys(expected,0)
    roster=catalog()
    require(offsets and set(offsets)<=set(expected),'unexpected profile')
    require(all(type(i) is int and 0<=i<max(len(items),1) for i in offsets.values()),'offset')
    for row,text in items:
        require(not PRIVATE.search(text) and len(text.encode())<3300,'check content')
        require(row.pid not in text and 'withheld' not in text.lower(),'unexpected field')
    if loader:
        from .rnj_loader import RNJ_LOADER
        require(loader==RNJ_LOADER and set(offsets)=={'rnj'},'one dedicated Rnj lane required')
    return dict(**({'loader':loader} if loader else {}),
                mode=mode,engine=ENGINE,binary=BINARY,assets=[roster[k] for k in expected if k in offsets],
                inputs=[text for _,text in items],offsets=offsets,seconds=seconds,stop=stop)

def cell(source):
    return dict(cell_type="code",execution_count=None,metadata={},outputs=[],source=source.splitlines(True))

def notebook(study):
    data=worker.encode(study)
    token=worker.sha(data)
    compressed=base64.b64encode(zlib.compress(data,9)).decode('ascii')
    source="import zlib,base64\npayload=zlib.decompress(base64.b64decode(\n"
    source+=''.join('    '+repr(compressed[i:i+160])+'\n' for i in range(0,len(compressed),160))
    source+="))\ncheck(sha(payload)=='"+token+"','study integrity')\nstudy=json.loads(payload)\ndel payload\n"
    book=dict(cells=[cell(runner(study.get('loader'))),cell(source),cell("run(study)\n")],nbformat=4,nbformat_minor=4,
              metadata=dict(kernelspec=dict(name='python3',display_name='Python 3',language='python')))
    for entry in book['cells']:
        compile(''.join(entry['source']),'notebook','exec')
    return worker.encode(book)+b'\n'

def pack(folder,owner,mode,code,receipts_dir,cap,offsets=None,loader=None):
    require(re.fullmatch(r'[a-z0-9]{3,35}',owner) and re.fullmatch(r'[a-z0-9]{3,12}',code),'slug syntax')
    require(600<=cap<=21600,'bad runtime')
    stop=STOP-240
    require(int(datetime.now(timezone.utc).timestamp())+cap+120<=STOP,'after stop')
    study=configuration(mode,receipts_dir,cap-220,stop,offsets,loader)
    slug=f'client-defaults-{mode}-{code}'
    meta=dict(id=owner+'/'+slug,title=slug.replace('-',' ').title(),
              kernel_type='notebook',language='python',code_file='run.ipynb',
              is_private=True,enable_gpu=True,enable_tpu=False,enable_internet=True,
              machine_shape='NvidiaTeslaT4',dataset_sources=[],competition_sources=[],
              kernel_sources=[],model_sources=[])
    book=notebook(study)
    require(len(book)<3500000,'oversize')
    path=folder/'upload'
    path.mkdir(parents=True,exist_ok=False)
    (path/'kernel-metadata.json').write_bytes(worker.encode(meta)+b'\n')
    (path/'run.ipynb').write_bytes(book)
    record=dict(mode=mode,slug=slug,cap=cap,study=worker.sha(worker.encode(study)),count=len(study['inputs']),
                profiles=list(study['offsets']),offsets=study['offsets'],notebook=worker.sha(book),
                metadata=worker.sha((path/'kernel-metadata.json').read_bytes()),
                created=worker.utc())
    if loader:
        record['loader']=loader
    (folder/'local.json').write_bytes(worker.encode(record)+b'\n')
    print(json.dumps(record),len(book),'bytes')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path)
    p.add_argument('mode',choices=MODES)
    p.add_argument('owner')
    p.add_argument('run_code')
    p.add_argument('cap',type=int)
    p.add_argument('--receipts',type=Path)
    p.add_argument('--offsets',type=json.loads)
    p.add_argument('--loader')
    a=p.parse_args()
    pack(a.out,a.owner,a.mode,a.run_code,a.receipts,a.cap,a.offsets,a.loader)
