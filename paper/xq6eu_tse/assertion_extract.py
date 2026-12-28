"""Data-only source matcher. Never executes an assertion or a third-party import."""
from __future__ import annotations

import ast
from collections import Counter, defaultdict
from pathlib import PurePosixPath
import tarfile
import warnings

from design import type_tree
from records import require, sha
from upstream_extract import encode, literal, project, file_in_scope


# Qualified API paths exactly as used by the fixed clients. No guessing from
# terminal symbols or from re-exports in other modules.
FUNCTIONS = {
    "P01":"natsort.natsorted", "P02":"humanfriendly.format_size",
    "P03":"tomli_w.dumps", "P04":"tomlkit.dumps", "P05":"json5.dumps",
    "P08":"markdownify.markdownify", "P09":"idna.uts46_remap",
    "P10":"w3lib.url.canonicalize_url", "P11":"polyline.encode",
    "P13":"pathvalidate.sanitize_filename", "P14":"webcolors.name_to_hex",
    "P20":"hjson.dumps", "P24":"bidi.algorithm.get_display",
    "P28":"url_normalize.url_normalize", "P29":"sqlglot.transpile",
    "P30":"roman.fromRoman",
}
STEPS = ("equalities","entry_point","arguments","literal_expected")


def resolve(tree):
    # File-wide exclusion overapproximates shadowing across different scopes.
    possible = defaultdict(list)
    unsafe = set()
    for n in ast.walk(tree):
        if isinstance(n,(ast.Import, ast.ImportFrom)):
            for ref in n.names:
                if ref.name=="*":
                    return {}
                if isinstance(n,ast.Import):
                    local = ref.asname or ref.name.split(".")[0]
                    value = ref.name if ref.asname else local
                else:
                    local = ref.asname or ref.name
                    value = (n.module or "") + "." + ref.name
                    if n.level or not n.module:
                        unsafe.add(local)
                if n not in tree.body:
                    unsafe.add(local)
                possible[local].append(value)
        elif isinstance(n,ast.Name) and not isinstance(n.ctx,ast.Load):
            unsafe.add(n.id)
        elif isinstance(n,ast.arg):
            unsafe.add(n.arg)
        elif isinstance(n,(ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.ExceptHandler,
                           ast.MatchAs, ast.MatchStar)):
            unsafe.add(n.name)
        elif isinstance(n,ast.MatchMapping):
            unsafe.add(n.rest)
        elif isinstance(n,ast.Attribute) and not isinstance(n.ctx,ast.Load):
            base = n.value
            while isinstance(base,ast.Attribute):
                base = base.value
            if isinstance(base,ast.Name):
                unsafe.add(base.id)
    return {k:items[0] for k,items in possible.items() if len(items)==1 and k not in unsafe}


def qualified(node, bindings):
    tail = []
    while isinstance(node,ast.Attribute):
        tail.append(node.attr)
        node = node.value
    if isinstance(node,ast.Name) and node.id in bindings:
        return ".".join((bindings[node.id],*reversed(tail)))


def comparisons(tree):
    for stmt in ast.walk(tree):
        if isinstance(stmt,ast.Assert):
            item = stmt.test
            if isinstance(item,ast.Compare) and len(item.ops)==1 and isinstance(item.ops[0],ast.Eq):
                yield "assert", item.left, item.comparators[0]
        elif isinstance(stmt,ast.Expr) and isinstance(stmt.value,ast.Call):
            item = stmt.value
            f = item.func
            if (len(item.args)==2 and not item.keywords and isinstance(f,ast.Attribute)
                    and f.attr=="assertEqual" and isinstance(f.value,ast.Name) and f.value.id=="self"):
                yield "assertEqual", *item.args


def target(pid,node,bindings):
    if pid=="P29":
        if not (isinstance(node,ast.Subscript) and isinstance(node.slice,ast.Constant)
                and type(node.slice.value) is int and node.slice.value==0):
            return None
        node = node.value
    if isinstance(node,ast.Call) and qualified(node.func,bindings)==FUNCTIONS[pid]:
        return node


