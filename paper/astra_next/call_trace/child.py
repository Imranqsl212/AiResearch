"""Start the original sandbox before any project import. Observe pinned references only."""
import builtins
import dis
import functools
import inspect
import json
import os
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"trees"))
import child as tests
sys.path[0] = str(Path(__file__).resolve().parent)
from fingerprints import enter, fingerprint, leave
del sys.path[0]


class Calls(tests.Monitor):
    def __init__(self,options):
        super().__init__(options)
        self.wrapped = options["tests"]["wrapper"]
        options["tests"] = options["tests"]["selectors"]
        self.stack = {}
        if self.wrapped:
            builtins._astra_trace_call = self.attach

    def attach(self,fn):
        sig = inspect.signature(fn)
        @functools.wraps(fn)
        def instrumented(*args,**kwargs):
            if self.active is None:
                return fn(*args,**kwargs)
            binding = sig.bind(*args,**kwargs)
            binding.apply_defaults()
            row = enter(list(binding.arguments.values()))
            h,opaque = fingerprint([list(args),kwargs])
            row.update(call=h,call_opaque=opaque)
            self.records[self.active].setdefault("visits",[]).append(row)
            try:
                result = fn(*args,**kwargs)
            except BaseException as exc:
                row.update(end="raise",raised=type(exc).__qualname__)
                raise
            leave(row,result)
            return result
        return instrumented

    def observe(self,frame,event,arg):
        super().observe(frame,event,arg)
        if self.wrapped or self.active is None or event not in ("call","return"):
            return
        code = frame.f_code
        if code.co_name!=self.name or os.path.abspath(code.co_filename)!=self.file:
            return
        if event=="call":
            # All ten signatures contain only positional-or-keyword parameters.
            names = code.co_varnames[:code.co_argcount]
            row = enter([frame.f_locals[k] for k in names])
            self.records[self.active].setdefault("visits",[]).append(row)
            self.stack[id(frame)] = row
        else:
            row = self.stack.pop(id(frame))
            op = dis.opname[code.co_code[frame.f_lasti]]
            if op in ("RETURN_VALUE","RETURN_CONST"):
                leave(row,arg)
            else:
                row.update(end="raise")

    def stop(self):
        super().stop()
        if self.stack:
            raise ValueError("unfinished call")


if __name__=="__main__":
    tests.Monitor = Calls
    tests.embedded(json.loads(sys.stdin.buffer.read()))
