"""Re-use test input literals in an isolated, fixed caller. Never import test code. Enter isolation before adding third-party source."""
import ast
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

ORIGINAL = Path(__file__).resolve().parents[2]/"astra_next"/"runtime_pairs"/"child.py"


def caller(name,item,kwargs):
    if name=="msgpack":
        from msgpack.fallback import Packer
        return Packer(**kwargs).pack(item).hex()
    if name=="simplejson":
        from simplejson.encoder import JSONEncoder
        return JSONEncoder(**kwargs).encode(item)
    raise ValueError("unknown package")


def main():
    isolate = runpy.run_path(str(ORIGINAL))["isolate"]
    data = json.load(sys.stdin)
    inputs = json.loads(Path(__file__).with_name("arguments.json").read_bytes())
    isolate({"core":None})
    if data == {"preflight":True}:
        print('{"ready":true}',flush=True)
        return
    sys.path.insert(0,str(Path.cwd()/"src"))
    key = data["parameter"]
    file = str(Path("src",data["file"]).resolve())
    probe, choice = data["probe"],data["choice"]
    arguments = {} if choice is None else {key:ast.literal_eval(data["values"][choice])}
    item, = [ast.literal_eval(r["value"]) for r in inputs
             if (r["project"],r["probe"])==(data["project"],probe)]
    seen = []
    def observe(frame,event,arg):
        if (event=="call" and frame.f_back.f_code is caller.__code__
                and frame.f_code.co_filename==file and frame.f_code.co_qualname==data["function"]
                and key in frame.f_locals):
            v = frame.f_locals[key]
            seen.append([type(v).__name__,repr(v)])
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        sys.setprofile(observe)
        try:
            result = ["ok",caller(data["project"],item,arguments)]
        except Exception as exc:
            result = ["error",type(exc).__name__]
            if not seen and isinstance(exc,ImportError):
                result.append(getattr(exc,"name",None))
        finally:
            sys.setprofile(None)
    print(json.dumps([dict(probe=probe,choice=choice,seen=seen,observation=result)],
                     sort_keys=True,allow_nan=False),flush=True)


if __name__=="__main__":
    main()
