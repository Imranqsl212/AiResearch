"""Independent restricted-domain oracles for six authored library adapters.

Only the pinned authored adapters are executed. No trial artifacts are read.
"""
from collections import Counter
from hashlib import sha256
from itertools import product, permutations
import json
from pathlib import Path
import runpy
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
ADAPTER = HERE.parent / "lab/corpus.py"
PIN = "b523da71ac7c7b2480d1097c696614aa5daeb00d474d345ce5fef43284c48ba1"


def cases():
    if sha256(ADAPTER.read_bytes()).hexdigest() != PIN:
        raise ValueError("Review changed adapter source before execution")
    return runpy.run_path(str(ADAPTER))["CASES"]


def expected(task, x, a):
    if task == "emit":
        if type(x) is int:
            return str(x)
        if not (isinstance(x, dict) and all(k.isascii() and k.isalnum() for k in x)):
            raise ValueError("Restricted oracle supports only alphanumeric ASCII keys and integers")
        order = sorted(x) if a else list(x)
        return "{" + ", ".join('"' + k + '": ' + expected(task, x[k], a) for k in order) + "}"
    if task == "totals":
        return [sum(x[:stop]) for stop in range(0 if a else 1, len(x)+1)]
    if task == "row":
        def field(s):
            if a or (not s and len(x) == 1) or any(c in s for c in ',\r\n"'):
                return '"' + s.replace('"', '""') + '"'
            return s
        return ",".join(map(field, x)) + "\r\n"
    if task == "count":
        return sum(v is not None and (not a or v not in x[:i]) for i, v in enumerate(x))
    if task == "middle":
        return sorted(x)[(len(x)-1)//2 if a else len(x)//2]
    if task == "ranks":
        vals = set(x) if a else x
        return [float(1 + sum(other < v for other in vals)) for v in x]
    raise KeyError(task)


def generated(task):
    if task == "emit":
        for keys in permutations("cAb9"):
            yield {k: ({"z": 1, "a": -2} if i == 1 else i) for i, k in enumerate(keys)}
        return
    if task == "row":
        values = ["", "q", "x,y", '"', "A\nB", "\r", "é"]
        sizes = range(4)
    else:
        values = [-1, 0, 2] + ([None] if task == "count" else [])
        sizes = range(1 if task == "middle" else 0, 5)
    for size in sizes:
        for row in product(values, repeat=size):
            yield list(row)


def execute():
    import numpy
    import pandas
    tasks = {}
    for case in cases():
        functions = []
        for side in (0, 1):
            ns = {}
            exec(case.program(side), ns)
            functions.append(ns["transform"])
        stats = Counter()
        seen = set()
        for kind, rows in (("fixture", case.fixtures),
                           ("additional", ((v, None, None) for v in generated(case.task)))):
            for value, left, right in rows:
                key = json.dumps(value, sort_keys=False)
                if kind == "additional" and key in seen:
                    continue
                if key in seen:
                    raise ValueError("Duplicate fixture")
                seen.add(key)
                truth = tuple(expected(case.task, value, side == 0) for side in (0, 1))
                if kind == "fixture" and truth != (left, right):
                    raise ValueError((case.task, value, "literal mismatch"))
                if not stats and truth[0] == truth[1]:
                    raise ValueError("First diagnostic input is ambiguous")
                actual = tuple(f(value) for f in functions)
                if actual != truth or any(type(u) != type(v) for u,v in zip(actual,truth)):
                    raise ValueError((case.task, value, actual, truth))
                stats[kind+"_inputs"] += 1
                stats[kind+"_separating"] += int(truth[0] != truth[1])
        tasks[case.task] = dict(stats)
    if set(tasks) != {"count", "emit", "middle", "ranks", "row", "totals"}:
        raise ValueError("Unexpected roster")
    return {"source_sha256":PIN, "runtime":{"python":sys.version.split()[0], "numpy":numpy.__version__,
            "pandas":pandas.__version__, "sqlite":sqlite3.sqlite_version}, "tasks":tasks,
            "totals":{k:sum(t[k] for t in tasks.values()) for k in next(iter(tasks.values()))},
            "sides_per_input":2, "mismatches":0}


if __name__ == "__main__":
    result = execute()
    if sys.argv[1:] == ["--check"]:
        saved = json.loads((HERE / "checks.json").read_bytes())
        if any(saved.get(k) != v for k,v in result.items() if k != "runtime"):
            raise ValueError("Reference totals changed")
    elif sys.argv[1:]:
        raise SystemExit("Use --check or no arguments")
    print(json.dumps(result, indent=2))
