"""Run two identified clients plus the incumbent tests in one isolated package interpreter."""
import contextlib
from copy import deepcopy
import importlib
import io
import inspect
import json
import os
from pathlib import Path
import sys
import traceback

# Load only the trusted harness and binding function before entering the same
# local sandbox as the full-package study. No project directory is on this path.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"trees"))
import child as tests
sys.path[0] = str(Path(__file__).resolve().parent)
from bind import prepare
del sys.path[0]


def clients(options,plan):
    modname = options["path"].removeprefix("src/").removesuffix(".py").removesuffix("/__init__").replace("/",".")
    mod = importlib.import_module(modname)
    if os.path.abspath(mod.__file__)!=os.path.abspath(options["path"]):
        raise RuntimeError("wrong package")
    fn = getattr(mod,options["entry"])
    option = plan["option"]
    call = prepare(fn,option["name"],option["values"],plan["policy"])
    reverse = plan["order"]

    def issue(request):
        out = [None,None]
        for client in ((1,0) if reverse else (0,1)):
            args,kwargs = request(client)
            try:
                value,added = call(client,*deepcopy((args,kwargs)))
                out[client] = dict(status="ok",output=value,added=added)
            except Exception as exc:
                out[client] = dict(status="error",error=type(exc).__name__)
        return out

    requests = list(plan["calls"].items())
    if reverse:
        requests.reverse()
    pairs = {k:issue(lambda client:(args,kwargs)) for k,(args,kwargs) in requests}
    extra = {}
    for tag,(args,kwargs) in plan["stress"].items():
        if plan["uid"]=="U08":
            args = [tuple(args[0])]
        if kwargs.get("key")=="str.lower":
            kwargs = {"key":str.lower}
        extra[tag] = issue(lambda client:(args,kwargs))

    # Supply the option positionally, filling any intervening defaults.
    positional = list(plan["first"])
    params = list(inspect.signature(fn).parameters.values())
    slot = next(i for i,p in enumerate(params) if p.name==option["name"])
    positional.extend(p.default for p in params[len(positional):slot])
    for i,value in enumerate(option["values"]):
        extra[f"position{i}"] = issue(lambda client:(positional+[value],{}))

    if plan["uid"] in ("U04","U10"):
        for forward in (False,True):
            def make(client):
                def inner(xs):
                    return call(client,[xs],{})[0] if forward else fn(xs)
                if plan["uid"]=="U04":
                    return [[2,1]],dict(key=lambda n:inner([0]*n))
                return [[0,1]],dict(key=lambda n:str(inner([0,n,0])))
            extra["forward" if forward else "outer"] = issue(make)
    return pairs,extra


def execute(options):
    tests.isolate(options)
    plan = options.pop("tests")
    options["tests"] = plan["nodes"]
    monitor = tests.Monitor(options)
    capture = io.StringIO()
    pairs,extra,outcome = {},{},"ok"
    try:
        with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(capture):
            import pytest
            sys.path[:0] = [os.path.abspath("src"),os.getcwd()]
            if not plan["order"]:
                pairs,extra = clients(options,plan)
            if options["tests"]:
                ret = pytest.main(["-q","--color=no","--tb=short","--assert=plain","-s",
                    "-p","no:cacheprovider","-c","pytest-selected.ini",*options["tests"]],plugins=[monitor])
            else:
                ret = tests.run_doc(options,monitor)
            if ret not in (0,1) or not monitor.records:
                outcome = "collection"
            if plan["order"]:
                pairs,extra = clients(options,plan)
    except BaseException:
        traceback.print_exc(file=capture)
        outcome = "load"
    finally:
        monitor.stop()
    if outcome!="ok":
        print(capture.getvalue()[-1800:],file=sys.stderr)
    print(json.dumps(dict(status=outcome, tests=monitor.records, pairs=pairs, stress=extra),
                     ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(",",":")),flush=True)


if __name__=="__main__":
    execute(json.loads(sys.stdin.buffer.read()))
