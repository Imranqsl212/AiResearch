"""Release-pair excerpts. Replay uses receipts and never executes submitted source."""
import argparse
import gzip
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

from .. import sandbox
from ..record import check, create, digest, dump, obj_hash
from .fixtures import examples
from .sources import HERE, UIDS, file, records

CONTROLS = HERE/"controls.json.gz"
DRIVER = sandbox.DRIVER.replace(
    "import ast, builtins", "import unicodedata, ast, builtins"
).replace("(collections,copy,csv,", "(unicodedata,collections,copy,csv,")
check(DRIVER.count("unicodedata")==2, "driver changed")


def identity():
    return obj_hash({p.name:digest(p.read_bytes()) for p in (
        Path(__file__), Path(sandbox.__file__))})


# Local copy of the frozen supervisor. Only the child import list differs.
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


def program(uid, text):
    return text.rstrip()+"\n\n\ndef transform(x):\n    return "+records()[uid]["entry"]+"(*x[0], **x[1])\n"


def cases(uid):
    return [([r["args"],r["kwargs"]],r["outputs"]) for r in examples(uid)]


def inspect(bank,uid,source):
    body = program(uid,source)
    rows = cases(uid)
    return {name:sandbox.grade(bank,body,group) for name,group in [
        ("study",rows[:13]), ("independent",rows[:1]+rows[13:]), ("complete",rows)]}


def controls(live=False):
    if live:
        check(not CONTROLS.exists(), "control bank already present")
        check(sys.version_info[:2]==(3,11),"requires Python 3.11 to recollect")
        data = dict(runner=identity(),python=platform.python_version(),results={})
    else:
        data = json.loads(gzip.decompress(CONTROLS.read_bytes()))
        check(data["runner"]==identity() and data["python"].startswith("3.11."),"runner changed")
    seen,issues = set(),[]
    entries = data["results"]

    def bank(code,x):
        key = sandbox.evaluation_key(code,x)
        if live and key not in entries:
            entries[key] = execute(code,x)
        seen.add(key)
        return entries[key]

    for uid in UIDS:
        for start in (0,1):
            source = file(uid,start)
            for n,(x,expected) in enumerate(cases(uid)):
                result = bank(program(uid,source),x)
                if dump(result)!=dump(dict(status="ok",output=expected[start])):
                    issues.append((uid,start,n,x,expected[start],result))
            for group in inspect(bank,uid,source).values():
                for label in ("hidden","shown","full"):
                    if group[label]!=[start==0,start==1]:
                        issues.append((uid,start,label,group[label]))
    check(not issues, f"control discrepancies {issues!r}")
    check(seen==set(entries) and len(entries)==8*37, "control count")
    if live:
        create(CONTROLS,gzip.compress((dump(data)+"\n").encode(),mtime=0))
    return data


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-isolated",action="store_true")
    print("eight versions and 296 input checks",obj_hash(controls(parser.parse_args().execute_isolated)))
