"""Explore one public client's two MessagePack equalities on fixed data.

The normal offline audit uses saved observations and never imports Kombu.
The optional isolated replay reads only literals from a pinned public test.
Neither repository code nor generated code is imported.
"""
from __future__ import annotations
import argparse
import ast
import base64
import csv
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy
import subprocess
import sys
import tarfile
import tempfile
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
REVISION="4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476"
TEST_HASH="ea756ec62a28cc12813a922cb7e9e6d202f404b184ee6c74d835603e5e8047b4"
MSGPACK_HASH="3b60763c1373dd60f398488069bcdc703cd08a711477b5d480eecc9f9626f47e"
TYPE="application/x-msgpack"
# Inputs to the archived client in the same order as Legacy/Witness/consumers.csv.
PROBES=[b'\x00\xff','λ'*16,{'bytes':b'xyz'},[0,-1,65536]]
LABELS=['upstream']+[str(i) for i in range(len(PROBES))]
VERSIONS={'kombu':'5.6.0','msgpack':'1.1.2'}

def check(v,message):
    if not v:
        raise ValueError(message)

def binary(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()

def signed(x):
    if type(x) is bytes:
        return ['bytes',x.hex()]
    if type(x) is list:
        return ['list',[signed(v) for v in x]]
    if type(x) is dict:
        return ['dict',[[signed(k),signed(x[k])] for k in sorted(x)]]
    check(type(x) in (int,float,str),'unexpected data type')
    return [type(x).__name__,x]

def digest(x):
    return sha256(x).hexdigest()

def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')

def upstream(path):
    """Select three literals only. The pin also covers the test methods."""
    data=path.read_bytes()
    check(digest(data)==TEST_HASH,'wrong upstream test file')
    nodes={x.lineno:x for x in ast.parse(data).body if isinstance(x,ast.Assign)}
    check(ast.unparse(nodes[30].targets[0])=='py_data' and
          ast.unparse(nodes[60].value)=='dict(py_data)' and
          ast.unparse(nodes[61].targets[0])=="msgpack_py_data['unicode']" and
          ast.unparse(nodes[63].targets[0])=='msgpack_data','fixture layout')
    val=ast.literal_eval(nodes[30].value)
    val['unicode']=ast.literal_eval(nodes[61].value)
    blob=ast.literal_eval(nodes[63].value.args[0].args[0])
    wire=base64.b64decode(''.join(blob.split()),validate=True)
    check(type(val) is dict and len(val)==5 and 1<=len(wire)<=1024,'fixture')
    return val,wire

def child():
    # Import standard-library extensions before applying the read-only filter.
    import ssl
    job=json.load(sys.stdin)
    paths=[Path(p) for p in job['files']]
    isolate=runpy.run_path(str(HERE/'isolated.py'))['isolate']
    status=isolate(paths)
    import msgpack
    import kombu
    from kombu import serialization
    from kombu.exceptions import DecodeError
    from msgpack import fallback
    versions={'kombu':kombu.__version__,'msgpack':msgpack.__version__}
    check(versions==VERSIONS and msgpack.unpackb is fallback.unpackb,'package identity')
    check(str(msgpack.__file__).startswith(str(paths[0])+'/') and
          str(serialization.__file__).startswith(str(paths[1])+'/'),'module path')

    def receive(wire):
        # One explicitly accepted format. No broker, plugins or arbitrary input.
        try:
            value=serialization.loads(wire,content_type=TYPE,content_encoding='binary',
                                      accept={TYPE})
        except DecodeError as exc:
            error=exc.args[0] if exc.args else None
            return {'status':type(exc).__name__,
                    'inner':type(error).__name__ if isinstance(error,Exception) else None,
                    'value':None}
        return {'status':'value','inner':None,'value':digest(binary(signed(value)))}

    stored=receive(bytes.fromhex(job['wire']))
    fixture=job['object']
    cases=dict(zip(LABELS,[fixture,*PROBES],strict=True))
    records=[]
    for name in LABELS[::job['order']]:
        item=cases[name]
        target=digest(binary(signed(item)))
        mime,encoding,wire=serialization.dumps(item,serializer='msgpack')
        check(mime==TYPE and encoding=='binary','client format')
        stock=receive(wire)
        results=[]
        for opt in (True,False)[::job['order']]:
            candidate=msgpack.packb(item,use_bin_type=opt)
            decoded=receive(candidate)
            results.append(dict(binary_type=opt,wire_sha256=digest(candidate),
                                wire_length=len(candidate),decoded=decoded))
        records.append(dict(case=name,expected=target,stock=stock,
                            stock_wire_sha256=digest(wire),results=results))
    print(binary(dict(versions=versions,python=sys.version.split()[0],isolation=status,
                      stored=stored,records=records)).decode())

def run(folder,out,reverse):
    lock=HERE/'kombu_wheels.json'
    wheels=json.loads(lock.read_bytes())
    check([r['package'] for r in wheels]==['kombu','amqp','vine','packaging','tzdata'],'dependency list')
    paths=[]
    for row in wheels:
        name=row['filename']
        check(re.fullmatch(r'[-.A-Za-z_0-9]+\.whl',name),'wheel name')
        path=folder/'wheels'/name
        check(path.stat().st_size==row['size'] and digest(path.read_bytes())==row['sha256'],'package checksum')
        paths.append(str(path.resolve()))
    archive=folder/'msgpack-1.1.2.tar.gz'
    check(archive.stat().st_size==173581 and digest(archive.read_bytes())==MSGPACK_HASH,'serializer')
    fixture,wire=upstream(folder/'upstream.txt')
    out.mkdir(parents=True,exist_ok=True)
    dest=out/('reverse.json' if reverse else 'forward.json')
    check(not dest.exists(),'preserve existing transcript')
    start=stamp()
    with tempfile.TemporaryDirectory(prefix='receiver-') as tmp:
        f=Path(tmp).resolve()/'pure.zip'
        with tarfile.open(archive,'r:gz') as src,ZipFile(f,'w') as z:
            for k in ('__init__','exceptions','ext','fallback'):
                name='msgpack/'+k+'.py'
                part=src.getmember('msgpack-1.1.2/'+name)
                check(part.isfile() and 0<part.size<120000,'msgpack member')
                z.writestr(name,src.extractfile(part).read())
        job=dict(files=[str(f),*paths],object=fixture,wire=wire.hex(),order=-1 if reverse else 1)
        p=subprocess.run([sys.executable,'-IBS',str(Path(__file__).resolve()),'child'],
              cwd=tmp,env={'LC_ALL':'C','LANG':'C','MSGPACK_PUREPYTHON':'1'},
              input=json.dumps(job,ensure_ascii=True,allow_nan=False).encode(),capture_output=True,timeout=15)
        if p.returncode:
            raise RuntimeError(p.stderr.decode()[-950:])
        x=json.loads(p.stdout)
    receipt=dict(start=start,end=stamp(),direction=job['order'],data=x,test=TEST_HASH,commit=REVISION,
                 stored_wire_sha256=digest(wire),wheels=digest(lock.read_bytes()),codec=MSGPACK_HASH)
    with dest.open('xb') as h:
        h.write(binary(receipt)+b'\n')
    print('Receiver cases',len(x['records']),'direction',job['order'],'receipt',digest(dest.read_bytes()))

def verify_run(path,order):
    receipt=json.loads(path.read_bytes())
    check(receipt['test']==TEST_HASH and receipt['commit']==REVISION and receipt['codec']==MSGPACK_HASH
          and receipt['wheels']==digest((HERE/'kombu_wheels.json').read_bytes()),'input identities')
    check(receipt['direction']==order and receipt['start']<=receipt['end'],'order or time')
    data=receipt['data']
    check(data['versions']==VERSIONS and data['isolation']=='read-only-v1','runtime')
    check([x['case'] for x in data['records']]==LABELS[::order],'case coverage')
    for r in data['records']:
        check([x['binary_type'] for x in r['results']]==[True,False][::order],'candidate order')
        r['results']=r['results'][::order]
    data['records']=data['records'][::order]
    return data,receipt['stored_wire_sha256']

def compare(folder,witness,out):
    from .stats import save
    x,wire=verify_run(folder/'forward.json',1)
    check((x,wire)==verify_run(folder/'reverse.json',-1),'repetition changed')
    with (witness/'consumers.csv').open(encoding='utf8',newline='') as f:
        archived=[r for r in csv.DictReader(f) if r['decoder']=='unpackb']
    probes={(r['probe'],r['setting']):r for r in archived}
    check(len(archived)==len(probes)==8,'need all eight archived probes')
    stored=x['stored']
    check(stored['status']=='value' and stored['value']==x['records'][0]['expected'],'stored object')
    rows=[]
    for item in x['records']:
        case=item['case']
        expected=item['expected']
        check(re.fullmatch('[a-f0-9]{64}',expected),'object digest')
        check(item['stock']==item['results'][0]['decoded'] and
              item['stock_wire_sha256']==item['results'][0]['wire_sha256'],'client encoding')
        if case!='upstream':
            check(expected==digest(binary(signed(PROBES[int(case)]))),'archived input')
        for result in item['results']:
            decoded=result['decoded']
            flag=result['binary_type']
            if case=='upstream':
                original=wire
                match=decoded==stored
            else:
                source=probes[case,str(flag)]
                payload=bytes.fromhex(source['hex'])
                check(digest(payload)==result['wire_sha256'] and len(payload)==result['wire_length'],
                      'archived wire identity')
                obs=json.loads(source['read'])
                if obs[0]=='value':
                    check(decoded==dict(inner=None,status='value',value=digest(binary(obs[1]))),
                          'decoder value mismatch')
                else:
                    check(obs[0]=='decoder_error' and decoded['status']=='DecodeError' and
                          decoded['inner']==obs[1] and decoded['value'] is None,'decoder exception')
                original=item['stock_wire_sha256']
                match=decoded['value']==expected
            rows.append(dict(case=case,binary_type=flag,observed_bytes=result['wire_length'],
                             same_bytes=int(result['wire_sha256']==original),status=decoded['status'],
                             inner=decoded['inner'] or '',matches=int(match)))
    save(out/'kombu_receivers.csv',rows)
    print('MessagePack stored-object check passed. Fixture comparisons',
          [r['matches'] for r in rows[:2]],'archived typed matches for True, False',
          [sum(r['matches'] for r in rows[2:] if r['binary_type']==k) for k in (True,False)])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    ap=p.add_subparsers(dest='action',required=True)
    ap.add_parser('child')
    a=ap.add_parser('run')
    a.add_argument('folder',type=Path)
    a.add_argument('out',type=Path)
    a.add_argument('--reverse',action='store_true')
    a=ap.add_parser('check')
    a.add_argument('folder',type=Path)
    a.add_argument('witness',type=Path)
    a.add_argument('out',type=Path)
    a=p.parse_args()
    if a.action=='child':
        child()
    elif a.action=='run':
        run(a.folder,a.out,a.reverse)
    else:
        compare(a.folder,a.witness,a.out)
