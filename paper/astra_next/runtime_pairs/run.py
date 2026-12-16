"""Optional source-tree reproduction with offline macOS isolation."""
from io import BytesIO
import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tarfile
import tempfile
import time

from ..record import check, dump, digest, create
from ..source_patch.replay import frame, SIDES, PRODUCT
from ..source_patch.edit import locate, splice, parse_literal

HERE = Path(__file__).resolve().parent
PANEL = 'attrs bottle click falcon marshmallow msgpack peewee pymysql pyyaml simplejson tqdm werkzeug'.split()
OUTPUT = HERE / 'calls.json'


def files(roots,c,side,swap):
    e = c[SIDES[side]]
    src = e['sha256']+'.tar.gz'
    data = next((p/src).read_bytes() for p in roots if (p/src).exists())
    check(digest(data)==e['sha256'],'archive drift')
    # Restrict import tree to regular Python files of the selected module or package.
    name = c['module']
    check(e['member'].endswith('/'+name),'package mapping')
    stem = e['member'][:-len(name)]
    package = name.split('/')[0]
    out = {}
    total = 0
    with tarfile.open(fileobj=BytesIO(data),mode='r|gz') as tar:
        for m in tar:
            total += m.size
            check(total<=192*1024**2,'expanded size')
            if not m.isfile() or not m.name.startswith(stem) or not m.name.endswith('.py'):
                continue
            rel = m.name[len(stem):]
            if rel.split('/')[0]!=package:
                continue
            check(all(k and k not in ('.','..') for k in rel.split('/')) and rel not in out,'bad path')
            out[rel] = tar.extractfile(m).read()
    raw = out[name]
    check(digest(raw)==e['source_sha256'],'file drift')
    if swap:
        site = locate(raw,c['function'],c['parameter'])
        out[name] = splice(raw,site,parse_literal(c[SIDES[1-side]]['default']))
    ref = json.loads(PRODUCT.read_bytes())[c['project']][SIDES[side]]
    check(digest(out[name])==ref['patched_sha256' if swap else 'keep_sha256'],'destination')
    return out


def observe(c,side,src):
    data = dict(file=c['module'],function=c['function'],parameter=c['parameter'],project=c['project'],
                values=[c[k]['default'] for k in SIDES],def_line=c[SIDES[side]]['def_line'])
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as log:
        root = Path(tmp).resolve()
        for name,content in src.items():
            dest = root/'src'/name
            check(dest.resolve().is_relative_to(root/'src'),'tree escape')
            dest.parent.mkdir(parents=True,exist_ok=True)
            create(dest,content)
        scratch = root/'scratch'
        scratch.mkdir()
        env = dict(TMPDIR=str(scratch),HOME=str(scratch),LANG='en_US.UTF-8',LC_ALL='en_US.UTF-8')
        with subprocess.Popen([sys.executable,'-I','-B','-S',str(HERE/'child.py')],stdin=subprocess.PIPE,
                              stdout=log,stderr=subprocess.PIPE,cwd=root,env=env,start_new_session=True) as proc:
            try:
                proc.stdin.write(dump(data).encode())
                proc.stdin.close()
                clock = time.monotonic()
                while proc.poll() is None:
                    check(time.monotonic()-clock < 15,'timeout')
                    rss = subprocess.run(['/bin/ps','-o','rss=','-p',str(proc.pid)],
                                         capture_output=True,env={},timeout=2).stdout.strip()
                    if proc.poll() is None:
                        check(rss.isdigit() and int(rss)<384*1024,'memory')
                    time.sleep(.025)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
            err = proc.stderr.read(2500)
            check(proc.returncode==0,'child failed '+err.decode(errors='replace')[:750])
            log.seek(0)
            raw = log.read(20000).splitlines()
            check(len(raw)==2 and raw[0]==b'ISOLATED','isolation or output')
            return json.loads(raw[1])


def collect(roots):
    check(sys.platform=='darwin' and sys.version_info[:2]==(3,11),'macOS CPython 3.11 required')
    records = {}
    for c in frame():
        name = c['project']
        if name not in PANEL:
            continue
        group = {}
        for side,base in enumerate(SIDES):
            for swap in (False,True):
                src = files(roots,c,side,swap)
                key = base+('_patch' if swap else '')
                group[key] = dict(tree=digest(dump({k:digest(v) for k,v in src.items()})),
                                  target=digest(src[c['module']]),calls=observe(c,side,src))
        records[name] = group
        print(name,[(k,sum(bool(o['seen']) for o in v['calls'])) for k,v in group.items()],flush=True)
    check(set(records)==set(PANEL),'wrong panel')
    return dict(python=platform.python_version(),driver=digest((HERE/'child.py').read_bytes()),
                policy=digest((HERE.parent/'trees/child.py').read_bytes()),records=records)


if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('cache',type=Path,nargs='+')
    p.add_argument('--save',type=Path)
    a = p.parse_args()
    result = collect(a.cache)
    if a.save:
        create(a.save,json.dumps(result,indent=2,sort_keys=True)+'\n')
    else:
        check(result==json.loads(OUTPUT.read_bytes()),'runtime observations changed')
        print('Verified 48 isolated processes.')