def parse_call(pid,call,spec):
    if len(call.args)!=1 or any(isinstance(x,ast.Tuple) for x in ast.walk(call)):
        raise ValueError("arity or tuple")
    keys = {k.arg:k.value for k in call.keywords}
    if len(keys)!=len(call.keywords) or None in keys:
        raise ValueError("keyword")
    setting = spec["setting"]
    mode = "omitted"
    if setting in keys:
        v = literal(keys.pop(setting))
        i, = [i for i,x in enumerate(spec["options"]) if encode(v)==encode(x)]
        mode = "explicit"+str(i)
    if pid=="P13":
        if "platform" not in keys or literal(keys.pop("platform"))!="universal":
            raise ValueError("platform")
    if keys:
        raise ValueError("extra context")
    if pid=="P03":
        value = literal(call.args[0])
        if type(value) is not dict or list(value)!=["s"]:
            raise ValueError("TOML wrapper")
    x, = project(pid,FUNCTIONS[pid].split(".")[-1],call)
    if len(encode(x))>2048:
        raise ValueError("input size")
    return mode,sha(encode(x))


def expected(node):
    if any(isinstance(item,(ast.Tuple,ast.Dict)) for item in ast.walk(node)):
        raise ValueError("tuple or mapping")
    v = literal(node)
    if len(encode(v))>2048:
        raise ValueError("expectation size")
    return type(v).__name__,sha(encode(type_tree(v)))


def analyze(tree,pid,spec):
    bindings = resolve(tree)
    tally = Counter(dict.fromkeys(STEPS,0))
    sites = []
    for kind,a,b in comparisons(tree):
        tally["equalities"] += 1
        pairs = [(target(pid,x,bindings),y) for x,y in ((a,b),(b,a))]
        matches = [(x,y) for x,y in pairs if x is not None]
        if len(matches)!=1:
            continue
        call,y = matches[0]
        tally["entry_point"] += 1
        try:
            mode,h = parse_call(pid,call,spec)
            tally["arguments"] += 1
            value_type,digest = expected(y)
        except (ValueError,TypeError,OverflowError):
            continue
        tally["literal_expected"] += 1
        sites.append(dict(kind=kind,line=call.lineno,column=call.col_offset,mode=mode,
                          input_sha256=h,expected_type=value_type,expected_sha256=digest))
    return dict(tally),sites


def read_tests(archive,pid,spec,files):
    """Second pass through the verified release, linked to the prior file census."""
    parsed = {}
    seen = set()
    seen_files = set()
    payload = code = members = 0
    with tarfile.open(archive,"r|gz") as stream:
        for info in stream:
            members += 1
            require(members<=10000,"member count")
            if not info.isfile():
                continue
            payload += info.size
            path = PurePosixPath(info.name)
            require(0<=info.size and payload<=64*1024**2 and not path.is_absolute()
                    and ".." not in path.parts and len(path.parts)>=2 and info.name not in seen,"tar entry")
            seen.add(info.name)
            rel = "/".join(path.parts[1:])
            if not file_in_scope(rel):
                continue
            require(rel in files and rel not in seen_files,"test inventory")
            seen_files.add(rel)
            f = files[rel]
            require(info.size==f["bytes"],"size")
            if info.size>512*1024:
                require(f["status"]=="size","large file exclusion")
                continue
            code += info.size
            require(code<=16*1024**2,"test source cap")
            buf = stream.extractfile(info).read()
            require(len(buf)==info.size and sha(buf)==f["sha256"],"test digest")
            if f["status"]=="parse_failure":
                continue
            require(f["status"]=="parsed","test file state")
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(buf)
            counts,sites = analyze(tree,pid,spec)
            parsed[rel] = dict(counts=counts,sites=sites,sha256=f["sha256"])
    require(seen_files==set(files),"incomplete file inventory")
    return parsed
