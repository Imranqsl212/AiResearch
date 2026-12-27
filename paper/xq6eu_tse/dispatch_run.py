"""Optional local execution of recorded choices. Never execute text from a reply.

Only the two fixed client files, the explicit file and the 36 pinned wheels may
supply application code. The ordinary offline verifier never launches this job.
"""
from __future__ import annotations

import argparse
import ast
import contextlib
import copy
import io
import json
import os
from pathlib import Path
import platform
import re
import resource
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import ARMS, ATTEMPTS, PROFILES, clients, sources
from records import (HERE, PANEL, PIDS, ROOT, SRC, Source, decode, file_hash, pin, require, sha, wire)
from reexecute import utc, wheels
from streams import read_all


PLAN = HERE / "DECISION_REPLAY_PLAN.md"
COLLECTOR = HERE / "dispatch_run.py"
DRIVER = ROOT / SRC / "isolated.py"
CORE = "99ca56fc1573557a999b8c4745eb861f2a080d99b62bc4b3b1bb6a6e4392428f"
EVIDENCE = HERE / "evidence/dispatch.jsonl"
ENV = dict(LANG="C", LC_ALL="C", TZ="UTC", PATH="/usr/bin:/bin")


def freeze(value):
    """Retain list/tuple and text subclass identity while values are still live."""
    if isinstance(value, dict):
        return ["dict", [[freeze(k), freeze(v)] for k, v in value.items()]]
    name = type(value).__name__
    if isinstance(value, (list, tuple)):
        return [name, [freeze(v) for v in value]]
    require(type(value) in (str, int, bool, float, type(None)) or
            isinstance(value, str) and name == "FigletString", "unrecognized scalar")
    return [name, value]


def digest(obj):
    return sha(json.dumps(freeze(obj), ensure_ascii=True, separators=(",", ":"),
                          allow_nan=False).encode("ascii"))


def qualified(value):
    return type(value).__module__ + "." + type(value).__qualname__


def observe(fn, argument, kwargs):
    x = copy.deepcopy(argument)
    before = digest(x)
    try:
        result = fn(x, **kwargs)
    except Exception as error:
        observed = ["raises", type(error).__name__, qualified(error)]
    else:
        observed = ["value", digest(result), qualified(result)]
    return [*observed, before != digest(x)]


def prepare_pinyin(archive):
    """Provide only pinned package files by path, prior to loading external code."""
    root = Path("data").resolve()
    root.mkdir()
    with ZipFile(archive) as z:
        require(sum(e.file_size for e in z.infolist()) <= 5_000_000, "wheel expansion")
        for path in z.namelist():
            if not path.startswith("pypinyin/") or path.endswith("/"):
                continue
            require(".." not in Path(path).parts and "\\" not in path, "data path")
            dest = root / path
            dest.parent.mkdir(exist_ok=True, parents=True)
            with dest.open("xb") as f:
                f.write(z.read(path))
    return root


def child(job):
    require(sys.platform == "darwin" and sys.version_info[:2] == (3, 11) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode, "isolated CPython 3.11 required")
    require(file_hash(DRIVER) == CORE == job["driver"], "sandbox driver")
    require(file_hash(COLLECTOR) == job["collector"], "collector drift")
    paths = [Path(k).resolve(strict=True) for k, h in job["wheels"]]
    for p, (_, h) in zip(paths, job["wheels"], strict=True):
        require(h == file_hash(p), "package changed")
    pid = job["pid"]
    if pid == "P01":
        platform.system = lambda: "Darwin"
    if pid == "P23":
        p, = paths
        paths = [prepare_pinyin(p)]
    isolate = runpy.run_path(str(DRIVER))["isolate"]
    flag = isolate(paths)
    require(flag == "read-only-v1", "confinement")
    for k, h in job["sources"].items():
        require(file_hash(Path(k)) == h, "source changed")
    split = decode(Path("split.json").read_bytes())
    inputs = [split["calibration"], split["check"], *split["withheld"]]
    require(len(inputs) == 10, "split length")
    observed = []
    codes = {}

    def call(f, arg, override=None):
        kw = {} if override is None else {job["setting"]: job["options"][override]}
        token = observe(f, arg, kw)
        key = tuple(token)
        if key not in codes:
            codes[key] = len(observed)
            observed.append(token)
        return codes[key]

    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        left, right, reference = [runpy.run_path(name + ".py")["run"]
                                  for name in ("client0", "client1", "explicit")]
        files = (left, right)
        module = sys.modules[job["module"]]
        origin = Path(module.__file__).relative_to(paths[0]).as_posix()
        require(origin.endswith(".py"), "wheel import")
        refs = [[call(reference, x, option) for x in inputs] for option in (0, 1)]
        override = [[call(files[i], x, 1-i) for x in inputs] for i in (0, 1)]
        calls = []
        for sequence, file in job["selections"]:
            require(type(file) is int and file in (0, 1), "file index")
            calls.append([sequence, file, [call(files[file], x) for x in inputs[1:]]])
    reply = dict(pid=pid, target=origin, interpreter=sys.version.split()[0], isolation=flag,
                 observed=observed, reference=refs, override=override, decisions=calls,
                 cpu_ms=round(time.process_time()*1000),
                 peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)
    sys.stdout.buffer.write(wire(reply))


