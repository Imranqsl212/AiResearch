"""Launch a single low-priority interpreter in a fresh temporary directory.

Only the optional macOS replication uses this module. Source bytes come from
the checked tree builder. The driver installs isolation before adding the tree.
"""
import json
import os
from pathlib import Path
import resource
import signal
import subprocess
import sys
import tempfile
import time

from paper.astra_next.record import create, check, dump

DRIVER = Path(__file__).resolve().parent/"one_call.py"


def usage():
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime+r.ru_stime, r.ru_maxrss


def execute_once(src, task):
    check(sys.platform == "darwin" and sys.version_info[:2] == (3, 11),
          "process replay requires macOS and CPython 3.11")
    with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as log:
        root = Path(tmp).resolve()
        for name, content in src.items():
            dest = root/"src"/name
            check(dest.resolve().is_relative_to(root/"src"), "source path")
            dest.parent.mkdir(parents=True, exist_ok=True)
            create(dest, content)
        scratch = root/"scratch"
        scratch.mkdir()
        env = dict(TMPDIR=str(scratch), HOME=str(scratch), LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
        before, _ = usage()
        start = time.monotonic()
        with subprocess.Popen([sys.executable, "-I", "-B", "-S", str(DRIVER)], stdin=subprocess.PIPE,
                stdout=log, stderr=subprocess.PIPE, cwd=root, env=env, start_new_session=True) as proc:
            try:
                proc.stdin.write(dump(task).encode())
                proc.stdin.close()
                while proc.poll() is None:
                    time.sleep(.035)
                    if proc.poll() is not None:
                        break
                    proc.send_signal(signal.SIGSTOP)
                    try:
                        check(time.monotonic()-start < 10, "child time limit")
                        rss = subprocess.run(["/bin/ps", "-p", str(proc.pid), "-o", "rss="],
                                   capture_output=True, env={}, timeout=2).stdout.strip()
                        if proc.poll() is None:
                            check(rss.isdigit() and int(rss) < 128*1024,
                                  "child memory reading unavailable or over limit")
                        time.sleep(.14)
                    finally:
                        if proc.poll() is None:
                            proc.send_signal(signal.SIGCONT)
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
            err = proc.stderr.read(2500)
            check(proc.returncode == 0, "isolated call failed "+err.decode(errors="replace")[-420:])
            log.seek(0)
            lines = log.read(20001).splitlines()
            check(len(lines) == 2 and lines[0] == b"ISOLATED", "isolation or format")
            out = json.loads(lines[1])
        elapsed = time.monotonic()-start
        after, peak = usage()
        seconds = after-before
        check(peak < 128*2**20, "memory cap")
        # Charge the monitoring subprocesses to the budget as well.
        time.sleep(max(.18, 5.5*seconds-elapsed))
        return out, dict(wall=round(elapsed,4), cpu=round(seconds,4), peak_kib=int(peak/1024))


def preflight():
    try:
        os.nice(16)
    except OSError:
        pass
    out, metrics = execute_once({},dict(preflight=True))
    check(out == {"ready":True}, "preflight response")
    print("Empty interpreter, no distribution loaded.", metrics)


if __name__ == "__main__":
    preflight()
