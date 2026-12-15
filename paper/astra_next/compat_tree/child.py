"""Darwin CPython 3.11 worker for one checkout and one function body."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import traceback


def driver():
    """Load only the existing, local isolation driver before locking down."""
    path = Path(__file__).resolve().parents[1] / "trees" / "child.py"
    spec = importlib.util.spec_from_file_location("tree_child", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(options):
    if sys.platform != "darwin" or sys.version_info[:2] != (3, 11):
        raise RuntimeError("requires macOS CPython 3.11")
    base = driver()
    base.isolate(options)
    monitor = base.Monitor(options)
    capture = io.StringIO()
    status = "ok"
    try:
        with contextlib.redirect_stdout(capture), contextlib.redirect_stderr(capture):
            # pytest itself imports packaging. Set the source roots first.
            sys.path[:0] = [os.path.abspath("src"), os.getcwd()]
            if options["uid"] == "M01":
                import django
                from django.conf import settings
                settings.configure(SECRET_KEY="fixture", USE_I18N=False, INSTALLED_APPS=[])
                django.setup()
            # No host uname access in the sandbox. Use a fixed target for
            # sysconfig's generic platform and Rich's Windows import check.
            if options["uid"] == "M02":
                os.environ["_PYTHON_HOST_PLATFORM"] = "macosx-14.0-arm64"
            if options["uid"] == "M03":
                import platform
                platform.system = lambda: "Darwin"
            import pytest
            if options["original"]:
                base.run_doc(options, monitor)
            code = pytest.main([
                "-q", "--color=no", "--tb=short", "--assert=plain", "-s",
                "-p", "no:cacheprovider", "-c", "pytest-selected.ini", "--noconftest",
                *options["tests"],
            ], plugins=[monitor])
            module = options["path"].removeprefix("src/")[:-3].replace("/", ".")
            if code not in (0, 1) or not monitor.records:
                status = "collection"
            elif os.path.abspath(sys.modules[module].__file__) != monitor.file:
                status = "wrong-module"
    except BaseException:
        traceback.print_exc(file=capture)
        status = "load"
    finally:
        monitor.stop()
    if options["debug"]:
        print(capture.getvalue()[:6000], file=sys.stderr)
    print(json.dumps(dict(status=status, tests=monitor.records), sort_keys=True), flush=True)


if __name__ == "__main__":
    run(json.loads(sys.stdin.buffer.read()))
