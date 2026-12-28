"""Static data-only reader for UPSTREAM_PLAN.md. No imported test or setup code."""
from __future__ import annotations

import ast
from collections import Counter, defaultdict
import hashlib
import json
import math
from pathlib import PurePosixPath
import tarfile
import warnings


TARGETS = {
    "P01":"natsort natsorted", "P02":"humanfriendly format_size",
    "P03":"tomli_w dumps", "P04":"tomlkit dumps", "P05":"json5 dumps",
    "P06":"tinycss2 parse_stylesheet", "P07":"html5lib parse", "P08":"markdownify markdownify",
    "P09":"idna uts46_remap", "P10":"w3lib canonicalize_url", "P11":"polyline encode",
    "P12":"haversine haversine", "P13":"pathvalidate sanitize_filename",
    "P14":"webcolors name_to_hex", "P15":"pyfiglet figlet_format", "P16":"dotenv dotenv_values",
    "P17":"parse parse", "P18":"semver parse", "P19":"dictdiffer diff", "P20":"hjson dumps",
    "P21":"flatten_dict flatten", "P22":"dicttoxml dicttoxml", "P23":"pypinyin lazy_pinyin",
    "P24":"bidi get_display", "P25":"prettytable add_row add_rows", "P26":"texttable add_row",
    "P27":"iso8601 parse_date", "P28":"url_normalize url_normalize", "P29":"sqlglot transpile",
    "P30":"roman fromRoman"
}
CAP = 32


def encode(obj):
    # This byte representation preserves dictionary order and numerical types.
    return json.dumps(obj, ensure_ascii=True, separators=(",",":"), allow_nan=False).encode("ascii")


def hash_bytes(b):
    return hashlib.sha256(b).hexdigest()


def file_in_scope(path):
    parts = path.casefold().split("/")
    leaf = parts[-1]
    return leaf.endswith(".py") and (
        bool({"test","tests"} & set(parts[:-1])) or leaf in ("test.py","tests.py","conftest.py")
        or leaf.startswith("test_") or leaf.endswith("_test.py"))


def number(x):
    return type(x) in (int, float)


def scalar(x):
    if x is None or type(x) is bool:
        return x
    if type(x) is int and -(2**31) <= x < 2**31:
        return x
    if type(x) is float and math.isfinite(x) and abs(x) <= 1e8:
        return x
    if type(x) is str and "\0" not in x and len(x.encode("utf8")) <= 512:
        return x
    raise ValueError("scalar")


def literal(t, depth=0):
    if isinstance(t, ast.Constant):
        return scalar(t.value)
    if (isinstance(t, ast.UnaryOp) and isinstance(t.op,(ast.USub,ast.UAdd))
            and isinstance(t.operand,ast.Constant) and number(t.operand.value)):
        return scalar(-t.operand.value if isinstance(t.op,ast.USub) else t.operand.value)
    if depth < 4:
        if isinstance(t,(ast.List,ast.Tuple)) and len(t.elts)<=16:
            return [literal(x,depth+1) for x in t.elts]
        if isinstance(t,ast.Dict) and len(t.keys)<=16:
            out = {}
            for k,v in zip(t.keys,t.values,strict=True):
                name = literal(k,depth+1)
                if type(name) is not str or name in out:
                    raise ValueError("key")
                out[name] = literal(v,depth+1)
            return out
    raise ValueError("literal")


def imports(tree):
    bindings = defaultdict(set)
    for node in tree.body:
        if isinstance(node,ast.Import):
            for ref in node.names:
                base = ref.name.split(".")[0]
                bindings[ref.asname or base].add(ref.name if ref.asname else base)
        if isinstance(node,ast.ImportFrom) and not node.level and node.module:
            for ref in node.names:
                if ref.name != "*":
                    bindings[ref.asname or ref.name].add(node.module+"."+ref.name)
    return {k:next(iter(v)) for k,v in bindings.items() if len(v)==1}