def assignment(d):
    require(d.state == "valid" and d.task.arm in ARMS and d.raw is not None, "unavailable decision")
    letter = decode(d.raw)
    require(letter in ("A", "B"), "letter")
    choice = ("BA" if d.task.flip else "AB").index(letter)
    require(choice == d.choice, "assignment")
    return [d.index, choice]


def batches(client, profile, bank):
    stream = sorted((d for t, d in bank["main", profile].items()
                     if t.pid == client.pid and t.arm in ARMS), key=lambda d: d.index)
    require(len(stream) == len({d.index for d in stream}) == (28 if client.ambiguous else 56), "roster")
    limit = 6 if client.pid == "P15" else 56
    for start in range(0, len(stream), limit):
        yield stream[start:start+limit]


def provenance(src, c, profile, block, support):
    targets = [c.name, *support]
    wheels_ = {w["package"]: w["sha256"] for w in src.obj(SRC+"packages.json")}
    link = [[d.task.uid(), d.prompt, d.request, d.raw, *assignment(d)] for d in block]
    return dict(pid=c.pid, profile=profile, first=block[0].index if block else None, n=len(block),
                link=sha(wire([c.pid, profile, c.source_hashes, link])),
                sources=c.source_hashes, panel=src.digests[PANEL],
                wheels={name: wheels_[name] for name in targets}, plan=file_hash(PLAN),
                collector=file_hash(COLLECTOR), driver=src.digests[SRC+"isolated.py"])


def invoke(work, program, data, *args):
    return subprocess.run([sys.executable, "-ISB", str(program), *args], cwd=work, env=ENV,
                          input=wire(data), capture_output=True, timeout=20)


def classify(error):
    """Never export absolute paths or messages from a child traceback."""
    lines = error.decode("utf8", "replace").strip().splitlines()
    result = {"exception": "none", "location": None}
    if lines:
        name = lines[-1].split(":", 1)[0]
        result["exception"] = name if name.isidentifier() else "unknown"
        frames = [re.match(r'  File "([^"]+)", line (\d+), in (.+)$', row) for row in lines]
        for frame in reversed(frames):
            if frame:
                origin, number, func = frame.groups()
                base = Path(origin).name
                if re.fullmatch(r"[a-zA-Z0-9_]+\.py|<frozen codecs>", base) and func.isidentifier():
                    result["location"] = [base, int(number), func]
                break
    return result


def measure(work, rec, c, block, paths):
    for name, content in sources(c.spec).items():
        pin(content.encode(), rec["sources"][name], name)
        (work / name).write_bytes(content.encode())
    args = dict(pid=c.pid, options=c.spec["options"], wheels=list(paths.values()))
    if rec["profile"] == "core":
        require(c.pid in ATTEMPTS and not block, "initial attempt")
        proc = invoke(work, DRIVER, dict(args, exceptions=c.spec["exceptions"], order=[0, 1]))
        rec.update(exit=proc.returncode, **classify(proc.stderr))
        if proc.returncode == 0:
            report = decode(proc.stdout)
            rec["reached_output"] = sha(wire(report["calls"]))
        return
    node = ast.parse(c.spec["imports"]).body[0]
    top = node.module if isinstance(node, ast.ImportFrom) else node.names[0].name
    job = dict(args, module=top.split(".")[0], sources=c.source_hashes, driver=rec["driver"],
               collector=rec["collector"], setting=c.spec["setting"],
               wheels=[[path, rec["wheels"][k]] for k, path in paths.items()],
               selections=[assignment(d) for d in block])
    proc = invoke(work, COLLECTOR, job, "--child")
    rec.update(exit=proc.returncode)
    if proc.returncode:
        rec.update(classify(proc.stderr))
        return
    require(len(proc.stdout) <= 2**20, "result size")
    result = decode(proc.stdout)
    require(result["isolation"] == "read-only-v1" and result["pid"] == c.pid, "process identity")
    rec["report"] = result
    require(result["peak_kib"] < 120*1024, "process peak")


