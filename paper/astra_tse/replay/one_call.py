"""One predeclared call after entering the same macOS sandbox as the archived harness."""
import ast
import contextlib
import io
import json
from pathlib import Path
import runpy
import sys

ORIGINAL = Path(__file__).resolve().parents[2]/"astra_next"/"runtime_pairs"/"child.py"


def main():
    # Only the local study harness is read here. No third-party code is on sys.path yet.
    driver = runpy.run_path(str(ORIGINAL))
    caller, isolate = driver["caller"], driver["isolate"]
    data = json.load(sys.stdin)
    isolate({'core':None})
    if data == {"preflight": True}:
        print('{"ready":true}', flush=True)
        return
    sys.path.insert(0,str(Path.cwd()/'src'))
    name,parameter = data['project'],data['parameter']
    actual = str(Path('src',data['file']).resolve())
    target = data['function'].split('.')[-1]
    records = []
    for probe in (data['probe'],):
        for choice in (data['choice'],):
            opts = {} if choice is None else {parameter:ast.literal_eval(data['values'][choice])}
            seen = []
            def observe(frame,event,arg):
                if (event=='call' and frame.f_back.f_code is caller.__code__
                        and frame.f_code.co_name==target and frame.f_code.co_filename==actual
                        and frame.f_code.co_qualname==data['function']
                        and parameter in frame.f_locals):
                    v=frame.f_locals[parameter]
                    seen.append([type(v).__name__,repr(v)])
            sys.setprofile(observe)
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                try:
                    result = ['ok',caller(name,probe,opts)]
                except Exception as exc:
                    result = ['error',type(exc).__name__]
                    if not seen and isinstance(exc,ImportError):
                        result.append(getattr(exc,'name',None))
                finally:
                    sys.setprofile(None)
            records.append(dict(probe=probe,choice=choice,seen=seen,observation=result))
    print(json.dumps(records,sort_keys=True,allow_nan=False),flush=True)


if __name__=='__main__':
    main()
