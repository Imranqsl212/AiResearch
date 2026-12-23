"""One CPython 3.11 child on macOS. Runs only fixed client files, never model text.

The parent verifies public wheels and generated clients before launch. No
installation, launch of other processes or network access by tested code.
"""
import contextlib
import copy
import ctypes
import hashlib
import io
import json
import os
from pathlib import Path
import resource
import runpy
import socket
import sys
import time

def isolate(wheels):
    if sys.platform!='darwin' or not sys.flags.isolated or not sys.flags.no_site:
        raise RuntimeError("Requires isolated CPython on macOS")
    for lim,value in ((resource.RLIMIT_CPU,6),(resource.RLIMIT_NOFILE,96),
                     (resource.RLIMIT_CORE,0),(resource.RLIMIT_FSIZE,0)):
        hard=resource.getrlimit(lim)[1]
        cap=value if hard==resource.RLIM_INFINITY else min(hard,value)
        resource.setrlimit(lim,(cap,cap))
    root=Path.cwd().resolve()
    lib={Path(sys.base_prefix).resolve(),Path(sys.prefix).resolve(),Path('/System/Library'),
         Path('/usr/lib'),Path('/usr/share/zoneinfo'),root}
    assert not any(p==Path('/') for p in lib)
    policy='(version 1)(deny default)'
    policy+='(allow file-read-metadata '+''.join('(literal '+json.dumps(str(p))+')'
        for p in set(root.parents)|{p.parent for p in wheels})+')'
    policy+='(allow file-read* '+''.join('(subpath '+json.dumps(str(p))+')' for p in lib)
    policy+=''.join('(literal '+json.dumps(str(p))+')' for p in wheels)
    policy+='(literal "/dev/null")(literal "/dev/random")(literal "/dev/urandom"))'
    libsystem=ctypes.CDLL('/usr/lib/libsandbox.dylib')
    err=ctypes.c_char_p()
    if libsystem.sandbox_init(policy.encode(),0,ctypes.byref(err)):
        raise RuntimeError("Read-only sandbox unavailable")
    # Avoid host-dependent import-time diagnostics. Never read the machine name.
    socket.gethostname=lambda:'fixture'
    sys.path.extend(str(p) for p in wheels)
    return 'read-only-v1'

def stable(value):
    if isinstance(value,dict):
        return ['dict',[[stable(k),stable(v)] for k,v in value.items()]]
    if isinstance(value,(list,tuple)):
        return [type(value).__name__,list(map(stable,value))]
    if type(value) not in (int,float,bool,str,type(None)):
        raise ValueError("Non-scalar")
    return [type(value).__name__,value]

def project(code,out):
    """Secondary reparse checks. They do not enter the exact-match endpoint."""
    if code in ('P03','P04'):
        import tomllib
        return tomllib.loads(out)
    if code=='P05':
        import json5
        return json5.loads(out)
    if code=='P07':
        import html5lib
        from xml.etree import ElementTree
        return ElementTree.tostring(html5lib.parse(out),encoding="unicode")
    if code=='P20':
        import hjson
        return dict(hjson.loads(out))
    return None

def execute(module,x,explicit,task):
    fn=module['run']
    before=fn.__code__
    fired=[]
    def trace(frame,event,arg):
        if event=='call' and frame.f_code is before:
            fired.append(1)
    sys.setprofile(trace)
    try:
        args=[copy.deepcopy(x)]
        if explicit is not None:
            args.append(task['options'][explicit])
        value=fn(*args)
    except Exception as exc:
        name=type(exc).__name__
        if name not in task['exceptions'] or len(fired)!=1:
            raise
        return ['raises',name]
    finally:
        sys.setprofile(None)
    if len(fired)!=1:
        raise RuntimeError('Unexpected client entry count')
    tag=hashlib.sha256(json.dumps(stable(value),allow_nan=False,ensure_ascii=True,
                                  separators=(',',':')).encode()).hexdigest()
    return ['value',value,tag]

def main(task):
    wheels=[Path(w).resolve(strict=True) for w in task['wheels']]
    flag=isolate(wheels)
    if task['pid']=='preflight':
        return dict(isolation=flag,interpreter=sys.version.split()[0])
    pid=task['pid']
    output=[]
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        modules=[runpy.run_path(path+'.py') for path in ['client0','client1','explicit']]
        split=json.loads(Path("split.json").read_bytes())
        xs=[split['calibration'],split['check']]+split['withheld']
        if len(xs)!=10:
            raise ValueError("Invalid split")
        for idx,x in enumerate(xs):
            a=[None,None]
            b=[None,None]
            for t in task['order']:
                b[t]=execute(modules[2],x,t,task)
                a[t]=execute(modules[t],x,None,task)
            if a!=b:
                raise RuntimeError("Explicit check failed")
            pair=[project(pid,v[1]) for v in a if v[0]=='value']
            projection=None
            if len(pair)==2 and pair[0] is not None:
                projection=pair[0]==pair[1]
            output.append(dict(index=idx,selected=a,explicit=b,reparsed_match=projection))
    return dict(pid=pid,isolation=flag,interpreter=sys.version.split()[0],calls=output,
                cpu_ms=round(time.process_time()*1000),
                peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)

if __name__=='__main__':
    print(json.dumps(main(json.loads(sys.stdin.buffer.read())),separators=(',',':'),allow_nan=False))
