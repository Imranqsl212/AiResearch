"""Independently recover protocol panels A and B from local GitHub archives.

Run with CPython 3.11 and one directory of owner--project.tar.gz files.
Standard output contains only unique per-project SHA-256 digests, before
round-robin sampling. No repository code is imported or executed.
"""
import argparse
import ast
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import sys
import tarfile


FIELDS = {"content", "body", "data", "text"}
METHODS = {"get", "put", "patch", "post", "delete", "head", "options", "request"}
INVALID = (ValueError, TypeError, OverflowError, RecursionError, SyntaxError)


def test_file(member):
    if not member.isreg() or member.size > 512 * 1024:
        return False
    path = PurePosixPath(member.name)
    return path.name.endswith(".py") and (
        any(part in {"test", "tests"} for part in path.parts[:-1])
        or path.name.startswith("test_") or path.name.endswith("_test.py")
    )


def equalities(node):
    if isinstance(node, ast.Assert):
        test = node.test
        if isinstance(test, ast.Compare) and len(test.ops) == 1 and isinstance(test.ops[0], ast.Eq):
            yield test.left, test.comparators[0]
    elif isinstance(node, ast.Call) and len(node.args) >= 2:
        name = getattr(node.func, "attr", None) or getattr(node.func, "id", None)
        if name in {"assertEqual", "assertEquals"}:
            yield node.args[0], node.args[1]


def observed(node):
    if isinstance(node, ast.Attribute):
        return node.attr in FIELDS
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            and node.func.attr == "get_data" and not node.args and not node.keywords)


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate object member")
    return result


def compatible(value):
    if isinstance(value, dict):
        return all(type(k) is str and compatible(v) for k, v in value.items())
    if isinstance(value, list):
        return all(compatible(v) for v in value)
    if type(value) is float:
        return math.isfinite(value)
    return value is None or type(value) in (int, bool, str)


def compact(value):
    if not isinstance(value, (dict, list)) or not compatible(value):
        raise ValueError("not a JSON object or array")
    # Encoding with strict UTF-8 also rejects unpaired surrogates in keys.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8")


def expectation(node):
    if not isinstance(node, ast.Constant) or type(node.value) not in (str, bytes):
        return None
    raw = node.value if type(node.value) is bytes else node.value.encode("utf-8")
    if len(raw) > 4096:
        return None
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
    compact(value)  # validate only; A hashes the literal bytes including spaces
    return raw


def request_value(node):
    # Check duplicate keys before literal_eval can overwrite earlier entries.
    for obj in ast.walk(node):
        if isinstance(obj, ast.Dict):
            seen = set()
            for key in obj.keys:
                if not isinstance(key, ast.Constant) or type(key.value) is not str or key.value in seen:
                    return None
                seen.add(key.value)
    raw = compact(ast.literal_eval(node))
    return raw if len(raw) <= 4096 else None


def collect(tree, output):
    for node in ast.walk(tree):
        for left, right in equalities(node):
            for actual, expected in ((left, right), (right, left)):
                if observed(actual):
                    try:
                        raw = expectation(expected)
                    except INVALID:
                        continue
                    if raw is not None:
                        output["A"].add(hashlib.sha256(raw).hexdigest())
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in METHODS):
            for kw in node.keywords:
                if kw.arg != "json":
                    continue
                try:
                    raw = request_value(kw.value)
                except INVALID:
                    continue
                if raw is not None:
                    output["B"].add(hashlib.sha256(raw).hexdigest())


def scan(path, project):
    if path.stat().st_size > 32 * 1024**2:
        raise ValueError(f"{project}: archive exceeds 32 MiB")
    output = {"A": set(), "B": set()}
    total = files = unparsed = 0
    with tarfile.open(path, mode="r|gz") as stream:
        for member in stream:
            if not test_file(member):
                continue
            total += member.size
            files += 1
            if total > 64 * 1024**2:
                raise ValueError(f"{project}: candidate sources exceed 64 MiB")
            with stream.extractfile(member) as file:
                source = file.read()
            try:
                tree = ast.parse(source)
            except (SyntaxError, ValueError, LookupError, RecursionError, OverflowError):
                unparsed += 1
                continue
            collect(tree, output)
            del tree
    print(f"{project} files={files} parse_failures={unparsed} eligible_bytes={total}", file=sys.stderr)
    return {panel: sorted(hashes) for panel, hashes in output.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    results = {}
    for path in sorted(folder.glob("*--*.tar.gz")):
        owner, project = path.name.removesuffix(".tar.gz").split("--", 1)
        key = owner + "/" + project
        results[key] = scan(path, key)
    if not results:
        parser.error("no owner--project.tar.gz archives found")
    print(json.dumps(results, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
