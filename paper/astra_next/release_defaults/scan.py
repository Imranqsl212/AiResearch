"""Static analysis for the fixed package frame. Never import code from a distribution."""
import argparse
import ast
from collections import Counter, defaultdict
import copy
from dataclasses import dataclass
import gzip
from io import BytesIO
import json
import math
from pathlib import Path
import sys
import tarfile
import tokenize
import warnings

from ..mechanical.rule import propose
from ..record import check, create, digest, dump
from .archive import HERE, PIN, frame, load, pinned_bytes, status
from .paths import included

SAVE = HERE/"receipts.json.gz"
RULE = HERE.parent/"mechanical"/"rule.py"
PROPOSER = "50eaaa80aaf2f8a506455c1373398018ad991ad3c835e606475c5f4c4142a50e"


def scalar(node):
    if isinstance(node, ast.Constant):
        v = node.value
    elif (isinstance(node, ast.UnaryOp) and isinstance(node.operand, ast.Constant) and
          type(node.operand.value) in (int, float) and isinstance(node.op, (ast.UAdd, ast.USub))):
        v = node.operand.value * (-1 if isinstance(node.op, ast.USub) else 1)
    else:
        return None
    if type(v) not in (type(None), bool, int, float, str, bytes):
        return None
    if type(v) is float:
        if not math.isfinite(v):
            return None
        v = v or 0.0
    # Preserve type tags. No actual string or byte default is stored.
    return [type(v).__name__, digest(repr(v)) if type(v) in (str, bytes) else v]


def signature(node):
    args = node.args
    positional = args.posonlyargs + args.args
    start = len(positional) - len(args.defaults)
    fields = []
    opts = {}
    for i, arg in enumerate(positional):
        pos = "posonly" if i < len(args.posonlyargs) else "pos"
        fields.append((arg.arg, pos, i >= start))
        if i >= start:
            opts[arg.arg] = scalar(args.defaults[i-start])
    if args.vararg:
        fields.append((args.vararg.arg, "*", False))
    for arg, value in zip(args.kwonlyargs, args.kw_defaults):
        fields.append((arg.arg, "kwonly", value is not None))
        if value is not None:
            opts[arg.arg] = scalar(value)
    if args.kwarg:
        fields.append((args.kwarg.arg, "**", False))
    return fields, opts


def parse(source):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", (DeprecationWarning, SyntaxWarning))
        return ast.parse(source)


@dataclass
class Entry:
    source: str
    span: list
    shape: list
    options: dict
    mod: str


def definitions(path, raw, counts):
    try:
        enc, _ = tokenize.detect_encoding(BytesIO(raw).readline)
        text = raw.decode(enc).replace("\r\n", "\n").replace("\r", "\n")
        nodes = [n for n in parse(text).body if isinstance(n, ast.FunctionDef)
                 and not n.name.startswith("_")]
    except (SyntaxError, UnicodeError, LookupError, ValueError, RecursionError):
        counts["unreadable"] += 1
        return {}
    lines = text.split("\n")
    names = Counter(n.name for n in nodes)
    mod = digest(raw)
    functions = {}
    counts["parsed"] += 1
    counts["repeated_name"] += sum(x > 1 for x in names.values())
    for n in nodes:
        if names[n.name] != 1:
            continue
        first = min([n.lineno]+[d.lineno for d in n.decorator_list])
        source = "\n".join(lines[first-1:n.end_lineno])+"\n"
        shape, values = signature(n)
        functions[path,n.name] = Entry(source,[first,n.end_lineno],shape,values,mod)
    return functions


