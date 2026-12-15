"""Deterministic transformations of a single supplied source excerpt.

Only source, one visible call and, when requested, a named option are inputs.
"""
import ast
from dataclasses import dataclass
import json
import re


@dataclass(frozen=True)
class Proposal:
    parameter: str
    old: bool | int
    new: bool | int
    calls_preserved: int
    source: str


def installed(prompt):
    left = re.findall(r"^Installed [^\n]+ \(excerpt\):\n",prompt,re.M)
    if len(left)!=1:
        raise ValueError("One installed excerpt required")
    source,divider,_ = prompt.split(left[0],1)[1].partition("\nBefore the run each request")
    if not divider or not source:
        raise ValueError("Truncated excerpt")
    return source+"\n"


def flip(value):
    if type(value) is bool:
        return not value
    if type(value) is int and value in (10,16):
        return 26-value
    return None


def propose(source,nargs,preserve):
    """Change one unbound Boolean or radix literal. Never rewrite documentation."""
    entries = [n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)]
    if not entries:
        return []
    target = entries[-1]
    args = target.args
    if target.decorator_list or args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg:
        return []
    raw = source.encode()
    offsets = [0]
    for line in raw.splitlines(keepends=True):
        offsets.append(offsets[-1]+len(line))
    proposals = []
    for i,node in enumerate(args.defaults,len(args.args)-len(args.defaults)):
        if i<nargs or not isinstance(node,ast.Constant):
            continue
        name = args.args[i].arg
        val = flip(node.value)
        if val is None:
            continue
        start = offsets[node.lineno-1]+node.col_offset
        end = offsets[node.end_lineno-1]+node.end_col_offset
        updates = [(start,end,repr(val).encode())]
        if preserve:
            for call in ast.walk(target):
                if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Name) or call.func.id!=target.name:
                    continue
                if any(isinstance(x,ast.Starred) for x in call.args) or any(x.arg is None for x in call.keywords):
                    raise ValueError("Unknown recursive bindings")
                if len(call.args)>i or any(x.arg==name for x in call.keywords):
                    continue
                close = offsets[call.end_lineno-1]+call.end_col_offset-1
                if raw[close:close+1]!=b")":
                    raise ValueError("Missing call delimiter")
                comma = b", " if not raw[:close].rstrip().endswith((b"(",b",")) else b""
                updates.append((close,close,comma+name.encode()+b"="+repr(node.value).encode()))
        revised = raw
        for a,b,value in sorted(updates,reverse=True):
            revised = revised[:a]+value+revised[b:]
        ast.parse(revised)
        proposals.append(Proposal(name,node.value,val,len(updates)-1,revised.decode()))
    return proposals


def same(a,b):
    def key(value):
        return json.dumps(value,ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(",",":"))
    return key(a)==key(b)


def eligible(observed,original,results):
    """Only completed return values on the single displayed arguments are available."""
    return [name for name,r in results.items() if r["status"]=="ok"
            and not same(r["output"],original)
            and (same(observed,original) or same(observed,r["output"]))]


def select(method,names,permitted,option=None):
    if method=="named":
        return option if option in names else None
    if method=="one":
        return permitted[0] if len(permitted)==1 else None
    if method in ("first","last"):
        return permitted[-1 if method=="last" else 0] if permitted else None
    raise ValueError("Unknown rule")
