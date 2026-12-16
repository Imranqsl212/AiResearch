"""Build one scalar argument binding contrast per PyPI project. Never run archive code."""
import argparse
import ast
from collections import Counter
from dataclasses import dataclass
import gzip
from io import BytesIO
import json
import math
from pathlib import Path
import sys
import tarfile

from ..record import check, create, digest, dump
from ..release_defaults import archive
from ..release_defaults.paths import included
from ..release_defaults.scan import parse
from .acquire import HERE, endpoints, load


def literal(node):
    if isinstance(node, ast.Constant):
        v = node.value
    elif (isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)) and
          isinstance(node.operand, ast.Constant) and type(node.operand.value) in (int, float)):
        v = ast.literal_eval(node)
    else:
        return None
    if type(v) not in (type(None), bool, int, float, str):
        return None
    if type(v) is float and not math.isfinite(v):
        return None
    if len(repr(v)) > 60 or not repr(v).isascii():
        return None
    return repr(v)


@dataclass
class Entry:
    signature: str
    shape: tuple
    options: dict
    member: str
    sha256: str
    decorated: bool
    first: int
    async_def: bool


def extract(node, member, sha256):
    args = node.args
    shape = []
    opts = {}
    positional = args.posonlyargs + args.args
    start = len(positional) - len(args.defaults)
    for i, a in enumerate(positional):
        kind = "posonly" if i < len(args.posonlyargs) else "pos"
        shape.append((a.arg, kind, i >= start))
        if i >= start:
            v = args.defaults[i-start]
            if kind == "pos" and (s := literal(v)) is not None:
                opts[a.arg] = (s, v.lineno, kind)
    if args.vararg:
        shape.append((args.vararg.arg, "*", False))
    for a, v in zip(args.kwonlyargs, args.kw_defaults):
        shape.append((a.arg, "kwonly", v is not None))
        if v is not None and (s := literal(v)) is not None:
            opts[a.arg] = (s, v.lineno, "kwonly")
    if args.kwarg:
        shape.append((args.kwarg.arg, "**", False))
    if not opts or any(not name.isascii() for name, _, _ in shape):
        return None
    for a in ast.walk(args):
        if isinstance(a, ast.arg):
            a.annotation = None
    for items in (args.defaults, args.kw_defaults):
        for i, obj in enumerate(items):
            if obj is not None:
                val = literal(obj)
                items[i] = ast.Constant(ast.literal_eval(val) if val is not None else ...)
    signature = "(" + ast.unparse(args) + ")"
    return Entry(signature, tuple(shape), opts, member, sha256, bool(node.decorator_list),
                 node.lineno, isinstance(node, ast.AsyncFunctionDef))


def functions(tree):
    defs = (ast.FunctionDef, ast.AsyncFunctionDef)
    classes = Counter(x.name for x in tree.body if isinstance(x, ast.ClassDef))
    for node in tree.body:
        if isinstance(node, (*defs, ast.ClassDef)) and node.name.startswith("_"):
            continue
        if isinstance(node, defs):
            yield node.name, node
        if isinstance(node, ast.ClassDef) and classes[node.name] == 1:
            for child in node.body:
                if isinstance(child, defs) and (child.name == "__init__" or not child.name.startswith("_")):
                    yield node.name + "." + child.name, child


def inventory(raw):
    counts = Counter()
    paths = Counter()
    repo = {}
    total = 0
    with tarfile.open(fileobj=BytesIO(raw), mode="r|gz") as tar:
        for m in tar:
            if not m.isfile():
                continue
            total += m.size
            check(total < 192*1024**2, "archive budget")
            if (path := included(m.name)) is None:
                continue
            paths[path] += 1
            counts["files"] += 1
            if m.size > 2*1024**2:
                counts["too_big"] += 1
                continue
            source = tar.extractfile(m).read()
            h = digest(source)
            try:
                tree = parse(source)
            except (SyntaxError, UnicodeError, LookupError, ValueError, RecursionError):
                counts["unreadable"] += 1
                continue
            counts["parsed"] += 1
            names = Counter(key for key, _ in functions(tree))
            for key, node in functions(tree):
                if names[key] != 1 or not key.isascii():
                    continue
                entry = extract(node, m.name, h)
                if entry:
                    repo[path, key] = entry
    counts["duplicate_path"] += sum(n > 1 for n in paths.values())
    return {k: v for k, v in repo.items() if paths[k[0]] == 1}, dict(counts)


