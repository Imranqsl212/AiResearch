"""Execute one target suite in a verified, disposable source tree on macOS."""
import argparse
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import time

from .acquire import HERE, INDEX, read, sha
from ..upstream.splice import check, load, splice, verify_module

TESTS = {
    'U01': ['tests/test_utils.py','--noconftest','-k','test_camel2snake or test_snake2camel'],
    'U02': ['tests/test_formatting.py','tests/test_commands.py::test_auto_shorthelp'],
    'U03': ['test_inflection.py'],
    'U04': ['tests/test_more.py::IsSortedTests'],
    'U05': ['tests/test_apis.py','-k','BooleansParsing'],
    'U06': ['tests/test_filters.py','-k','test_int'],
    'U07': ['tests/test_utils.py','-k','strip_punc or lowerstrip'],
    'U08': [],
    'U09': ['test.py'],
    'U10': [],
}

def selectors(uid,index):
    if uid=='U02' and index:
        return TESTS[uid]+['tests/test_utils.py::test_make_default_short_help']
    return TESTS[uid]

@lru_cache(maxsize=12)
def tree(root,uid,index):
    case,record = load()[uid]
    info = record['sources'][index]
    paths,files = read(root/'archives',record['repository'],info)
    expected = json.loads(INDEX.read_bytes())[uid+'-'+str(index)]
    check(expected['tree_sha256']==sha(''.join(f"{paths[p]}  {p}\n" for p in sorted(paths)).encode()),
          'tree contents changed')
    original, = [f.encode() for f,v in zip(case['files'],record['variants'],strict=True)
                  if v['kind']=='exact' and v['source_index']==index]
    module = files[info['path']]
    return files,info['path'],original,verify_module(module,case,info,original)

def candidate(root,uid,index,submission):
    _,_,original,parts = tree(root,uid,index)
    return splice(parts,original,submission.encode())

def dispatch(root,uid,index,module,debug=False):
    check(platform.system()=='Darwin','the integration driver requires macOS')
    files,path,original,_ = tree(root,uid,index)
    core = root/('core-'+('2.14.6','2.16.3')[index]) if uid=='U01' else None
    options = dict(path=path,entry=load()[uid][0]['entry'],original=original.decode(),
                   core=str(core.resolve()) if core else None,debug=debug,tests=selectors(uid,index))
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as capture, tempfile.TemporaryFile() as err:
        target = Path(tmp).resolve()
        for name,data in files.items():
            dest = target/name
            check(dest.resolve().is_relative_to(target),'unsafe member')
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open('xb') as out:
                out.write(module if name==path else data)
        scratch = target/'.pytest-temp'
        scratch.mkdir()
        (target/'pytest-selected.ini').write_text('[pytest]\n')
        env = dict(HOME=str(scratch),TMPDIR=str(scratch),PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
                   LANG='en_US.UTF-8',LC_ALL='en_US.UTF-8')
        python = str(root.resolve()/'verify-env/bin/python')
        with subprocess.Popen([python,'-I','-B',str(HERE/'child.py')],stdin=subprocess.PIPE,
                              stdout=capture,stderr=err,cwd=target,env=env,start_new_session=True) as proc:
            t = time.monotonic()
            failure = None
            try:
                proc.stdin.write(json.dumps(options).encode())
                proc.stdin.close()
                while proc.poll() is None:
                    if time.monotonic()-t>15:
                        failure = 'timeout'
                        break
                    rss = subprocess.run(['/bin/ps','-o','rss=','-p',str(proc.pid)],
                                         env={},capture_output=True,timeout=2)
                    if proc.poll() is None:
                        check(rss.returncode==0 and rss.stdout.strip().isdigit(),'no RSS reading')
                        if int(rss.stdout)>384*1024:
                            failure = 'memory'
                            break
                    time.sleep(.025)
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.wait()
        err.seek(0)
        detail = err.read(8192).decode('utf8','replace')
        capture.seek(0)
        result = capture.read(131073).splitlines()
        if debug:
            print(detail[:3700],flush=True)
        check(result and result[0]==b'ISOLATED','isolation failed')
        if failure or proc.returncode:
            return {'status': failure or 'process','tests':{}}
        if len(result)!=2:
            return {'status':'framing','tests':{}}
        return json.loads(result[1])

def references(root,ids,debug):
    rows = {}
    for uid,(case,record) in load().items():
        if ids and uid not in ids:
            continue
        for index,src in enumerate(record['sources']):
            key = f'{uid}-{index}'
            rows[key] = []
            for mode,code in enumerate(case['files']):
                module = candidate(root,uid,index,code)
                result = dispatch(root,uid,index,module,debug)
                print(key,mode,result['status'],len(result['tests']),
                      dict(Counter((t['called'],t['result']) for t in result['tests'].values())),flush=True)
                rows[key].append(dict(module=sha(module),**result))
    return rows

def main():
    p = argparse.ArgumentParser()
    p.add_argument('cache',type=Path)
    p.add_argument('--only',nargs='+')
    p.add_argument('--debug',action='store_true')
    p.add_argument('--record',action='store_true')
    p.add_argument('--check',action='store_true')
    args = p.parse_args()
    matrix = references(args.cache,args.only,args.debug)
    if args.record:
        check(not args.only and len(matrix)==12,'partial data')
        check(all(r['status']=='ok' for runs in matrix.values() for r in runs),'failed references')
        with (HERE/'references.json').open('x') as stream:
            stream.write(json.dumps(matrix,sort_keys=True,indent=2)+'\n')
    if args.check:
        check(matrix==json.loads((HERE/'references.json').read_bytes()),'integration results changed')

if __name__=='__main__':
    main()
