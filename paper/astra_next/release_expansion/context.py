"""Source-level scope checks on the release panel. No execution of a release."""
import argparse
import ast
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import sys
import tarfile

from ..record import check, create, digest, dump
from ..release_defaults import archive
from ..release_defaults.scan import parse
from .acquire import HERE, endpoints, load

SAVE = HERE / "context.json"


def lookup(raw, entry):
    matches = []
    with tarfile.open(fileobj=BytesIO(raw), mode="r|gz") as source:
        for m in source:
            if m.name == entry["member"]:
                check(m.isfile() and m.size <= 2*1024**2, "source member")
                matches.append(source.extractfile(m).read())
    check(len(matches) == 1, "ambiguous source")
    check(digest(matches[0]) == entry["source_sha256"], "wrong source")
    return matches[0]


def contrast(source, name, parameter, entry):
    tree = parse(source)
    names = name.split(".")
    if len(names) == 2:
        cls, = [c for c in tree.body if isinstance(c, ast.ClassDef) and c.name == names[0]]
        tree = cls
    fn, = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
           and n.name == names[-1]]
    check(fn.lineno == entry["def_line"], "definition line")
    args = fn.args
    pos = args.posonlyargs + args.args
    matched = 0
    for fields, defaults in ((pos[len(pos)-len(args.defaults):], args.defaults),
                             (args.kwonlyargs, args.kw_defaults)):
        for i, a in enumerate(fields):
            if a.arg != parameter:
                continue
            default = defaults[i]
            check(default.lineno == entry["line"] and repr(ast.literal_eval(default)) == entry["default"],
                  "default mismatch")
            defaults[i] = ast.Constant(value=...)
            matched += 1
    check(matched == 1, "ambiguous parameter")
    fn.returns = None
    for a in pos + args.kwonlyargs + [args.vararg, args.kwarg]:
        if a:
            a.annotation = None
    if ast.get_docstring(fn, clean=False) is not None:
        fn.body.pop(0)
    body = ast.Module(body=fn.body, type_ignores=[])
    reads = []
    tests = []
    for node in ast.walk(body):
        if isinstance(node, ast.Name) and node.id == parameter and isinstance(node.ctx, ast.Load):
            reads.append(node.lineno)
        if isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(
                node.ops[0], (ast.Is, ast.IsNot, ast.Eq, ast.NotEq)):
            value = node.comparators[0]
            for lhs, rhs in [(node.left, value), (value, node.left)]:
                if (isinstance(lhs, ast.Name) and lhs.id == parameter and
                        isinstance(rhs, ast.Constant) and rhs.value is None):
                    tests.append(node.lineno)
    return dict(body=digest(ast.dump(body)), masked=digest(ast.dump(fn)),
                reads=sorted(reads), none_comparisons=sorted(tests))


def inspect_case(case, frame, cache, existing):
    result = {}
    pins = endpoints(frame[case["project"]])
    for side, pin in zip(("old", "new"), pins, strict=True):
        entry = case[side]
        check(entry["sha256"] == pin["sha256"], "archive mismatch")
        dest = cache
        if existing and (existing / (pin["sha256"] + ".tar.gz")).exists():
            dest = existing
        data = archive.pinned_bytes(pin, dest)
        source = lookup(data, entry)
        result[side] = contrast(source, case["function"], case["parameter"], entry)
    return result


def summarize(cases, evidence):
    check({x["id"] for x in cases} == evidence.keys(), "incorrect coverage")
    counts = Counter(pairs=len(cases))
    for case in cases:
        row = evidence[case["id"]]
        a, b = row["old"], row["new"]
        same_body = a["body"] == b["body"]
        same_masked = a["masked"] == b["masked"]
        check(not same_masked or (same_body and case["same_shape"]), "inconsistent match")
        counts["same_body"] += same_body
        counts["same_masked_function"] += same_masked
        counts["same_shape_and_body"] += case["same_shape"] and same_body
        counts["either_without_name_read"] += not a["reads"] or not b["reads"]
        counts["either_compares_none"] += bool(a["none_comparisons"] or b["none_comparisons"])
        for side in ("old", "new"):
            rec = row[side]
            counts["without_name_read"] += not rec["reads"]
            if case[side]["default"] == "None":
                counts["none_default"] += 1
                counts["none_default_with_comparison"] += bool(rec["none_comparisons"])
    return dict(counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", nargs="?", type=Path)
    parser.add_argument("--existing", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    cases = json.loads((HERE / "cases.json").read_bytes())[:60]
    if args.cache:
        check(sys.version_info[:2] == (3, 11), "rebuild with Python 3.11")
        frame = load()
        records = {x["id"]: inspect_case(x, frame, args.cache, args.existing) for x in cases}
        if args.write:
            create(SAVE, json.dumps(records, indent=2) + "\n")
        check(records == json.loads(SAVE.read_bytes()), "context replay differs")
    else:
        check(not args.write, "writing requires source archives")
    print(dump(summarize(cases, json.loads(SAVE.read_bytes()))))


if __name__ == "__main__":
    main()
