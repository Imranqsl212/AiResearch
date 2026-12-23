"""Separate retrospective HTTPX wheel check. No GitHub source is executed.

Invoke through the command-line subcommands below. The default publication
workflow only checks saved application transcripts, without importing HTTPX.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
VERSIONS = ('0.27.2','0.28.0')
CASES = {
    'wsgi': {'example':123},
    'requests': {'a':'123'},
    'neither': [],
    'space': [1, 2],
    'escape': ['λ'],
    'both': ['λ', 2],
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def raw(value):
    return json.dumps(value, sort_keys=True, separators=(',',':'), ensure_ascii=True).encode()


def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def child():
    # Called from an empty directory in an isolated child. An allowlist
    # precedes the first third-party import. The client has only WSGI I/O.
    # CPython links the standard ssl module outside its installation root.
    # Load just this dependency before isolation. No third-party imports here.
    import ssl
    job=json.load(sys.stdin)
    wheels=[Path(x) for x in job['wheels']]
    isolate=runpy.run_path(str(HERE/'isolated.py'))['isolate']
    status=isolate(wheels)
    import httpx
    check(httpx.__version__==job['version'],'wrong library')
    check(str(httpx.__file__).startswith(str(wheels[0])+'/'),'module origin')
    got=[]
    def receiver(env, start):
        check(env['REQUEST_METHOD']=='POST' and env['CONTENT_TYPE']=='application/json','request fields')
        body=env['wsgi.input'].read()
        check(int(env['CONTENT_LENGTH'])==len(body),'received length')
        route=env['PATH_INFO']
        check(route in ('/body','/echo'),'local route')
        got.append(body)
        if route=='/body':
            result=body
            media='text/plain'
        else:
            result=raw({'body':body.decode('utf8')})
            media='application/json'
        start('200 OK',[('Content-Type',media),('Content-Length',str(len(result)))])
        return [result]

    order=list(CASES)
    if job['reverse']:
        order.reverse()
    results=[]
    with httpx.Client(transport=httpx.WSGITransport(app=receiver),
                      base_url='http://testserver',trust_env=False) as client:
        for code in order:
            route='/body' if code=='wsgi' else '/echo'
            response=client.post(route,json=CASES[code])
            check(response.status_code==200 and len(got)==len(results)+1,'receiver count')
            observed=response.text if route=='/body' else response.json()['body']
            results.append(dict(case=code,route=route,body_hex=got[-1].hex(),
                content_length=int(response.request.headers['content-length']),
                returned_hex=response.content.hex(),comparison=observed,decoded=json.loads(observed)))
    print(raw(dict(version=httpx.__version__, isolation=status, reverse=job['reverse'],
                   python=sys.version.split()[0], results=results)).decode())


def run(directory, out, version, reverse):
    from .run_clients import wheel, driver
    driver('preflight')
    lock=(HERE/'httpx_wheels.json').read_bytes()
    specs=[x for x in json.loads(lock) if x['package']!='httpx' or x['version']==version]
    check(len(specs)==8 and specs[0]['package']=='httpx','wheel set')
    paths=[wheel(directory,x) for x in specs]
    from zipfile import ZipFile
    out.mkdir(parents=True,exist_ok=True)
    target=out/(version+'-'+str(int(reverse))+'.json')
    check(not target.exists(),'preserve measured record')
    start=stamp()
    with tempfile.TemporaryDirectory() as cwd:
        # The older HTTPX loads certifi.where() during import. Supply the
        # data in place so no package can write in the child process.
        idx=next(i for i,r in enumerate(specs) if r["package"]=="certifi")
        with ZipFile(paths[idx]) as z:
            destination=Path(cwd).resolve()/"certifi"
            destination.mkdir()
            for name in ("__init__.py","core.py","cacert.pem"):
                (destination/name).write_bytes(z.read("certifi/"+name))
        paths[idx]=str(destination.parent)
        job=dict(wheels=paths,version=version,reverse=reverse)
        p=subprocess.run([sys.executable,'-ISB',str(HERE/'httpx_demo.py'),'child'],
             input=raw(job),cwd=cwd,capture_output=True,timeout=15,
             env={'LANG':'C','LC_ALL':'C','TZ':'UTC','PATH':'/usr/bin:/bin'})
    if p.returncode:
        print(p.stderr.decode(errors='replace')[-1400:],file=sys.stderr)
        raise RuntimeError('isolated HTTPX child failed')
    value=json.loads(p.stdout)
    value.update(start=start,end=stamp(),lock_sha256=hashlib.sha256(lock).hexdigest())
    check(value['isolation']=='read-only-v1' and len(value['results'])==len(CASES),'incomplete receipt')
    with target.open('xb') as f:
        f.write(raw(value)+b'\n')
    print(version,reverse,'isolated WSGI requests',len(value['results']))


def compare(directory, patch, out):
    from .stats import save
    from .panel_checks import read
    source=read(patch)
    check(len(source)==3 and {row['file'] for row in source}=={'requests','wsgi'},'S5 locations')
    lock=hashlib.sha256((HERE/'httpx_wheels.json').read_bytes()).hexdigest()
    data={}
    for v in VERSIONS:
        pair=[]
        for reverse in (False, True):
            record=json.loads((directory/(v+'-'+str(int(reverse))+'.json')).read_bytes())
            check(record['version']==v and record['lock_sha256']==lock and record['reverse'] is reverse and
                  record['isolation']=='read-only-v1' and record['start']<=record['end'],'record')
            pair.append(record['results'])
        check(pair[0]==pair[1][::-1] and [r['case'] for r in pair[0]]==list(CASES),'execution repeat')
        data[v]={r['case']:r for r in pair[0]}
    rows=[]
    for label, payload in CASES.items():
        expected=[json.dumps(payload).encode(),json.dumps(payload,ensure_ascii=False,allow_nan=False,
                                                          separators=(',',':')).encode()]
        received=[]
        values=[]
        for idx,v in enumerate(VERSIONS):
            r=data[v][label]
            body=bytes.fromhex(r['body_hex'])
            returned=bytes.fromhex(r['returned_hex'])
            check(r['route']==('/body' if label=='wsgi' else '/echo'),'receiver')
            check(len(body)==r['content_length'] and body==expected[idx],'wire representation')
            result=returned.decode() if label=='wsgi' else json.loads(returned)['body']
            check(result==r['comparison']==body.decode('utf-8'),'application response')
            check(raw(json.loads(result))==raw(r['decoded'])==raw(payload),'value')
            received.append(body)
            values.append(r['decoded'])
        assertions=[r for r in source if r['file']==label]
        for a in assertions:
            check(a['input_sha256']==hashlib.sha256(raw(payload)).hexdigest(),'source request')
            for i,policy in enumerate(('legacy','compact')):
                for j,revision in enumerate(('before','after')):
                    check(int(a[policy+'_matches_'+revision])==(received[i]==expected[j]),
                          'recorded assertion')
        rows.append(dict(case=label,locations=len(assertions),legacy_bytes=len(received[0]),
                         compact_bytes=len(received[1]),different_body=int(received[0]!=received[1]),
                         different_decoded=int(raw(values[0])!=raw(values[1]))))
    save(out/'httpx_receivers.csv',rows)
    print('Historical payloads',sum(bool(r['locations']) for r in rows),'locations',len(source),
          'distinct bodies',sum(r['different_body'] for r in rows),
          'distinct decoded results',sum(r['different_decoded'] for r in rows))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    actions=ap.add_subparsers(dest='action',required=True)
    actions.add_parser('child',help=argparse.SUPPRESS)
    x=actions.add_parser('run')
    x.add_argument('directory',type=Path)
    x.add_argument('out',type=Path)
    x.add_argument('version',choices=VERSIONS)
    x.add_argument('--reverse',action='store_true')
    x=actions.add_parser('check')
    x.add_argument('directory',type=Path)
    x.add_argument('patch',type=Path)
    x.add_argument('out',type=Path)
    args=ap.parse_args()
    if args.action=='child':
        child()
    elif args.action=='run':
        run(args.directory,args.out,args.version,args.reverse)
    else:
        compare(args.directory,args.patch,args.out)
