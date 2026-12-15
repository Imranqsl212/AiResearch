"""Replay only the byte-pinned, inspected examples. Run with python3 -I -B."""
import argparse
import ast
import builtins
import hashlib
import itertools
import json
import operator
from pathlib import Path
import re
import string
from types import MappingProxyType
import typing


ROOT = Path(__file__).resolve().parent
# These hashes bind the small set of reviewed excerpts AND their test data.
PINS = {
    "cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    "provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def checked_data(filename):
    raw = (ROOT / filename).read_bytes()
    check(digest(raw) == PINS[filename], f"file differs from reviewed data: {filename}")
    return json.loads(raw)


def encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def imports(name, globals=None, locals=None, fromlist=(), level=0):
    modules = {m.__name__: m for m in (itertools, operator, re, string, typing)}
    if level or name not in modules:
        raise ImportError(name)
    return modules[name]


def references(case, record):
    # No program supplied by an argument, checkout or model reaches this step.
    names = ("any bool bytes callable enumerate float int isinstance len list map next "
             "str IndexError TypeError ValueError").split()
    safe = {name: getattr(builtins, name) for name in names}
    safe["__import__"] = imports
    for file, variant in zip(case["files"], record["variants"], strict=True):
        check(digest(file.encode()) == variant["file_sha256"], "reviewed excerpt changed")
        tree = ast.parse(file)
        defs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        check(len(defs) == 1 and defs[0].name == case["entry"], "wrong entry")
        if variant["kind"] == "exact":
            upstream = record["sources"][variant["source_index"]]
            fn = "".join(file.splitlines(True)[defs[0].lineno - 1:])
            check(digest(fn.encode()) == upstream["function_sha256"], "function bytes changed")
        namespace = {"__builtins__": MappingProxyType(safe)}
        exec(compile(tree, case["id"], "exec", dont_inherit=True), namespace)
        yield namespace[case["entry"]]


def verify_case(case, record):
    uid = case["id"]
    rows = case["examples"]
    check(case["source"] == record["sources"][0]["source"], f"{uid} locator")
    check(len(case["contracts"]) == len(case["files"]) == 2, f"{uid} contracts")
    for source in record["sources"]:
        notice = (ROOT / record["notice"]).read_bytes()
        check(digest(notice) == source["license_sha256"], f"{uid} notice")
    check(len(rows) >= 9, f"{uid} too few examples")
    check(len({encode(r["input"]) for r in rows}) == len(rows), f"{uid} duplicate input")
    separates = [encode(r["outputs"][0]) != encode(r["outputs"][1]) for r in rows]
    different = sum(separates[1:])
    common = len(rows) - 1 - different
    check(separates[0] and different >= 2 and common >= 2, f"{uid} coverage")
    fns = list(references(case, record))
    explicit = 0
    for index, row in enumerate(rows):
        encoded = encode(row["input"])
        label = f"{uid} row {index}"
        for side, fn in enumerate(fns):
            x = json.loads(encoded)
            args = x if case.get("unpack") else [x]
            got = fn(*args)
            check(encode(got) == encode(row["outputs"][side]),
                  f"{label}, side {side} produced {got!r}")
            # For counterfactuals, both implementations must still support
            # both explicit modes, particularly the original upstream one.
            if "option" in record:
                opt = record["option"]
                for value, want in zip(opt["values"], row["outputs"], strict=True):
                    got = fn(*args, **{opt["name"]: value})
                    check(encode(got) == encode(want), f"{label}, explicit {value!r}")
                    explicit += 1
            check(encode(x) == encoded, f"{label} input changed")
    return dict(id=uid, hidden_separating=different, hidden_common=common,
                default_calls=2 * len(rows), explicit_option_calls=explicit)


def verify():
    cases = checked_data("cases.json")
    provenance = checked_data("provenance.json")
    ids = [case["id"] for case in cases]
    check(ids == list(provenance), "case/provenance ID mismatch")
    results = [verify_case(case, provenance[case["id"]]) for case in cases]
    totals = {key: sum(r[key] for r in results) for key in results[0] if key != "id"}
    totals["visible"] = len(cases)
    totals["repositories"] = len({item["repository"] for item in provenance.values()})
    totals["revisions"] = sum(len(item["sources"]) for item in provenance.values())
    return {"sha256": PINS, "cases": results, "totals": totals}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Compare with verification.json.")
    args = parser.parse_args()
    report = verify()
    if args.check:
        check(json.loads((ROOT / "verification.json").read_bytes()) == report, "receipt mismatch")
    print(json.dumps(report, indent=2))
