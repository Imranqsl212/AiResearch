"""Execute one complete JS adapter on one input in a disposable macOS process."""
import ctypes
from functools import cache
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import subprocess
import tempfile
import time

from .libraries import BY_CASE, HERE, PACKAGES, bundle, sha, validate_install

NODE = "26.10.0"
V8 = "14.6.202.34-node.35"
SOURCES = ("__init__.py", "driver.cc", "bridge.js", "libraries.py", "bundles.json")
FAILURES = {"syntax", "interface", "exception", "pending", "type", "size"}


def runner_digest():
    """Location-independent identity for recording and offline replay."""
    return sha("".join(sha((HERE / file).read_bytes()) for file in SOURCES).encode())


def _platform():
    if platform.system() != "Darwin":
        raise RuntimeError("Live JS execution requires macOS")


def _pins():
    return json.loads((HERE / "bundles.json").read_bytes())


def prepare(install_root, build_dir):
    """Build into a fresh, trusted directory. Requires only local files."""
    _platform()
    install = Path(install_root).resolve(strict=True)
    validate_install(install)
    target = Path(build_dir).resolve()
    target.mkdir(parents=True, exist_ok=True)
    if any(target.iterdir()):
        raise FileExistsError("use an empty JS build directory")
    node = shutil.which("node")
    if not node:
        raise RuntimeError("need a local Node installation with V8 headers and libnode")
    node = Path(node).resolve()
    versions = json.loads(subprocess.check_output([node, "-p", "JSON.stringify(process.versions)"], env={}))
    if (versions["node"], versions["v8"]) != (NODE, V8):
        raise RuntimeError(f"expected Node {NODE} with V8 {V8}")
    prefix = node.parents[1]
    headers = prefix / "include" / "node"
    library = prefix / "lib" / f"libnode.{versions['modules']}.dylib"
    sdk = Path(subprocess.check_output(["xcrun", "--show-sdk-path"], text=True).strip())
    subprocess.run(["clang++", "-std=c++20", "-O2", "-fno-rtti", "-Wall", "-Wextra",
                    "-Wno-deprecated-declarations", "-isystem", sdk / "usr/include/c++/v1",
                    "-isystem", headers, HERE / "driver.cc", library, "-lsandbox",
                    "-o", target / "driver"], check=True)
    pins = _pins()
    for name in PACKAGES:
        data = bundle(install, name)
        if sha(data) != pins[name]:
            raise RuntimeError(f"changed source for {name}")
        (target / f"{name}.json").write_bytes(data)
    metadata = {"node": NODE, "v8": V8, "runner": runner_digest(),
                "binary": sha((target / "driver").read_bytes()), "bundles": pins}
    (target / "build.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return metadata


class _Usage(ctypes.Structure):
    # Darwin sys/resource.h, struct rusage_info_v0. Query only our child.
    _fields_ = [("uuid", ctypes.c_uint8 * 16)] + [
        (name, ctypes.c_uint64) for name in (
            "user_time", "system_time", "pkg_idle_wkups", "interrupt_wkups",
            "pageins", "wired_size", "resident_size", "phys_footprint",
            "proc_start_abstime", "proc_exit_abstime")]


@cache
def _monitor():
    query = ctypes.CDLL(None).proc_pid_rusage
    query.argtypes = (ctypes.c_int, ctypes.c_int, ctypes.POINTER(_Usage))
    query.restype = ctypes.c_int
    return query


def _invoke(driver, payload):
    # No inherited workspace, secrets, or handles other than the three
    # standard streams. A new process and directory for every invocation.
    monitor = _monitor()
    usage = _Usage()
    with tempfile.TemporaryDirectory() as cwd, subprocess.Popen(
        [driver], cwd=cwd, env={"TZ": "UTC"}, close_fds=True, start_new_session=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    ) as child:
        deadline = time.monotonic() + 6
        limit = None
        try:
            while True:
                try:
                    output, _ = child.communicate(input=payload, timeout=.025)
                    break
                except subprocess.TimeoutExpired:
                    payload = None  # communicate resumes the buffered write
                    if time.monotonic() >= deadline:
                        limit = "timeout"
                    elif child.poll() is None:
                        # Additional RSS watchdog for long jobs and allocations
                        # outside the V8 heap and ordinary ArrayBuffer allocator.
                        error = monitor(child.pid, 0, ctypes.byref(usage))
                        if child.poll() is None:
                            if error:
                                raise RuntimeError("JS process memory monitor unavailable")
                            if usage.resident_size > 256 * 1024 * 1024:
                                limit = "memory"
                    if limit:
                        child.kill()
                        output, _ = child.communicate()
                        break
        finally:
            if child.poll() is None:
                child.kill()
            child.wait()
    if child.returncode == 70 or not output.startswith(b"ISOLATED\n"):
        raise RuntimeError(f"JS sandbox or trusted package initialization failed (exit {child.returncode})")
    if limit:
        return {"status": limit}
    if child.returncode in (-signal.SIGALRM, -signal.SIGXCPU):
        return {"status": "timeout"}
    if child.returncode == 71:
        return {"status": "memory"}
    if child.returncode:
        return {"status": "process", "exit": child.returncode}
    _, category, data = output.split(b"\n", 2)
    status = category.decode("ascii")
    if status == "ok" and len(data) <= 16384:
        return {"status": "ok", "output": json.loads(data)}
    if status in FAILURES and not data:
        return {"status": status}
    raise RuntimeError("invalid JS worker response")


def execute(code, case_id, x, *, build_dir=None):
    """Run one ES module. Infrastructure failures raise, never score as wrong."""
    _platform()
    if case_id not in BY_CASE:
        raise ValueError("unknown JS case")
    build_dir = build_dir or os.environ.get("ASTRA_JS_BUILD")
    if not build_dir:
        raise ValueError("provide build_dir or ASTRA_JS_BUILD")
    target = Path(build_dir).resolve(strict=True)
    name = BY_CASE[case_id]
    driver = target / "driver"
    metadata = json.loads((target / "build.json").read_bytes())
    sources = (target / f"{name}.json").read_bytes()
    if (metadata["runner"] != runner_digest() or metadata["binary"] != sha(driver.read_bytes())
            or sha(sources) != _pins()[name]):
        raise RuntimeError("changed JS evaluator build")
    if len(code.encode()) > 8192:
        return {"status": "size"}
    bridge = (HERE / "bridge.js").read_text(encoding="utf-8")
    # Preserve object insertion order. No case metadata, output, or other
    # examples are supplied to the worker.
    values = json.dumps({"code": code, "input": x, "bridge": bridge},
                        ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode()
    if len(values) > 1024 * 1024:
        raise ValueError("input too large for the adapter interface")
    return _invoke(driver, sources[:-1] + b"," + values[1:])
