"""Check both HTTPX encoder definitions and reconstruct the selected Starlette patch.

Read data as syntax only. Neither the projects nor the expressions are executed.
"""
import argparse
import ast
import csv
import hashlib
import json
from pathlib import Path

if __package__:
    from .fetch_sources import CONTEXT
else:
    from fetch_sources import CONTEXT


def require(condition, description):
    if not condition:
        raise ValueError(description)


def load_sources(folder):
    sources = {}
    for row in CONTEXT:
        raw = (folder / (row["name"] + ".txt")).read_bytes()
        blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
        require(blob == row["blob"], row["name"])
        sources[row["name"]] = raw.decode("utf-8")
    return sources


def options(source):
    tree = ast.parse(source)
    require(any(isinstance(n, ast.ImportFrom) and n.module == "json" and
                any(a.name == "dumps" and a.asname == "json_dumps" for a in n.names)
                for n in tree.body), "json import")
    fn, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "encode_json"]
    assignment, = [n for n in fn.body if isinstance(n, ast.Assign) and
                   any(isinstance(t, ast.Name) and t.id == "body" for t in n.targets)]
    outer = assignment.value
    require(outer.func.attr == "encode" and len(outer.args) == 1 and
            ast.literal_eval(outer.args[0]) == "utf-8" and not outer.keywords, "UTF-8")
    call = outer.func.value
    require(call.func.id == "json_dumps" and len(call.args) == 1 and call.args[0].id == "json",
            "encoder input")
    return {k.arg: ast.literal_eval(k.value) for k in call.keywords}


def assertion(source, line):
    tree = ast.parse(source)
    stmt, = [n for n in ast.walk(tree) if isinstance(n, ast.Assert) and n.lineno == line]
    require(len(stmt.test.ops) == 1 and isinstance(stmt.test.ops[0], ast.Eq), "equality")
    expected = ast.literal_eval(stmt.test.comparators[0])
    if isinstance(expected, dict):
        require(set(expected) == {"body"}, "echo")
        expected = expected["body"]
    call, = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and
             line - 2 <= n.lineno < line and ast.unparse(n.func) == "client.post"]
    payload, = [ast.literal_eval(k.value) for k in call.keywords if k.arg == "json"]
    return payload, expected.encode("utf-8")


def analyze(folder, out):
    data = load_sources(folder)
    policies = {name: options(data[name]) for name in ("legacy", "compact")}
    require(policies == {"legacy": {}, "compact": dict(ensure_ascii=False,
            separators=(",", ":"), allow_nan=False)}, "Unexpected HTTPX options")
    rows = []
    for stem in ("wsgi", "requests"):
        before, after = (data[x + "-" + stem] for x in ("before", "after"))
        for line, (old, new) in enumerate(zip(before.splitlines(), after.splitlines(), strict=True), 1):
            if old == new:
                continue
            obj, first = assertion(before, line)
            other, second = assertion(after, line)
            require(obj == other, "changed input")
            row = dict(file=stem, line=line, input_sha256=hashlib.sha256(
                json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest())
            for label, opts in policies.items():
                output = json.dumps(obj, **opts).encode("utf-8")
                row[label + "_matches_before"] = int(output == first)
                row[label + "_matches_after"] = int(output == second)
            rows.append(row)
    require(bool(rows), "no changed assertions")
    out.mkdir(parents=True, exist_ok=True)
    for name, records in (("patch", rows), ("sources", CONTEXT)):
        with (out / (name + ".csv")).open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
    print("Verified both encoders.", len(rows), "edited checks,",
          len(set(r["input_sha256"] for r in rows)), "distinct inputs.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("context", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    analyze(args.context, args.out)
