"""Fetch public release information and optionally verify small wheels. No installation."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlparse
from zipfile import ZipFile

ROOT = Path(__file__).parent

def download(url, path, size):
    if urlparse(url).scheme!='https' or urlparse(url).hostname not in {
        'pypi.org', 'files.pythonhosted.org', 'registry.ollama.ai'}:
        raise ValueError('unapproved public source')
    if path.exists():
        return
    tmp = path.with_suffix(path.suffix+'.part')
    subprocess.run(['curl','-q','--proto','=https','--fail','--silent','--show-error',
                    '--max-time','55','--max-filesize',str(size),'--retry','2',
                    '--output',str(tmp),url],check=True,timeout=180)
    if not 0 < tmp.stat().st_size <= size:
        raise ValueError('unexpected public artifact size')
    tmp.replace(path)
    time.sleep(.5)

def public_roster(folder):
    for row in (ROOT/'pins.txt').read_text().splitlines():
        if row.startswith('#') or not row:
            continue
        name, version = row.split()
        if not re.fullmatch(r'[a-z0-9-]+',name) or not re.fullmatch(r'[0-9.]+',version):
            raise ValueError('invalid package')
        src = f'https://pypi.org/pypi/{name}/{version}/json'
        path = folder / (name+'-'+version+'.json')
        try:
            download(src,path,2000000)
        except subprocess.SubprocessError:
            print(name,version,'metadata unavailable',flush=True)
            continue
        meta = json.loads(path.read_bytes())
        if meta['info']['version'] != version:
            raise ValueError(name)
        wheels=sorted((r for r in meta['urls'] if r['filename'].endswith('-none-any.whl')
                       and not r['yanked'] and r['size']<6000000), key=lambda r:r['filename'])
        if len(wheels)!=1:
            print(name,version,'check artifacts',len(wheels), flush=True)
            continue
        w=wheels[0]
        if not re.fullmatch(r'[-.A-Za-z_0-9]+\.whl',w['filename']):
            raise ValueError('file name')
        urls = list((meta['info'].get('project_urls') or {}).values())
        repos = sorted({m[1].rstrip('/').removesuffix('.git').casefold() for u in urls
               if (m:=re.match(r'https?://(?:www\.)?github\.com/([\w.-]+/[\w.-]+)',u,re.I))})
        deps = [d for d in meta['info'].get('requires_dist') or [] if 'extra' not in d]
        print(name,version,repos,deps,flush=True)
        yield dict(package=name,version=version,filename=w['filename'],url=w['url'],
                   sha256=w['digests']['sha256'],size=w['size'],uploaded=w['upload_time_iso_8601'],
                   repositories=repos,metadata=src,dependencies=deps)

def pin_models(folder):
    models=[]
    for name,tag in [('olmo-3','7b-instruct'),('rnj-1','8b'),('gemma4','e4b'),
                    ('olmo-3','7b-think')]:
        src = 'https://registry.ollama.ai/v2/library/'+name
        endpoint='manifests/'+tag
        path=folder/(name+'-'+tag+'.json')
        try:
            download(src+'/'+endpoint,path,50000)
        except subprocess.SubprocessError:
            print(name,tag,'metadata unavailable',flush=True)
            continue
        raw=path.read_bytes()
        meta = json.loads(raw)
        parts = [meta['config'],*meta['layers']]
        layers={r['mediaType'].split('.')[-1]:dict(bytes=r['size'],digest=r['digest']) for r in parts}
        print(name,tag,len(parts),list(layers),layers.get('model',{}).get('bytes'),flush=True)
        models.append(dict(tag=name+':'+tag,registry=src,manifest_path=endpoint,
                     manifest=hashlib.sha256(raw).hexdigest(),layers=layers,parts=parts))
    (folder/'models.json').write_text(json.dumps(models,indent=2)+'\n')

def wheels(folder,lock):
    for r in json.loads(lock.read_bytes()):
        if not re.fullmatch(r'[-.A-Za-z_0-9]+\.whl',r['filename']):
            raise ValueError('invalid wheel')
        path = folder/r['filename']
        download(r['url'],path,min(6000000,r['size']))
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=r['sha256']:
                raise ValueError('wheel changed')
        with ZipFile(path) as z:
            if len(z.namelist())!=len(set(z.namelist())) or sum(i.file_size for i in z.infolist())>40000000:
                raise ValueError('unusual package')
        print('verified',path.name,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--wheels',type=Path)
    parser.add_argument('--models',action='store_true')
    a=parser.parse_args()
    a.folder.mkdir(exist_ok=True,parents=True)
    if a.models:
        pin_models(a.folder)
    elif a.wheels:
        wheels(a.folder,a.wheels)
    else:
        rows=list(public_roster(a.folder))
        (a.folder/'packages.json').write_text(json.dumps(rows,indent=2)+'\n')
