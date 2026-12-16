"""Enumerate interventions from installed files. No labels or execution records used."""
import ast
from dataclasses import dataclass

from ..record import check, digest, obj_hash
from ..mechanical.rule import propose
from .material import TASKS
from .oracle import load, RELEASES, records

OPTION = "from rapidfuzz.utils_py import default_process\n"


@dataclass
class Variant:
    key: str
    affected: tuple
    code: bytes
    client: str = ""

    def identity(self):
        return dict(key=self.key, affected=list(self.affected), source=digest(self.code),
                    client=self.client)


def lines(source, spec):
    name = spec["callable"].split(".")[-1]
    t, = [f for f in ast.parse(source).body if isinstance(f,ast.FunctionDef) and f.name==name]
    check(not t.decorator_list, "unexpected decorator")
    rows = source.splitlines(keepends=True)
    return (t,b"".join(rows[:t.lineno-1]),b"".join(rows[t.lineno-1:t.end_lineno]),
            b"".join(rows[t.end_lineno:]))


def change(source, spec, index):
    t,before,_,_ = lines(source,spec)
    a = t.args
    slots = list(zip((a.posonlyargs+a.args)[-len(a.defaults):],a.defaults))
    slots.extend(zip(a.kwonlyargs,a.kw_defaults))
    node, = [v for arg,v in slots if arg.arg == spec["keyword"]]
    start = sum(map(len,source.splitlines(keepends=True)[:node.lineno-1]))+node.col_offset
    stop = sum(map(len,source.splitlines(keepends=True)[:node.end_lineno-1]))+node.end_col_offset
    prior, fresh = (spec["defaults"][RELEASES[k]] for k in [index,1-index])
    if isinstance(prior,dict):
        check(ast.unparse(node)=="default_process","processor expression")
    else:
        check(isinstance(node,ast.Constant) and type(node.value) is type(prior)
              and node.value==prior,"installed option")
    if isinstance(fresh,dict):
        check(fresh=={"symbol":"rapidfuzz.utils_py.default_process"} and
              b"default_process" not in before,"bind processor")
        patched = before+OPTION.encode()+source[len(before):start]+b"default_process"+source[stop:]
    else:
        patched = source[:start]+repr(fresh).encode()+source[stop:]
    ast.parse(patched)
    return patched


def variants(source,i,j):
    tasks = load()["tasks"]
    yield Variant("original",(),source)
    for k in TASKS[i]:
        spec = tasks[k]
        yield Variant("local-"+k,(k,),source,k)
        yield Variant("global-"+k,(k,),change(source,spec,j))
        _,before,body,after = lines(source,spec)
        for p in propose(body.decode(),0,True):
            yield Variant("tool-"+k+"-"+p.parameter,(k,),before+p.source.encode()+after)
    if len(TASKS[i])>1:
        both = source
        for k in TASKS[i]:
            both = change(both,tasks[k],j)
        yield Variant("both",TASKS[i],both)


def payload(i,j,client):
    """Only the function, decoding convention and actual inputs cross into the child."""
    calls = []
    for k in TASKS[i]:
        spec = load()["tasks"][k]
        for r in records(k,RELEASES[j]):
            keys = r["kwargs"]
            if k==client and r["mode"]=="omitted":
                keys[spec["keyword"]] = spec["defaults"][RELEASES[1-j]]
            calls.append([r["callable"],r["args"],keys,k=="jsons"])
    return calls


def plan(cache):
    from .material import sources
    for i in range(5):
        for j in (0,1):
            files,path,pin = sources(cache,i,j)
            trials = list(variants(files[path],i,j))
            check(len(set(t.key for t in trials))==len(trials),"variant labels")
            for t in trials:
                calls = payload(i,j,t.client)
                yield i,j,files,path,pin,t,calls


def manifest(i,j,path,pin,t,calls):
    return dict(event=i, side=j, module=path, revision=pin["revision"],
                batch=obj_hash(calls), count=len(calls), **t.identity())
