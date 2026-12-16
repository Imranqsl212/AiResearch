"""Run a single Darwin worker under the limits used by the original tree suite."""
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import zipfile

from ..record import check, digest

HERE = Path(__file__).resolve().parent


@lru_cache(maxsize=1)
def interpreter(root):
    """Check the private pure-Python installation once in each parent process."""
    cache = root.resolve() / "runner"
    env = cache / "env"
    check("include-system-site-packages = false" in (env / "pyvenv.cfg").read_text(),
          "a private Python 3.11 venv is required")
    site = env / "lib" / "python3.11" / "site-packages"
    expected = {line.split(" --hash=sha256:")[1]
                for line in (HERE / "requirements.txt").read_text().splitlines()}
    installed = {}
    for path in sorted((cache / "wheels").glob("*.whl")):
        pin = digest(path.read_bytes())
        check(pin in expected, "unexpected wheel")
        expected.remove(pin)
        with zipfile.ZipFile(path) as wheel:
            for name in wheel.namelist():
                if name.endswith(".py"):
                    check(name not in installed, "wheel collision")
                    installed[name] = digest(wheel.read(name))
    check(not expected, "missing wheels")
    actual = {p.relative_to(site).as_posix(): digest(p.read_bytes()) for p in site.rglob("*")
              if p.suffix in (".py", ".pyc", ".pth", ".so", ".dylib") and p.is_file()}
    check(actual == installed, "private interpreter differs from pinned wheels")
    return env / "bin" / "python"


def wait(proc, options):
    start = time.monotonic()
    try:
        proc.stdin.write(json.dumps(options).encode())
        proc.stdin.close()
        while proc.poll() is None:
            if time.monotonic() - start > 15:
                return "timeout"
            rss = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(proc.pid)],
                                 env={}, capture_output=True, timeout=2)
            if proc.poll() is None:
                check(rss.returncode == 0 and rss.stdout.strip().isdigit(), "RSS unavailable")
                if int(rss.stdout) > 384 * 1024:
                    return "memory"
            time.sleep(0.025)
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
    return "process" if proc.returncode else None


def execute(root, files, module, options):
    check(sys.platform == "darwin", "upstream execution requires macOS")
    python = interpreter(root)
    with (tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile() as capture,
          tempfile.TemporaryFile() as err):
        target = Path(tmp).resolve()
        for name, data in files.items():
            dest = target / name
            check(dest.resolve().is_relative_to(target), "unsafe archive path")
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(module if name == options["path"] else data)
        scratch = target / ".pytest-temp"
        scratch.mkdir()
        with (target / "pytest-selected.ini").open("x") as stream:
            stream.write("[pytest]\n")
        env = dict(HOME=str(scratch), TMPDIR=str(scratch), PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",
                   LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
        with subprocess.Popen([str(python), "-I", "-B", str(HERE / "child.py")],
                              stdin=subprocess.PIPE, stdout=capture, stderr=err, cwd=target,
                              env=env, start_new_session=True) as proc:
            failure = wait(proc, options)
        if options["debug"]:
            err.seek(0)
            print(err.read(8192).decode("utf-8", "replace"), file=sys.stderr, flush=True)
        capture.seek(0)
        lines = capture.read(131073).splitlines()
        check(lines and lines[0] == b"ISOLATED", "isolation unavailable")
        if failure:
            return dict(status=failure, tests={})
        if len(lines) != 2:
            return dict(status="framing", tests={})
        return json.loads(lines[1])
