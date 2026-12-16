"""Two covering searches and a separate orbit count. Check witnesses without a compiler."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
if not __package__:
    sys.path.insert(0,str(HERE))
    from run import check_witnesses,verify_exclusions,require
else:
    from .run import check_witnesses,verify_exclusions,require

DEST=HERE/"certificate.json"
ROWS=HERE/"orbits.txt"


def hashes():
    names=("fixed_short/bound.cc","fixed_short/run.py","fixed_short_audit/verify.c")
    return {name:sha256((HERE.parent/name).read_bytes()).hexdigest() for name in names}


def compile_and_run():
    hashes_before=hashes()
    files={}
    for name,flag in (("cached",[]),("plain",["--plain"])):
        out=subprocess.check_output([sys.executable,"-B","-I","-S",str(HERE/"run.py"),*flag],text=True)
        files[name]=out.splitlines()
        print(name,"exclusions checked",flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        binary=str(Path(tmp)/"orbit")
        compiler=shlex.split(os.environ.get("CC","cc"))
        src=HERE.parent/"fixed_short_audit"/"verify.c"
        subprocess.run([*compiler,"-O3","-std=c11",str(src),"-o",binary],check=True)
        output=subprocess.check_output([binary,"--all"],text=True)
        raw="".join(line.rstrip()+"\n" for line in output.splitlines()).encode()
    require(hashes_before==hashes(),"source changed during enumeration")
    return dict(sha256=hashes_before,orbits_sha256=sha256(raw).hexdigest(),**files),raw


def projections(d,lo,hi):
    require(len(set(lo+hi))==len(lo+hi),"duplicate word")
    require(all(0<=w<1024 and w.bit_count()==k for arr,k in ((lo,4),(hi,6)) for w in arr),
            "label error")
    errors=[]
    for js in combinations(range(10),d):
        mask=sum(1<<j for j in js)
        errors.append(sum((Counter(w&mask for w in lo)&Counter(w&mask for w in hi)).values()))
    require(min(errors)==1,"projection loss")
    return d,len(lo),len(hi)


def orbit(lines):
    found=Counter()
    seen=set()
    while lines[0].startswith("reads "):
        _,d,tag,*nums=lines.pop(0).split()
        require(tag=="low","expected low family")
        j=nums.index("high")
        lo=list(map(int,nums[:j]))
        key=projections(int(d),lo,list(map(int,nums[j+1:])))
        token=key,tuple(sorted(lo))
        require(token not in seen,"duplicate low family")
        found[key]+=1
        seen.add(token)
    require(found=={(5,3,6):3,(5,5,5):471,(6,5,7):3,(6,6,6):56,(7,8,8):4},"class splits")
    require(len(lines)==10 and lines[0].startswith("size") and
            lines[-1]=="Minimum totals 9 12 16. Balanced minima 10 12 16.","orbit totals")
    counts=[]
    for a,line in enumerate(lines[1:-1],1):
        size,count,*cols=line.split()
        require(int(size)==a and int(count)>0 and len(cols)==3,"orbit row")
        for d,b,value in zip((5,6,7),(9,12,16),cols,strict=True):
            expect="-" if 2*a>b+1 else str(found[d,a,max(a,b-a)])
            require(value==expect,"extendible families")
        counts.append(int(count))
    return counts


def verify(certificate,raw):
    require(certificate["sha256"]==hashes() and certificate["orbits_sha256"]==sha256(raw).hexdigest(),
            "exclusion input drift")
    sizes=orbit(raw.decode().splitlines())
    controls=check_witnesses()
    limits=[]
    for name in ("cached","plain"):
        lines=certificate[name]
        i=lines.index("reads low high families search_calls")
        require(i==7 and len(lines)==i+18 and lines[6]=="Cover search accepted all five witness families.",
                "exclusion table")
        verify_exclusions("\n".join(lines[i:-2]),controls)
        data={}
        for line in lines[i+1:-2]:
            d,a,b,n,calls=map(int,line.split())
            require(n>=sizes[a-1] and (d,a,b) not in data,"orbit coverage")
            data[d,a,b]=n
        limits.append(data)
    require(limits[0].keys()==limits[1].keys() and all(n<=limits[1][k] for k,n in limits[0].items()),
            "family counts")
    print("Low-family orbits",sizes,"and 537 positive examples verified.")


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    flag=parser.add_mutually_exclusive_group()
    flag.add_argument("--write",action="store_true",help="run all searches and write absent files")
    flag.add_argument("--exhaustive",action="store_true",help="run all searches and compare")
    opts=parser.parse_args()
    if opts.write or opts.exhaustive:
        results,raw=compile_and_run()
        verify(results,raw)
        if opts.write:
            require(not DEST.exists() and not ROWS.exists(),"saved certificate already exists")
            with ROWS.open("xb") as f:
                f.write(raw)
            with DEST.open("x",encoding="utf-8") as f:
                f.write(json.dumps(results,sort_keys=True,indent=2)+"\n")
        require(results==json.loads(DEST.read_bytes()) and raw==ROWS.read_bytes(),"changed enumeration")
    else:
        verify(json.loads(DEST.read_bytes()),ROWS.read_bytes())
