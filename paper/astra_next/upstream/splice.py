"""Audit pinned source bytes or replace one top-level function without executing it."""
import argparse
import ast
import difflib
import hashlib
import json
import os
from pathlib import Path
import tempfile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parent


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load():
    pins = json.loads((ROOT / "verification.json").read_bytes())["sha256"]
    data = {}
    for name in ("cases.json", "provenance.json"):
        raw = (ROOT / name).read_bytes()
        check(digest(raw) == pins[name], f"changed {name}")
        data[name] = json.loads(raw)
    return {c["id"]: (c, data["provenance.json"][c["id"]]) for c in data["cases.json"]}


def function(tree, name):
    nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    check(len(nodes) == 1 and not nodes[0].decorator_list, f"expected one undecorated {name}")
    return nodes[0]


def span(raw, node):
    lines = raw.splitlines(keepends=True)
    return (b"".join(lines[:node.lineno - 1]), b"".join(lines[node.lineno - 1:node.end_lineno]),
            b"".join(lines[node.end_lineno:]))


def bindings(tree):
    # Permit a selection of the upstream imports and its exact constant definitions.
    items = set()
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            origin = (n.level, n.module) if isinstance(n, ast.ImportFrom) else (0, None)
            items.update((origin, a.name, a.asname) for a in n.names)
        elif isinstance(n, ast.Assign):
            items.add(ast.dump(n))
    return items


def signature(node):
    args = node.args
    check(not (args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg), "parameter kind")
    return ([arg.arg for arg in args.args], len(args.defaults))


def verify_module(raw, case, source, exact):
    check(digest(raw) == source["module_sha256"], "source module differs from pin")
    module = ast.parse(raw)
    target = function(module, case["entry"])
    check([target.lineno, target.end_lineno] == source["lines"], "mismatched locator")
    before, body, after = span(raw, target)
    check(digest(body) == source["function_sha256"], "source function differs from pin")
    small = ast.parse(exact)
    check(body == span(exact, function(small, case["entry"]))[1], "excerpt differs from source")
    check(bindings(small) <= bindings(module), "missing import or constant in source module")
    return before, target, after


def splice(parts, exact, replacement):
    """Only AST parsing and text operations. New top-level dependencies are rejected."""
    before, target, after = parts
    check(0 < len(replacement) <= 8192, "unexpected replacement size")
    edited = ast.parse(replacement)
    node = function(edited, target.name)
    check(edited.body[-1] is node, "unexpected code after function")
    allowed_context = [ast.dump(n) for n in ast.parse(exact).body[:-1]]
    context = [ast.dump(n) for n in edited.body[:-1]]
    check(not context or context == allowed_context, "unexpected top-level context")
    check(signature(target) == signature(node), "changed call shape")
    body = span(replacement, node)[1].rstrip(b"\r\n") + b"\n"
    result = before + body + after
    parsed = function(ast.parse(result), target.name)
    check(ast.dump(parsed) == ast.dump(node), "replacement changed during insertion")
    return result


def read_pin(tree, path, sha256, remote=None):
    dest = tree / path
    check(dest.resolve().is_relative_to(tree.resolve()), "outside source tree")
    if not dest.exists() and remote:
        with urlopen(remote + path, timeout=30) as response:
            raw = response.read(1_000_000)
        check(digest(raw) == sha256, f"unexpected bytes from {remote}{path}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("xb") as out:
            out.write(raw)
    raw = dest.read_bytes()
    check(digest(raw) == sha256, f"not the pinned file: {dest}")
    return raw


def prepare(case, record, source_index, tree, download=False):
    check(source_index < len(record["sources"]), "no such upstream revision")
    source = record["sources"][source_index]
    remote = None
    if download:
        remote = f"https://raw.githubusercontent.com/{record['repository']}/{source['revision']}/"
    module = read_pin(tree, source["path"], source["module_sha256"], remote)
    license_bytes = read_pin(tree, source["license_path"], source["license_sha256"], remote)
    check(license_bytes == (ROOT / record["notice"]).read_bytes(), "license mismatch")
    exact, = [code.encode() for info, code in zip(record["variants"], case["files"], strict=True)
              if info["kind"] == "exact" and info["source_index"] == source_index]
    return module, exact, verify_module(module, case, source, exact)


def audit(corpus, cache, download):
    report = []
    for uid, (case, record) in corpus.items():
        for index, source in enumerate(record["sources"]):
            tree = cache / record["repository"] / source["revision"]
            raw, exact, parts = prepare(case, record, index, tree, download)
            hashes = []
            for file in case["files"]:
                result = splice(parts, exact, file.encode())
                check((file.encode() == exact) == (raw == result), f"{uid} splice mismatch")
                hashes.append(digest(result))
            report.append({"id": uid, "source_index": index, "module_sha256": digest(raw),
                           "spliced_module_sha256": hashes})
    return report


def replace(args, case, record):
    tree = args.tree.resolve()
    raw, exact, parts = prepare(case, record, args.source_index, tree)
    patch = args.file.read_bytes() if args.file else case["files"][args.variant].encode()
    updated = splice(parts, exact, patch)
    path = record["sources"][args.source_index]["path"]
    print("".join(difflib.unified_diff(raw.decode().splitlines(True),
                                       updated.decode().splitlines(True),
                                       fromfile="a/" + path, tofile="b/" + path)), end="")
    if args.write and updated != raw:
        target = tree / path
        check(not target.is_symlink(), "refusing to replace a symlink")
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            tmp.write(updated)
        staged = Path(tmp.name)
        try:
            staged.chmod(target.stat().st_mode & 0o777)
            check(target.read_bytes() == raw, "source changed while preparing patch")
            os.replace(staged, target)
        finally:
            staged.unlink(missing_ok=True)


def main():
    corpus = load()
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    source = sub.add_parser("audit", help="Check the source tree of every pinned revision.")
    source.add_argument("cache", type=Path)
    source.add_argument("--download", action="store_true", help="Fetch missing files from GitHub.")
    source.add_argument("--check", action="store_true", help="Compare with source-audit.json.")
    patch = sub.add_parser("splice", help="Print a unified diff. Pass --write to apply it.")
    patch.add_argument("id", choices=list(corpus))
    patch.add_argument("tree", type=Path, help="Pristine upstream checkout root.")
    patch.add_argument("--source-index", type=int, choices=[0, 1], default=0)
    patch.add_argument("--write", action="store_true")
    group = patch.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", type=Path, help="Edited single-function .py file.")
    group.add_argument("--variant", type=int, choices=[0, 1], help="A reference variant.")
    args = parser.parse_args()
    if args.command == "audit":
        result = audit(corpus, args.cache, args.download)
        if args.check:
            check(result == json.loads((ROOT / "source-audit.json").read_bytes()), "audit mismatch")
        print(json.dumps(result, indent=2))
    else:
        replace(args, *corpus[args.id])


if __name__ == "__main__":
    main()
