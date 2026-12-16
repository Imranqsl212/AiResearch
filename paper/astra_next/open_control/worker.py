"""One probe on a reviewed reference module or its one-token variant."""
import contextlib
import importlib.metadata
import io
import json
from pathlib import Path
import platform
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "trees"))
from child import isolate
del sys.path[0]


def main():
    isolate(dict(core=None))
    name, args = json.loads(sys.stdin.buffer.read())
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        scope = runpy.run_path("adapter.py")
        if "unidecode" in scope and scope["unidecode"].__name__ != "text_unidecode":
            raise RuntimeError("unexpected transliteration library")
        try:
            result = dict(status="ok", output=scope[name](*args))
        except Exception as ex:
            result = dict(status="exception", error=type(ex).__name__)
    print(json.dumps(dict(result=result, python=platform.python_version(),
                          text=importlib.metadata.version("text-unidecode")), allow_nan=False))


if __name__ == "__main__":
    main()
