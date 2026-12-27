"""Narrow synthetic checks for a CPython 3.11.18 plain-assertion experiment."""
import ast
import dis
import json
import math
from pathlib import Path
from types import CodeType

from cases import DOMAIN, MODULE, PATH, TEST, digest


class Unknown(ValueError):
    """A synthetic record lacks one of the required observations."""


def need(condition, reason):
    if not condition:
        raise Unknown(reason)


def wire(obj):
    return json.dumps(obj, ensure_ascii=True, allow_nan=False, separators=(",",":"), sort_keys=True).encode()


def tagged(x, path=()):
    """Serialize built-in fixture values without collapsing bool/int, signed zero or order."""
    t=type(x)
    if x is None:
        return ["none"]
    if t is int:
        return ["int",str(x)]
    if t is bool or t is str:
        return [t.__name__,x]
    if t is float:
        need(math.isfinite(x), "nonfinite")
        return ["float",x.hex()]
    if t is bytes:
        return ["bytes",x.hex()]
    need(t in (dict,list,tuple) and id(x) not in path and len(path)<32, "unsupported value")
    path=(*path,id(x))
    if t is dict:
        return ["dict",[[tagged(k,path),tagged(v,path)] for k,v in x.items()]]
    return [t.__name__,[tagged(v,path) for v in x]]


def node(data, name):
    matches=[item for item in ast.parse(data).body if isinstance(item,ast.FunctionDef) and item.name==name]
    need(len(matches)==1, "definition")
    return matches[0]


def frozen(test, source):
    """Decode the original decorator independently of the selector's expanded body."""
    need(test["path"]==TEST and test["file_sha256"]==digest(source), "module source")
    fn=node(source,test["name"])
    lines=source.splitlines(keepends=True)
    need(test["line"]==fn.lineno and
         digest(b"".join(lines[fn.lineno-1:fn.end_lineno]))==test["test_sha256"], "definition source")
    assertion=fn.body[-1]
    calls=[c for s in fn.body for c in ast.walk(s) if isinstance(c,ast.Call)]
    need(isinstance(assertion,ast.Assert) and len(calls)==1 and
         calls[0].lineno==test["call_line"] and assertion.lineno==test["assert_line"], "call site")
    if not fn.decorator_list:
        need(test["row"] is None and test["row_sha256"] is None,"standalone")
        return {},calls[0]
    decorator,=fn.decorator_list
    arg_names,rows=decorator.args
    names=[v.strip() for v in ast.literal_eval(arg_names).split(",")]
    idx=test["row"]
    need(type(idx) is int and 0<=idx<len(rows.elts), "row index")
    row=rows.elts[idx]
    need(digest(ast.dump(row).encode())==test["row_sha256"], "row AST")
    values=ast.literal_eval(row)
    if len(names)==1:
        values=[values]
    return dict(zip(names,values,strict=True)),calls[0]


def check_code(function, relative, raw, symbol):
    path=Path(relative).resolve()
    need(path==Path.cwd()/relative and path.read_bytes()==raw, "file identity")
    compiled=compile(raw,str(path),"exec",dont_inherit=True,optimize=0)
    candidates=[c for c in compiled.co_consts if isinstance(c,CodeType) and c.co_name==symbol]
    need(len(candidates)==1 and function.__code__==candidates[0]
         and function.__code__.co_filename==str(path), "compiled identity")


def validate_item(item, record, params, source, implementation, which):
    need(Path(item.path)==Path.cwd()/TEST and item.originalname==record["name"]
         and item.module.__file__==str(Path.cwd()/TEST), "pytest item")
    check_code(item.obj,TEST,source,record["name"])
    need(record["module"]==MODULE and record["symbol"]=="step" and record["implementation"]==PATH
         and record[which+"_sha256"]==digest(implementation),"import mapping")
    target=item.obj.__globals__["step"]
    need(target.__module__==MODULE and target.__globals__["__file__"]==str(Path.cwd()/PATH),
         "import identity")
    check_code(target,PATH,implementation,"step")
    spec=getattr(item,"callspec",None)
    need(set(item.fixturenames)==set(params),"unexpected fixtures")
    if params:
        need(spec is not None and tuple(spec.params)==tuple(params)
             and tuple(spec.indices)==tuple(params)
             and all(type(i) is int and i==record["row"] for i in spec.indices.values()), "item index")
        need(tagged(spec.params)==tagged(params), "collected values")
    else:
        need(spec is None, "unexpected parameters")
    return target


def at_call(frame, call):
    positions=list(frame.f_code.co_positions())
    i=frame.f_lasti//2
    return (0<=i<len(positions) and positions[i]==
            (call.lineno,call.end_lineno,call.col_offset,call.end_col_offset))


class Trace:
    """Observe only the generated function and its test, during pytest's call phase."""
    def __init__(self, item, target, record, params, call):
        self.test_code=item.obj.__code__
        self.code=target.__code__
        self.record,self.params,self.call=record,params,call
        self.test_entries=self.hits=0
        self.returned=self.asserted=False
        self.error=self.escaped=self.observation=None
        self.entry=self.caller=self.last_exception=None

    def __call__(self, frame, event, arg):
        if frame.f_code is not self.code and frame.f_code is not self.test_code:
            return None
        # Keep counting after a rejected entry. Missing proof does not mean
        # the target never ran.
        if event=="call" and frame.f_code is self.code:
            self.hits+=1
        if self.error is None:
            try:
                self.capture(frame,event,arg)
            except (Unknown,KeyError,TypeError,ValueError) as exc:
                self.error=str(exc)
        return self

    def capture(self, frame, event, arg):
        if frame.f_code is self.test_code:
            if event=="call":
                self.test_entries+=1
                self.caller=frame
                need(tagged(frame.f_locals)==tagged(self.params),"entry values")
            elif event=="exception" and arg[0] is AssertionError:
                self.asserted=(frame.f_lineno==self.record["assert_line"]
                               and dis.opname[frame.f_code.co_code[frame.f_lasti]]=="RAISE_VARARGS")
            return
        need(frame.f_code is self.code,"foreign code")
        if event=="call":
            need(self.hits==1 and frame.f_back is self.caller and at_call(self.caller,self.call),"entry site")
            self.entry=frame.f_locals["x"]
            self.before=tagged(self.entry)
        elif event=="exception":
            self.last_exception=arg[1]
        elif event=="return":
            self.returned=dis.opname[frame.f_code.co_code[frame.f_lasti]]=="RETURN_VALUE"
            if self.returned:
                value=["return",tagged(arg)]
            else:
                self.escaped=exc=self.last_exception
                need(exc is not None, "unresolved termination")
                value=["exception",type(exc).__module__,type(exc).__qualname__,tagged(exc.args)]
            self.observation=dict(domain=DOMAIN, result=value, argument_after=tagged(self.entry))

    def verdict(self, verdict, error):
        need(not self.error, self.error)
        need(self.hits==self.test_entries==1 and self.observation is not None, "execution coverage")
        if self.returned and verdict=="passed" and error is None:
            return "pass"
        if self.returned and self.asserted and verdict=="failed" and type(error) is AssertionError:
            return "assertion"
        if not self.returned and verdict=="failed" and error is self.escaped:
            if type(error) in (MemoryError,TimeoutError):
                return "resource"
            # Only explicitly authored target exceptions can be attributed in this laboratory.
            if type(error) in (AssertionError,ValueError):
                return "exception"
        raise Unknown("comparison or unrelated failure")
