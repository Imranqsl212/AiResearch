"""Opt-in offline inference with an isolated local Ollama process and one writer."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from ..collect import run, identity, local
from ..record import check
from .switch import RUNS, validate


def launch(cache, wave, cap):
    check(not (RUNS.parent/'closure.json').exists(), 'Collection closed. Do not restart.')
    path = (RUNS/wave).resolve()
    check(path.parent == RUNS, 'invalid path')
    h, _ = validate(path)
    cache = cache.resolve()
    manifest = cache / 'manifests/registry.ollama.ai/library' / h['model'].replace(':','/')
    data = manifest.read_bytes()
    check(hashlib.sha256(data).hexdigest() == h['manifest'], 'model mismatch')
    d = json.loads(data)
    for layer in [d['config'],*d['layers']]:
        file = cache/'blobs'/layer['digest'].replace(':','-')
        with file.open('rb') as f:
            check('sha256:'+hashlib.file_digest(f,'sha256').hexdigest()==layer['digest'],'corrupt weights')
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as log:
        env = dict(HOME=tmp,PATH='/usr/bin:/bin',OLLAMA_NO_CLOUD='1',OLLAMA_MODELS=str(cache),
                   OLLAMA_HOST='127.0.0.1:11686',OLLAMA_MAX_LOADED_MODELS='1',OLLAMA_NUM_PARALLEL='1',
                   OLLAMA_NOPRUNE='1',OLLAMA_KEEP_ALIVE='0')
        proc = subprocess.Popen([shutil.which('ollama'),'serve'],env=env,cwd=tmp,stdout=log,stderr=log)
        try:
            for _ in range(60):
                time.sleep(.4)
                check(proc.poll() is None,'local server unavailable')
                try:
                    local('version')
                    break
                except OSError:
                    pass
            identity(h)
            run(path,cap)
        finally:
            proc.terminate()
            proc.wait(timeout=40)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    parser.add_argument('waves',nargs='+')
    parser.add_argument('--cap',type=int)
    a = parser.parse_args()
    with (RUNS.parent.parent/'collect.py').open() as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for name in a.waves:
            launch(a.cache,name,a.cap)