def endpoint(archive_info, entry, arg):
    value, line, kind = entry.options[arg]
    return dict(version=archive_info["name"][:-len(".tar.gz")].rsplit("-", 1)[-1],
                sha256=archive_info["sha256"], url=archive_info["url"], member=entry.member,
                source_sha256=entry.sha256, line=line, def_line=entry.first, default=value,
                signature=entry.signature, kind=kind, decorated=entry.decorated, async_def=entry.async_def)


def candidates(k, pins, before, after):
    for path, key in sorted(before.keys() & after.keys()):
        old, new = before[path, key], after[path, key]
        for arg in sorted(old.options.keys() & new.options.keys()):
            a, b = old.options[arg][0], new.options[arg][0]
            if a == b or arg.startswith("_") or arg in ("self", "cls"):
                continue
            if ast.literal_eval(a) == ast.literal_eval(b):
                continue
            yield dict(project=k, module=path, function=key, parameter=arg,
                       same_shape=old.shape == new.shape,
                       old=endpoint(pins[0], old, arg), new=endpoint(pins[1], new, arg))


def rank(case):
    a, b = case["old"], case["new"]
    va, vb = a["default"], b["default"]
    sa, sb = a["signature"], b["signature"]
    return (not case["same_shape"], "None" in (va, vb), type(ast.literal_eval(va)) != type(ast.literal_eval(vb)),
            a["decorated"] or b["decorated"], "..." in sa + sb, len(sa) + len(sb),
            case["module"], case["function"], case["parameter"])


def scan(cache, previous=None, chosen=None):
    check(sys.version_info[:2] == (3, 11), "replay with CPython 3.11")
    projects = load() if chosen is None else chosen
    cases = []
    receipts = {}
    for k, series in sorted(projects.items()):
        pins = endpoints(series)
        receipts[k] = dict(archives=[], candidates=[])
        if not pins:
            continue
        pair = []
        for pin in pins:
            source = cache
            if previous and (previous / (pin["sha256"] + ".tar.gz")).is_file():
                source = previous
            files, counts = inventory(archive.pinned_bytes(pin, source))
            pair.append(files)
            receipts[k]["archives"].append(dict(sha256=pin["sha256"], counts=counts))
        items = sorted(candidates(k, pins, *pair), key=rank)
        # Post-screen domain exclusions, made before issuing any release prompts.
        receipts[k]["excluded"] = [digest(dump(item)) for item in items
                                    if item["parameter"] in {"safe", "hashalg"}]
        items = [item for item in items if item["parameter"] not in {"safe", "hashalg"}]
        receipts[k]["candidates"] = [digest(dump(item)) for item in items]
        if items:
            cases.append(items[0])
            x = items[0]
            print(k, x["function"], x["parameter"], x["old"]["default"], x["new"]["default"], flush=True)
    if len(cases) > 100:
        cases = sorted(sorted(cases, key=lambda x: digest(x["project"]))[:100], key=lambda x: x["project"])
    return [dict(id=f"R{i:03d}", **case) for i, case in enumerate(cases, 1)], receipts


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache", type=Path)
    p.add_argument("--existing", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    cases, receipts = scan(args.cache, args.existing)
    path = HERE / "cases.json"
    record = HERE / "screen.json.gz"
    if args.write:
        create(path, json.dumps(cases, indent=2) + "\n")
        create(record, gzip.compress((dump(receipts) + "\n").encode(), mtime=0))
    check(cases == json.loads(path.read_bytes()), "cases differ")
    check(receipts == json.loads(gzip.decompress(record.read_bytes())), "screen differs")
    print(len(cases), "projects with changes retained")


if __name__ == "__main__":
    main()
