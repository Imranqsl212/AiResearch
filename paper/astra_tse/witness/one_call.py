"""One operand of a MessagePack buffer comparison in a fresh interpreter."""
import ast
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

ORIGINAL = Path(__file__).resolve().parents[2]/"astra_next"/"runtime_pairs"/"child.py"


def buffered(packer, item, args):
    writer = packer(autoreset=0, **args)
    writer.pack(item)
    with io.BytesIO() as buf:
        buf.write(writer.getbuffer())
        return buf.getvalue()


def main():
    isolate = runpy.run_path(str(ORIGINAL))["isolate"]
    task = json.load(sys.stdin)
    isolate({"core":None})
    if task == {"preflight":True}:
        print('{"ready":true}',flush=True)
        return
    sys.path.insert(0,str(Path.cwd()/"src"))
    file = str(Path("src",task["file"]).resolve())
    choice,probe,route = task["choice"],task["probe"],task["route"]
    par = task["parameter"]
    args = {} if choice is None else {par:ast.literal_eval(task["values"][choice])}
    item = [1,(2,"2",b"2")[probe]]
    seen = []
    identity = False
    def trace(frame,event,arg):
        if (event=="call" and frame.f_code.co_filename==file and
                frame.f_code.co_qualname==task["function"] and par in frame.f_locals):
            value = frame.f_locals[par]
            parent = frame.f_back.f_code
            code = "buffer" if parent is buffered.__code__ else "packb" if parent is packb.__code__ else "other"
            seen.append([code,type(value).__name__,repr(value)])
    with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
        try:
            from msgpack import Packer, packb
            from msgpack.fallback import Packer as PythonPacker
            identity = Packer is PythonPacker
            sys.setprofile(trace)
            if route == "buffer":
                raw = buffered(Packer,item,args)
            elif route == "packb":
                raw = packb(item,**args)
            else:
                raise ValueError("argument path")
            result = ["ok",type(raw).__name__,bytes(raw).hex()]
        except Exception as exc:
            result = ["error",type(exc).__name__]
        finally:
            sys.setprofile(None)
    record = dict(route=route,probe=probe,choice=choice,seen=seen,python_packer=identity,
                  observation=result)
    print(json.dumps([record],sort_keys=True,allow_nan=False),flush=True)


if __name__=="__main__":
    main()
