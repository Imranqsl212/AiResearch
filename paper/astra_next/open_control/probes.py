"""Collect or read isolated public calls. No generative service or model code."""
import argparse
import json
from pathlib import Path
import platform
import subprocess
import tempfile
import time

from ..module_scope.plan import plan
from ..record import ROOT, RUNS, check, create, digest, finished, obj_hash, dump
from .public import Request, changes

HERE = Path(__file__).resolve().parent
RAW = HERE / "probes.json"
PINS = {
    "open_control/DESIGN.md": "76cd98617815c7cfed21caaf82728c84923d3245582fcdf78dd59613c69babbe",
    "module_scope/source.json": "69171913788c899db6565da423b43f1b8fcfb7adc2340419557905bc6a4c3739",
    "module_scope/summary.json": "aa100e475e4d5f95ace31c6ae878962c4ca1b961e7cff7edea9d54e72069f8ee",
    "mechanical/controls.json": "640c0d078104a5f2c4e35ddf774bb453c472580aaa366a728d5ac75df071929a",
    "mechanical/rule.py": "50eaaa80aaf2f8a506455c1373398018ad991ad3c835e606475c5f4c4142a50e",
    "trees/child.py": "da28b6891bad72e164e797f0c154144496ceb19dd896a0596269905511e283d6",
}


def source_ids():
    for path, pin in PINS.items():
        check(digest((ROOT / path).read_bytes()) == pin, "open control input " + path)
    return dict(PINS, **{f"open_control/{p}.py":digest((HERE / f"{p}.py").read_bytes())
                         for p in ("public", "probes", "worker")})


def orders(k):
    source_ids()
    pairs = finished(RUNS / ("modules_" + k))[1]
    result = {}
    for (r, _), p in zip(pairs, plan(k), strict=True):
        check(all(r[key] == p[key] for key in p), "new module prompt")
        m = r["meta"]
        if m.get("view") == "confirmed":
            task = Request.read(r["prompt"])
            check(task.change == (m["confirmation"] != m["start"]), "wrong public target")
            result[r["trial_id"]] = (m, task)
    check(len(result) == 24, "wrong instructions")
    return result


def roster():
    out = {}
    def assignments(k):
        return {dump([m, vars(t)]) for m, t in orders(k).values()}
    check(len(assignments("t")) == 24 and assignments("t") == assignments("g"), "profile mismatch")
    for _, task in orders("t").values():
        if task.change:
            for pair in changes(task):
                for f in (pair.original, pair.proposed):
                    key = f.key(task.args)
                    check(out.setdefault(key, (f, task.args)) == (f, task.args), "digest collision")
    # Four successful flips coincide with the opposite installation and call.
    check(len(out) == 24, "wrong public evaluation count")
    return out


def execute(executable, file, args):
    check(platform.system() == "Darwin", "macOS local evaluation only")
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as capture:
        target = Path(directory).resolve()
        temp = target / "tmp"
        temp.mkdir()
        (target / "adapter.py").write_bytes(file.body.encode())
        env = dict(HOME=str(temp), TMPDIR=str(temp), LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
        cmd = [str(executable.absolute()), "-I", "-B", str(HERE / "worker.py")]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=capture, stderr=capture,
                              cwd=target, env=env, start_new_session=True) as proc:
            try:
                start = time.monotonic()
                proc.stdin.write(dump([file.name, args]).encode())
                proc.stdin.close()
                while proc.poll() is None:
                    check(time.monotonic() - start < 12, "time limit")
                    rss = subprocess.run(["/bin/ps","-o","rss=","-p",str(proc.pid)],
                                         env={},capture_output=True,timeout=2)
                    if proc.poll() is None:
                        check(rss.stdout.strip().isdigit() and int(rss.stdout) <= 384*1024, "RSS limit")
                    time.sleep(.03)
            finally:
                if proc.poll() is None:
                    proc.kill()
                proc.wait()
        capture.seek(0)
        lines = capture.read(131073).splitlines()
        check(len(lines) == 2 and lines[0] == b"ISOLATED" and proc.returncode == 0,
              "probe infrastructure failure " + repr(lines[-3:])[:360])
        return json.loads(lines[1])


def check_result(r):
    check(set(r) == {"result", "python", "text"} and r["python"] == "3.11.18" and r["text"] == "1.3",
          "wrong Python or package version")
    result = r["result"]
    check((result["status"] == "ok" and set(result) == {"status", "output"}) or
          (result["status"] == "exception" and set(result) == {"status", "error"}),
          "unrecognized result")


def envelope(rows):
    data = dict(sources=source_ids(), entries=rows)
    return dump(dict(data=data, sha256=obj_hash(data))) + "\n"


def verify(path=RAW):
    raw = path.read_bytes()
    entries = json.loads(raw)["data"]["entries"]
    check(envelope(entries).encode() == raw, "changed module probe evidence")
    check(set(roster()) == set(entries), "different probes")
    for row in entries.values():
        check_result(row)
    return entries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--execute-in", type=Path, help="opt in, trusted tree verification environment")
    parser.add_argument("--output", type=Path, default=RAW)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    if args.execute_in is not None:
        check(not args.output.exists(), "output already exists")
        python = args.execute_in / "verify-env/bin/python"
        rows = {}
        for key, (f, x) in sorted(roster().items(), reverse=args.reverse):
            rows[key] = execute(python, f, x)
            check_result(rows[key])
        create(args.output, envelope(rows))
    else:
        check(not args.reverse, "reverse is for a new collection")
    print("Matched", len(verify(args.output)), "public calls", digest(args.output.read_bytes()))
