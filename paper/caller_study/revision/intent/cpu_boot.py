"""Set up a checksum-pinned interpreter for an anonymous archive census."""
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import time
import zlib

RELEASE="https://github.com/astral-sh/python-build-standalone/releases/download/20261215/cpython-3.11.18%2B20261215-x86_64-unknown-linux-gnu-install_only_stripped.tar.gz"
SHA="5f30d27b1b62ad31d6a229d8da25a8d331fecde5ee64f8aef0ed53be0dadd0a3"


def collect(payload,signature,cap,cutoff):
    import shutil
    end=min(float(cutoff),time.time()+cap-135)
    if end<time.time()+240:
        print("Stopping at clock",flush=True)
        return
    out=Path("/kaggle/working/collection")
    out.mkdir()
    if os.path.exists("/dev/nvidia0"):
        raise RuntimeError("Unexpected accelerator")
    raw=zlib.decompress(base64.b64decode(payload,validate=True))
    if hashlib.sha256(raw).hexdigest()!=signature:
        raise ValueError("Changed package")
    obj=json.loads(raw)
    with tempfile.TemporaryDirectory(dir="/tmp") as d:
        root=Path(d)
        print("Stage CPU",len(obj["roster"]),shutil.disk_usage(root).free>>20,"MiB",flush=True)
        env={"PATH":"/usr/bin:/bin:/usr/local/bin","HOME":d,"LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}
        for k in ("https_proxy","HTTPS_PROXY","no_proxy","NO_PROXY","SSL_CERT_FILE","CURL_CA_BUNDLE"):
            if k in os.environ:
                env[k]=os.environ[k]
        f=root/"runtime.tar.gz"
        subprocess.run(["curl","-q","--silent","--fail","--show-error","--location","--proto","=https",
                        "--proto-redir","=https","--retry","2","--max-time","110","--max-filesize","29000000",
                        "--output",str(f),RELEASE],check=True,timeout=350,env=env)
        if f.stat().st_size!=28534998 or hashlib.sha256(f.read_bytes()).hexdigest()!=SHA:
            raise RuntimeError("Unverified interpreter")
        with tarfile.open(f,"r:gz") as t:
            t.extractall(root,filter="data")
        for fn,src in obj["source"].items():
            file=root/fn
            file.parent.mkdir(parents=True,exist_ok=True)
            file.write_bytes(src.encode())
        args=[str(root/"python/bin/python3.11"),"-ISB",str(root/"cpu_worker.py"),str(out),str(end)]
        subprocess.run(args,cwd=root,env=env,input=json.dumps(obj["roster"]).encode(),
                       check=True,timeout=max(30,end-time.time()+90))
        print("Verified package",signature,flush=True)