def spell(node, bindings, pkg):
    suffix = []
    while isinstance(node, ast.Attribute):
        suffix.insert(0, node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        path = bindings.get(node.id,"").split(".")
        if path[0] == pkg:
            return (suffix or path)[-1], True
        return suffix[-1] if suffix else node.id, False
    return suffix[-1] if suffix else "", False


def pair(x, first=180):
    return (type(x) is list and len(x)==2 and all(number(v) for v in x)
            and abs(x[0])<=first and abs(x[1])<=180)


def project(pid, function, call):
    if any(isinstance(x,ast.Starred) for x in call.args) or any(k.arg is None for k in call.keywords):
        raise ValueError("unpacking")
    if pid=="P16":
        stream, = [k.value for k in call.keywords if k.arg=="stream"]
        if (not isinstance(stream,ast.Call) or spell(stream.func, {}, "io")[0] != "StringIO"
                or len(stream.args)!=1 or stream.keywords):
            return []
        x = literal(stream.args[0])
    else:
        i = int(pid in ("P12","P17","P19"))
        if len(call.args)<=i:
            return []
        x = literal(call.args[i])
    if pid=="P01":
        ok = type(x) is list and (all(type(v) is str for v in x) or all(number(v) for v in x))
    elif pid=="P02":
        ok = number(x)
    elif pid=="P03":
        return [s for s in x.values() if type(s) is str] if type(x) is dict else []
    elif pid in ("P04","P05","P19","P20","P21","P22"):
        ok = type(x) is dict
    elif pid=="P11":
        ok = type(x) is list and x and all(pair(p) for p in x)
    elif pid=="P12":
        ok = pair(x,90)
    elif pid in ("P25","P26"):
        cells = x if function=="add_rows" else [x]
        if type(cells) is not list or not cells or not all(type(r) is list and len(r)==1 and
                                                           number(r[0]) for r in cells):
            return []
        return [[r[0] for r in cells]] if pid=="P25" else [cells[0][0]]
    else:
        ok = type(x) is str
    return [x] if ok else []


def candidates(pid, tree):
    pkg,*names = TARGETS[pid].split()
    bindings = imports(tree)
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call):
            continue
        name,linked = spell(node.func, bindings, pkg)
        if name not in names:
            continue
        try:
            args = [x for x in project(pid,name,node) if len(encode(x)) <= 2048]
        except (ValueError, TypeError, OverflowError):
            args = []
        yield node.lineno,node.col_offset,name,linked,args


def parse(raw, pid, excluded):
    """Analyze a bounded release in the isolated child. Stream, never extract."""
    counts = Counter(dict(members=0,regular_bytes=0,tests=0,large=0,test_bytes=0,failed=0,
                          lexical_calls=0,with_argument=0,arguments=0,overlap=0))
    files = {}
    seen = set()
    values = {}
    sites = defaultdict(list)
    with tarfile.open(raw, "r|gz") as contents:
        for info in contents:
            counts["members"] += 1
            if counts["members"]>10000:
                raise ValueError("member cap")
            if not info.isfile():
                continue
            counts["regular_bytes"] += info.size
            path = PurePosixPath(info.name)
            if (counts["regular_bytes"]>64*1024**2 or info.size<0 or path.is_absolute()
                    or ".." in path.parts or len(path.parts)<2 or info.name in seen):
                raise ValueError("regular file limits or name")
            seen.add(info.name)
            rel = "/".join(path.parts[1:])
            if not file_in_scope(rel):
                continue
            if rel in files:
                raise ValueError("test path collision")
            counts["tests"] += 1
            if info.size>512*1024:
                counts["large"] += 1
                files[rel] = {"status":"size", "bytes":info.size}
                continue
            counts["test_bytes"] += info.size
            if counts["test_bytes"]>16*1024**2:
                raise ValueError("test source limit")
            buf = contents.extractfile(info).read()
            f = files[rel] = {"status":"parsed", "bytes":len(buf), "sha256":hash_bytes(buf)}
            if len(buf)!=info.size:
                raise ValueError("truncated test")
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    tree = ast.parse(buf)
            except (ValueError, SyntaxError, UnicodeError, RecursionError, OverflowError, LookupError):
                counts["failed"] += 1
                f["status"] = "parse_failure"
                continue
            for line,col,name,bound,choices in candidates(pid,tree):
                counts["lexical_calls"] += 1
                counts["with_argument"] += int(bool(choices))
                for position,x in enumerate(choices):
                    counts["arguments"] += 1
                    content = encode(x)
                    h = hash_bytes(content)
                    if h in excluded:
                        counts["overlap"] += 1
                        continue
                    if h in values and content != encode(values[h]):
                        raise ValueError("input identity")
                    values[h] = x
                    sites[h].append([rel,line,col,name,bound,position])
            del tree
    ids = sorted(values)
    return dict(counts=dict(counts), files=files, sites=dict(sites),
                selected=[[h,values[h]] for h in ids[:CAP]])
