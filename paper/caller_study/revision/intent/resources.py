"""Local scheduling only. One short CPU job at a time, retaining a transfer pause.

The file lock also covers the single collector's scan. Reading codeload data
to a temporary file does not hold the CPU lock. The data and analysis rules
remain those of github_sample. No target repository code is imported.
"""
from __future__ import annotations
from contextlib import contextmanager
from pathlib import Path
import argparse
import fcntl
import json
import os
import re
import resource
import subprocess
import sys
import time

from ..github_sample import maccontrol as mac

def pages():
    value=mac.read("/usr/bin/vm_stat")
    size=int(re.search(r'page size of (\d+) bytes',value)[1])
    kib=sum(int(re.search(r'^Pages '+key+r':\s+(\d+)',value,re.M)[1])
            for key in ('inactive','free','speculative')) * size//1024
    return kib,int(re.search(r'^Swapouts:\s+(\d+)',value,re.M)[1])

def probe(root):
    if sys.platform!='darwin':
        raise RuntimeError("Local scheduler requires a Mac")
    a,s=pages()
    status=mac.snapshot(root)
    b,t=pages()
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024
    return dict(status,reclaimable_kib=min(a,b),swap_delta=t-s,peak_kib=peak)

def permits(d,heavy=False):
    enough=d["free_mib"]>=6641 and d["cpu"]<=65 and d["swap_delta"]==0
    normal=d["pressure"]==1 and d["mem_pct"]>=28 and d["reclaimable_kib"]>=900000
    light=d["pressure"]==2 and d["mem_pct"]>=38 and d["reclaimable_kib"]>=1300000
    return enough and (normal or (light and not heavy))

def ready(root,label,pause=0,heavy=False):
    if pause>0:
        time.sleep(pause)
    for i in range(180):
        d=probe(root)
        if d['peak_kib']>100*1024:
            raise RuntimeError("Restart the lightweight worker from its checkpoint")
        okay=permits(d,heavy)
        with (root/"health.jsonl").open('a') as out:
            print(json.dumps(dict(d,label=label,ok=okay,scheduler="short-v1")),file=out)
        if okay:
            return
        if i%10==0:
            print("HOLD",label,d,flush=True)
        if d['free_mib']<6144:
            raise RuntimeError("Disk reserve")
        time.sleep(6)
    raise RuntimeError("Resource hold. Resume after the system clears.")

@contextmanager
def slot(root):
    with (root/".short.lock").open("a+") as fd:
        fcntl.flock(fd,fcntl.LOCK_EX)
        fd.seek(0)
        wait=float(fd.read() or "0")+6-time.monotonic()
        if 0<wait<=7:
            time.sleep(wait)
        try:
            yield
        finally:
            fd.seek(0)
            fd.truncate()
            fd.write(str(time.monotonic()))
            fd.flush()
            fcntl.flock(fd,fcntl.LOCK_UN)

def collect(root):
    from ..github_sample import acquire,pause_on_disk
    original=acquire.ready
    parse=acquire.ex.extract
    def short(*args,**kwargs):
        with slot(root.parent):
            ready(root,"scan")
            return parse(*args,**kwargs)
    acquire.ready=ready
    acquire.ex.extract=short
    try:
        pause_on_disk.main(root)
    finally:
        acquire.ready=original
        acquire.ex.extract=parse

def task(root,args,heavy=False,timeout=180):
    # Waiting on a quiet system for a renderer must not block small recounts.
    label='run-'+Path(args[0]).name
    if heavy:
        for attempt in range(4):
            ready(root,label,heavy=True)
            with slot(root):
                current=probe(root)
                if permits(current,True):
                    subprocess.run(args,check=True,timeout=timeout)
                    return
        raise RuntimeError("Lost normal pressure before rendering")
    with slot(root):
        ready(root,label)
        subprocess.run(args,check=True,timeout=timeout)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--collect',action='store_true')
    p.add_argument('--heavy',action='store_true')
    p.add_argument('--timeout',type=int,default=180)
    p.add_argument('cmd',nargs=argparse.REMAINDER)
    a=p.parse_args()
    if a.collect:
        collect(a.root)
    else:
        task(a.root,a.cmd,heavy=a.heavy,timeout=a.timeout)