def collect(out, cache):
    from application_replay import include
    require(sys.platform == "darwin" and sys.version_info[:2] == (3, 11) and sys.flags.no_site and
            sys.flags.isolated and sys.dont_write_bytecode and not out.exists(), "macOS, -ISB, new output")
    os.environ["PATH"] = "/usr/bin:/bin"
    with Source() as src, TemporaryDirectory(prefix="xq6eu-direct-") as w:
        include(src, ("run_clients.py", "panel.py", "compat.py", "isolated.py", "resources.py",
                      "packages.json", "../github_sample/maccontrol.py"))
        require(src.digests[SRC+"isolated.py"] == CORE, "original isolation")
        panel = clients(src)
        bank = read_all(src, panel)[0]
        sys.path.insert(0, str(ROOT))
        from paper.caller_study.revision.intent import resources, run_clients
        run_clients.verify()
        root = Path(w)
        run_clients.child(root, dict(pid="preflight", wheels=[]))
        resources.ready(root, "direct-artifacts", heavy=True)
        catalog = wheels(src, root / "wheels", cache)
        paths = {k: run_clients.wheel(root / "wheels", item) for k, item in catalog.items()}
        supports = {r["project"]: r["support"].split() for r in src.csv("Statistics/Panel/reuse.csv")}
        print("Checked 36 pinned wheels and driver confinement.", flush=True)
        jobs = [(p, "core", []) for p in ATTEMPTS]
        for pid in PIDS:
            for profile in PROFILES:
                jobs.extend((pid, profile, group) for group in batches(panel[pid], profile, bank))
        require(sum(len(group) for _, _, group in jobs) == 4788, "decision count")
        with out.open("xb") as stream:
            for number, (pid, profile, block) in enumerate(jobs, 1):
                c = panel[pid]
                rec = provenance(src, c, profile, block, supports[pid])
                selected = {k: paths[k] for k in (c.name, *run_clients.DEPS.get(pid, ()))}
                require(selected.keys() == rec["wheels"].keys(), "dependency mismatch")
                with TemporaryDirectory(dir=root) as tmp, resources.slot(root):
                    resources.ready(root, f"{pid}-{profile}-{rec['first']}")
                    rec["started"] = utc()
                    try:
                        measure(Path(tmp), rec, c, block, selected)
                    except (ValueError, OSError, subprocess.SubprocessError) as exc:
                        rec.update(issue=type(exc).__name__)
                        raise
                    finally:
                        rec["ended"] = utc()
                        health = decode((root / "health.jsonl").read_bytes().splitlines()[-1])
                        rec["before"] = {k: health[k] for k in ("free_mib", "mem_pct", "pressure", "cpu")}
                        stream.write(wire(rec)+b"\n")
                        stream.flush()
                        os.fsync(stream.fileno())
                        print(number, pid, profile, rec["n"], rec.get("exit"), rec.get("exception"),
                              rec.get("location"), rec.get("report", {}).get("cpu_ms"), flush=True)
        require(all(decode(row)["profile"] == "core" or "report" in decode(row)
                    for row in out.read_bytes().splitlines()), "incomplete direct replay")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--measure", type=Path)
    group.add_argument("--child", action="store_true", help=argparse.SUPPRESS)
    cli.add_argument("--wheel-dir", type=Path, help="local cache of the 36 pinned wheel files")
    args = cli.parse_args()
    if args.child:
        child(decode(sys.stdin.buffer.read()))
    else:
        collect(args.measure, args.wheel_dir)
