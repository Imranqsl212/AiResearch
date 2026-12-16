"""Only re-execute source with explicit local inputs. A failed process supplies no grade."""
import argparse
import gzip
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

from ..record import check, create, dump, digest, obj_hash
from .material import HERE
from .variants import plan, manifest

SAVE = HERE / "observations.json.gz"


def direct(files,path,source,calls):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        for name,data in files.items():
            dest = root/name
            check(dest.resolve().is_relative_to(root),"invalid member")
            dest.parent.mkdir(parents=True,exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(source if name==path else data)
        temp = root/".temp"
        temp.mkdir()
        env = dict(HOME=str(temp), TMPDIR=str(temp), LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8",
                   RAPIDFUZZ_IMPLEMENTATION="python", TZ="UTC")
        result = subprocess.run([sys.executable,"-I","-B","-S",str(HERE/"worker.py")],
            input=dump(calls).encode(),cwd=root,env=env,capture_output=True,timeout=20)
        rows = result.stdout.splitlines()
        check(rows and rows[0]==b"ISOLATED", "macOS isolation unavailable")
        if result.returncode or len(rows)!=2:
            raise ValueError("worker could not finish\n"+result.stderr.decode(errors="replace")[-1500:])
        out = json.loads(rows[1])
        check(len(out)==len(calls),"receipt length")
        return out


def execute(cache,rev=False):
    check(platform.system()=="Darwin" and sys.version_info[:2]==(3,12),"macOS with CPython 3.12")
    data = []
    for i,j,files,path,pin,t,calls in plan(cache):
        print(i,j,t.key,len(calls),flush=True)
        header = manifest(i,j,path,pin,t,calls)
        rows = direct(files,path,t.code,calls[::-1] if rev else calls)
        if rev:
            rows.reverse()
        data.append(dict(trial=header,outcomes=rows))
    return dict(inputs={f:digest((HERE/f).read_bytes()) for f in
             ("tags.json","sources.json","requirements.txt","oracle.json","oracle.py",
              "material.py","variants.py","worker.py","run.py","../trees/child.py","../mechanical/rule.py")},
             runtime=platform.python_version(),receipts=data,sha256=obj_hash(data))


def read(path=SAVE):
    return json.loads(gzip.decompress(path.read_bytes()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute-in",type=Path,required=True)
    p.add_argument("--reverse",action="store_true")
    p.add_argument("--save",type=Path)
    args = p.parse_args()
    out = execute(args.execute_in,args.reverse)
    if args.save:
        create(args.save,gzip.compress((dump(out)+"\n").encode(),mtime=0))
    else:
        check(out==read(),"source execution differs")
    print(len(out["receipts"]),out["sha256"])


if __name__=="__main__":
    main()
