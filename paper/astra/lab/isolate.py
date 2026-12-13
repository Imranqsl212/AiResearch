"""Local patch execution. No fallback to unsandboxed execution."""
import json
import time
from pathlib import Path
import subprocess
import sys
import tempfile

# The test driver exposes one input at a time. Neither target nor expected answers enter the child.
DRIVER = """
import json, resource, sys
for limit, amount in [(resource.RLIMIT_CPU,2), (resource.RLIMIT_FSIZE,65536),
                      (resource.RLIMIT_NOFILE,32)]:
    hard=resource.getrlimit(limit)[1]
    if hard!=resource.RLIM_INFINITY: amount=min(hard,amount)
    resource.setrlimit(limit,(amount,amount))
if sys.platform=="darwin":
    import ctypes, os, io, itertools, csv, sqlite3, types
    source=open("adapter.py").read()
    lib=ctypes.CDLL("/usr/lib/libsandbox.dylib")
    err=ctypes.c_char_p()
    if lib.sandbox_init(b"(version 1)(deny default)",0,ctypes.byref(err)):
        raise RuntimeError(err.value)
    import types
    adapter=types.ModuleType("adapter")
    exec(compile(source,"adapter.py","exec"),adapter.__dict__)
else:
    import adapter
print(json.dumps(adapter.transform(json.loads(sys.stdin.readline())),allow_nan=False))
"""


def run_one(code, x):
    if len(code.encode())>8192:
        raise ValueError("file size")
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp).resolve()
        (work/"adapter.py").write_text(code)
        (work/"check.py").write_text(DRIVER)
        if sys.platform=="darwin":
            exe=Path(sys.executable).resolve()
            # Finish interpreter startup before applying deny-all in the driver.
            cmd=[str(exe),"-B","-S","-E","check.py"]
        else:
            cmd=["docker","run","--pull=never","--rm","--network=none","--read-only","--user=65534",
                 "--memory=256m","--cpus=1","--pids-limit=8","--cap-drop=ALL","--security-opt=no-new-privileges",
                 "-i","-v",f"{work}:/src:ro","-w","/src","python:3.12-slim","python","-B","-S","-E","check.py"]
            work.chmod(0o755)
        with tempfile.TemporaryFile() as output:
            with subprocess.Popen(cmd,cwd=work,env={"PATH":"/usr/bin:/bin:/usr/local/bin"},
                                  stdin=subprocess.PIPE,stdout=output,stderr=output) as result:
                deadline=time.monotonic()+6
                try:
                    result.stdin.write((json.dumps(x)+"\n").encode())
                    result.stdin.close()
                    while result.poll() is None:
                        if time.monotonic()>deadline:
                            raise TimeoutError("wall limit")
                        if sys.platform=="darwin":
                            check=subprocess.run(["/bin/ps","-o","rss=","-p",str(result.pid)],capture_output=True)
                            if result.poll() is None and (check.returncode or int(check.stdout)>256*1024):
                                raise RuntimeError("RSS limit or monitoring failure")
                        time.sleep(.01)
                finally:
                    if result.poll() is None:
                        result.kill()
            output.seek(0)
            msg=output.read(65537)
        if result.returncode or len(msg)>65536:
            raise RuntimeError(str(result.returncode)+" "+msg[:500].decode(errors="replace"))
        return json.loads(msg)


if __name__=="__main__":
    print(run_one("def transform(x): return x",5))
