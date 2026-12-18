"""Build one source at a time. Tectonic runs in untrusted mode, offline by default."""
from pathlib import Path
import os
import re
import subprocess

from .measures import require


# Fix PDF dates so that identical tools and inputs can reproduce a file byte for byte.
EPOCH = "1797379200"
ERRORS = re.compile(r"Overfull|Missing character|Rerun to get|undefined (?:citations|references)|"
                    r"Font Warning|multiply defined|[Uu]ndefined control sequence|could not represent|"
                    r"unable to generate|Missing font|destination with the same identifier|"
                    r"[Cc]itation .+ undefined|[Rr]eference .+ undefined|multiply-defined labels")


def compile_tex(source, work, bundle=None, fetch=False):
    cache = work.resolve()
    source = source.resolve()
    require(source.parent != cache, "Separate TeX outputs from source")
    cache.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, SOURCE_DATE_EPOCH=EPOCH, TZ="UTC")
    cmd = [os.environ.get("TECTONIC", "tectonic"), "--untrusted", "--keep-logs",
           "--outdir", str(cache)]
    if bundle:
        cmd.extend(["--bundle", str(Path(bundle).resolve())])
        env["TECTONIC_CACHE_DIR"] = str(cache/"texcache")
    if not fetch:
        cmd.append("--only-cached")
    task = subprocess.run([*cmd, source.name], cwd=source.parent, env=env, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, errors="replace", timeout=90)
    notes = task.stdout + "\n" + task.stderr
    (cache/source.with_suffix(".txt").name).write_text(notes, encoding="utf-8")
    if task.returncode:
        raise RuntimeError(notes[-1400:])
    log = (cache/source.with_suffix(".log").name).read_text(errors="replace")
    problems = [line for line in log.splitlines() if ERRORS.search(line)]
    require(not problems, "TeX diagnostics " + str(problems[:12]))
    return (cache/source.with_suffix(".pdf").name).read_bytes()