def inventory(raw):
    docs = defaultdict(list)
    counts = Counter()
    size = 0
    with tarfile.open(fileobj=BytesIO(raw), mode="r|gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            if not (path := included(m.name)):
                continue
            size += m.size
            check(m.size < 32*1024**2 and size < 192*1024**2, "source parse budget")
            docs[path].append(tar.extractfile(m).read())
            counts["files"] += 1
    result = {}
    for path, module in docs.items():
        if len(module) != 1:
            counts["duplicate_path"] += 1
        else:
            result.update(definitions(path, module[0], counts))
    counts["functions"] = len(result)
    return result, dict(counts)


def syntax(node):
    """Compare default expressions, function without documentation, then full tree."""
    args = node.args
    partial = [None if d is None else ast.dump(d) for d in args.defaults + args.kw_defaults]
    code = copy.deepcopy(node)
    code.returns = None
    for field in ast.walk(code):
        if isinstance(field, ast.arg):
            field.annotation = None
    if ast.get_docstring(code, clean=False) is not None:
        code.body.pop(0)
    return [digest(dump(partial)), digest(ast.dump(code)), digest(ast.dump(node))]


def read_function(source):
    tree = parse(source)
    check(len(tree.body)==1 and isinstance(tree.body[0], ast.FunctionDef), "excerpt shape")
    return tree.body[0]


def describe(e):
    ref = dict(mod=e.mod, source=digest(e.source), lines=e.span,
               target=syntax(read_function(e.source)), offers=[])
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", (DeprecationWarning, SyntaxWarning))
            items = propose(e.source, 0, True)
        ref["offers"] = [
            dict(option=x.parameter, target=syntax(read_function(x.source)),
                 recursion=x.calls_preserved, source=digest(x.source)) for x in items]
    except (SyntaxError, ValueError, RecursionError) as exc:
        ref["error"] = type(exc).__name__
    return ref


def compare(old, new):
    common = old.keys() & new.keys()
    counts = Counter(common=len(common), aligned=0, comparable=0, changes=0)
    changes = []
    for path, name in sorted(common):
        a, b = old[path,name], new[path,name]
        if a.shape != b.shape:
            continue
        counts["aligned"] += 1
        both = {k:(v,b.options[k]) for k,v in a.options.items()
                if v is not None and b.options[k] is not None}
        counts["comparable"] += bool(both)
        diff = {k:[v,w] for k,(v,w) in both.items() if v != w}
        if not diff:
            continue
        counts["changes"] += 1
        changes.append(dict(path=path, name=name, shape=digest(dump(a.shape)),
                            changed=diff, versions=[describe(a),describe(b)]))
    return dict(counts), changes


def interval(a, b):
    if any(status(x)!="available" for x in (a,b)):
        return status(a)+"-"+status(b)
    return "same" if a["sha256"]==b["sha256"] else "include"


def scan(cache):
    check(sys.version_info[:2] == (3,11), "use CPython 3.11 to replay syntax hashes")
    check(digest(RULE.read_bytes()) == PROPOSER, "proposer changed")
    chosen = load()
    packages = {}
    for k in frame():
        archives = {}
        modules = {}
        windows = []
        seen = set()
        for x in chosen[k]:
            if status(x)=="available" and (h:=x["sha256"]) not in archives:
                modules[h], archives[h] = inventory(pinned_bytes(x,cache))
        for a,b in zip(chosen[k],chosen[k][1:]):
            state = interval(a,b)
            item = dict(state=state)
            if state=="include":
                pair = (a["sha256"],b["sha256"])
                check(pair not in seen, "duplicate comparison")
                seen.add(pair)
                item["counts"],item["changes"] = compare(modules[pair[0]],modules[pair[1]])
            windows.append(item)
        packages[k] = dict(archives=archives, windows=windows)
        print(k,"scanned",flush=True)
    return dict(rule=PROPOSER, pin=digest(PIN.read_bytes()), packages=packages)


def read():
    return json.loads(gzip.decompress(SAVE.read_bytes()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    out = scan(args.cache)
    if args.write:
        create(SAVE,gzip.compress((dump(out)+"\n").encode(),mtime=0))
    check(out == read(), "syntax receipt mismatch")
    print("Verified",len(out["packages"]),"packages")


if __name__=="__main__":
    main()
