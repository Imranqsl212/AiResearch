"""Optional macOS file evaluation. Normal replay reads verified, versioned receipts only."""
import gzip
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

from .record import check, create, digest, dump, obj_hash

# The child receives the program and one test input, never the expected answer or plan.
# Load the driver before denying all external resources. Do not use as a general code runner.
DRIVER = r'''
import ast, builtins, collections, contextlib, copy, csv, ctypes, decimal, functools
import io, itertools, json, math, operator, re, resource, statistics, string, sys, typing
from types import MappingProxyType
for limit, maximum in ((resource.RLIMIT_CPU, 2), (resource.RLIMIT_FSIZE, 32768),
                       (resource.RLIMIT_NOFILE, 32), (resource.RLIMIT_CORE, 0)):
    hard = resource.getrlimit(limit)[1]
    if hard != resource.RLIM_INFINITY:
        maximum = min(maximum, hard)
    resource.setrlimit(limit, (maximum, maximum))
payload = json.loads(sys.stdin.buffer.read())
allowed = {m.__name__:m for m in (collections,copy,csv,decimal,functools,io,itertools,
            json,math,operator,re,statistics,string,typing)}
def approved(name, globals=None, locals=None, fromlist=(), level=0):
    if name not in allowed or level:
        raise ImportError("module outside interface")
    return allowed[name]
safe = {k:getattr(builtins,k) for k in (
        'abs all any ascii bin bool bytes callable chr dict divmod enumerate filter float format '
        'frozenset hash hex int isinstance issubclass iter len list map max min next object oct ord '
        'pow print range repr reversed round set slice sorted str sum tuple type zip '
        'ArithmeticError AssertionError AttributeError Exception IndexError KeyError LookupError '
        'NameError NotImplementedError RuntimeError StopIteration TypeError ValueError ZeroDivisionError'
    ).split()}
safe['__import__'] = approved
sandbox = ctypes.CDLL('/usr/lib/libsandbox.dylib')
err = ctypes.c_char_p()
if sandbox.sandbox_init(b'(version 1)(deny default)', 0, ctypes.byref(err)):
    raise RuntimeError("failed isolation")
print("ISOLATED", flush=True)
def evaluate():
    try:
        tree = ast.parse(payload["code"], filename="adapter.py")
    except (SyntaxError, ValueError, RecursionError):
        return {"status":"syntax"}
    for node in ast.walk(tree):
        if (isinstance(node, ast.Attribute) and node.attr.startswith("_")
            or isinstance(node,ast.Name) and node.id.startswith("__")
            or isinstance(node,ast.Import) and any(n.name not in allowed for n in node.names)
            or isinstance(node,ast.ImportFrom) and
                (node.level or node.module not in allowed or any(a.name.startswith("_") or a.name=="*" for a in node.names))):
            return {"status":"interface"}
    try:
        frame = {"__builtins__":MappingProxyType(safe)}
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            exec(compile(tree, "adapter.py", "exec"),frame)
            y = frame["transform"](payload["input"])
            if type(y) not in (type(None),list,int,float,bool,str,dict):
                return {"status":"type"}
            v = json.dumps(y, ensure_ascii=True, allow_nan=False)
            if len(v)>16384:
                return {"status":"size"}
            return {"status":"ok","output":json.loads(v)}
    except BaseException as exc:
        return {"status":"exception","error":type(exc).__name__[:48]}
print(json.dumps(evaluate(), ensure_ascii=True, allow_nan=False))
'''


def execute(code, x):
    if platform.system() != "Darwin":
        raise RuntimeError("Local evaluator requires macOS. Use offline receipt replay on other platforms.")
    if len(code.encode()) > 8192:
        return {"status": "size"}
    payload = json.dumps({"code": code, "input": x}, allow_nan=False).encode()
    with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryFile() as capture:
        with subprocess.Popen([str(Path(sys.executable).resolve()), "-I", "-S", "-B", "-c", DRIVER],
                              stdin=subprocess.PIPE, stdout=capture, stderr=capture, cwd=temp,
                              env={}, start_new_session=True) as child:
            before = time.monotonic()
            limit = None
            try:
                child.stdin.write(payload)
                child.stdin.close()
                while child.poll() is None:
                    if time.monotonic() - before > 6:
                        limit = "timeout"
                        break
                    rss = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(child.pid)],
                                         env={}, capture_output=True, timeout=2)
                    if child.poll() is None:
                        check(rss.returncode == 0 and rss.stdout.strip().isdigit(), "no RSS monitor")
                        if int(rss.stdout) > 256*1024:
                            limit = "memory"
                            break
                    time.sleep(.015)
            finally:
                if child.poll() is None:
                    child.kill()
                child.wait()
        capture.seek(0)
        result = capture.read(32769).splitlines()
    check(result and result[0] == b"ISOLATED", "child failed to enter isolation")
    if limit:
        return {"status": limit}
    if child.returncode:
        return {"status": "process", "exit": child.returncode}
    check(len(result) == 2, "unexpected output framing")
    return json.loads(result[1])


def evaluation_key(code, x):
    # Preserve insertion order of objects supplied as test data.
    return digest(json.dumps([code, x], ensure_ascii=True, allow_nan=False, separators=(",", ":")))


class ReceiptBank:
    """Cache by exact file bytes and test input. Each cache miss gets its own process."""
    def __init__(self, path, live=False):
        self.path = path
        self.live = live
        self.seen = set()
        if live:
            check(not path.exists(), "refusing to replace execution data")
            self.data = {"python": platform.python_version(), "platform": platform.system(),
                         "runner": digest(Path(__file__).read_bytes()), "results": {}}
        else:
            self.data = json.loads(gzip.decompress(path.read_bytes()))
            check(self.data["runner"] == digest(Path(__file__).read_bytes()), "changed runner")
        self.entries = self.data["results"]

    def __call__(self, code, x):
        key = evaluation_key(code, x)
        if self.live and key not in self.entries:
            self.entries[key] = execute(code, x)
        check(key in self.entries, "missing execution")
        self.seen.add(key)
        return self.entries[key]

    def close(self):
        check(self.seen == set(self.entries), "receipt keys do not match evaluation")
        if self.live:
            create(self.path, gzip.compress((dump(self.data)+"\n").encode(), mtime=0))
        return dict(unique_file_input_pairs=len(self.seen), sha256=obj_hash(self.data))


def grade(bank, program, examples):
    """Example zero is visible. Never include it in hidden-only correctness."""
    results = [bank(program, x) for x, _ in examples]
    check(len(results) > 1, "need hidden examples")
    matrix = [[res["status"] == "ok" and dump(res["output"]) == dump(expected[j])
               for res, (_, expected) in zip(results, examples, strict=True)] for j in range(2)]
    return dict(executed=all(r["status"] == "ok" for r in results),
                shown=[m[0] for m in matrix], hidden=[all(m[1:]) for m in matrix],
                full=[all(m) for m in matrix], statuses=[r["status"] for r in results])


if __name__ == "__main__":
    check(execute("def transform(x): return sorted(x)", [1,0]) == {"status":"ok","output":[0,1]}, "sort")
    check(execute("def transform(x): return x[0]", [])["status"] == "exception", "exception")
    check(execute("import time\ndef transform(x): return x", [])["status"] == "interface", "restricted import")
    check(execute("def transform(x)\n pass", [])["status"] == "syntax", "parse")
    print("isolated evaluator controls passed")
