"""Check selected historical upstream suites for four migration tasks."""
import argparse
from functools import lru_cache
import json
from pathlib import Path

from ..record import check, digest
from .runner import HERE, execute
from .source import UIDS, insert, key, original, records, selectors, tree

REFERENCES = HERE / "references.json"
PINS = HERE / "bindings.json"


def dispatch(root, uid, index, source, debug=False):
    """Insert an already reviewed def into a private copy and run the installed tests."""
    files, parts = tree(Path(root).resolve(), uid, index)
    module = insert(parts, source)
    task = records()[uid]
    options = dict(uid=uid, path=task["path"], entry=task["entry"], tests=selectors(uid, index),
                   core=None, debug=debug,
                   original=original(uid, index).decode() if uid == "M04" else None)
    result = execute(Path(root), files, module, options)
    return dict(module=digest(module), **result)


def references(root, debug=False):
    """The only inputs to this command are the two verified upstream bodies."""
    rows = {}
    for uid in UIDS:
        for index in (0, 1):
            name = key(uid, index)
            rows[name] = []
            for side in (0, 1):
                result = dispatch(root, uid, index, original(uid, side), debug=debug)
                print(name, side, result["status"], len(result["tests"]), "nodes",
                      sum(t["called"] for t in result["tests"].values()), "calling nodes",
                      sum(t["result"] == "failed" for t in result["tests"].values()), "failures",
                      flush=True)
                rows[name].append(result)
    return rows


def expected_nodes(uid, index):
    nodes = set(selectors(uid, index))
    if uid == "M04":
        # Use the installed function's docstring even after a replacement.
        import ast
        import doctest
        doc = ast.get_docstring(ast.parse(original(uid, index)).body[0])
        n = len(doctest.DocTestParser().get_examples(doc))
        check(n == (7, 5)[index], "unexpected installed doctests")
        nodes.update(f"tabulate.py::_isnumber::{i + 1}" for i in range(n))
    return nodes


def complete(result, nodes):
    if not isinstance(result, dict) or result.get("status") != "ok":
        return False
    tests = result.get("tests")
    return (isinstance(tests, dict) and tests.keys() == nodes and
            all(isinstance(t, dict) and type(t.get("called")) is bool and
                t.get("result") in ("passed", "failed") for t in tests.values()))


def allowed(pair, result):
    if not complete(result, pair[0]["tests"].keys()):
        return [False, False]
    return [all(t["result"] != "passed" or result["tests"][node]["result"] == "passed"
                for node, t in ref["tests"].items()) for ref in pair]


def label(uid, start, result):
    """Return [old, new] compatibility by inclusion of all passing selected tests."""
    return allowed(verified()[key(uid, start)], result)


def summarize(rows):
    check(set(rows) == {key(u, i) for u in UIDS for i in (0, 1)}, "missing installation")
    by_revision = {}
    for uid in UIDS:
        for start in (0, 1):
            name = key(uid, start)
            pair = rows[name]
            nodes = expected_nodes(uid, start)
            check(len(pair) == 2 and all(complete(r, nodes) for r in pair), "incomplete matrix")
            check(pair[start]["module"] == records()[uid]["versions"][start]["module_sha256"],
                  "installed module changed")
            check(pair[0]["module"] != pair[1]["module"], "identical splices")
            called = different = 0
            for node in nodes:
                x = pair[start]["tests"][node]
                y = pair[1 - start]["tests"][node]
                check(x["result"] == "passed", "original installation fails")
                control = uid == "M03" and node.endswith(("::test_parse", "::test_render"))
                check(x["called"] == y["called"] == (not control), "target coverage changed")
                check(x["called"] or y["result"] == "passed", "unrelated regression")
                called += int(x["called"])
                different += int(x["result"] != y["result"])
            check(called > 0 and all(allowed(pair, pair[i])[i] for i in (0, 1)), "untested target")
            by_revision[name] = dict(nodes=len(nodes), called=called, different=different,
                                     both_called_passed=called - different)
    counts = {k: sum(r[k] for r in by_revision.values()) for k in next(iter(by_revision.values()))}
    return dict(by_revision=by_revision, counts=counts)


def dependencies():
    paths = [
        "compat_tree/__init__.py", "compat_tree/child.py", "compat_tree/runner.py",
        "compat_tree/source.py", "compat_tree/suite.py", "compat_tree/requirements.txt",
        "compat_tree/references.json", "trees/child.py", "trees/acquire.py",
        "upstream/splice.py", "record.py", "migrations/sources.py",
        "migrations/spec.json", "migrations/snapshots.json",
    ]
    return {p: digest((HERE.parent / p).read_bytes()) for p in paths}


def audit(root, rows):
    """Hash every staged file and check insertion by independent byte replacement."""
    staged = {}
    for uid in UIDS:
        for index in (0, 1):
            files, parts = tree(Path(root).resolve(), uid, index)
            name = key(uid, index)
            module = files[records()[uid]["path"]]
            old = original(uid, index)
            check(module.count(old) == 1, "ambiguous byte replacement")
            for side, result in enumerate(rows[name]):
                source = original(uid, side)
                swapped = module.replace(old, source, 1)
                check(swapped == insert(parts, source) and digest(swapped) == result["module"],
                      "independent splice mismatch")
            staged[name] = dict(files=len(files), sha256=digest(
                "".join(f"{digest(data)}  {p}\n" for p, data in sorted(files.items()))))
    return staged


@lru_cache(maxsize=1)
def verified():
    pins = json.loads(PINS.read_bytes())
    check(dependencies() == pins["sha256"], "source or receipts changed")
    rows = json.loads(REFERENCES.read_bytes())
    check(summarize(rows) == pins["summary"], "unexpected reference results")
    check(set(pins["staged"]) == set(rows), "incomplete checkout audit")
    return rows


def verify(root=None, execute_isolated=False, debug=False):
    check(root or not execute_isolated, "provide --cache for execution")
    check(execute_isolated or not debug, "--debug requires --execute-isolated")
    rows = verified()
    if root:
        check(json.loads(PINS.read_bytes())["staged"] == audit(root, rows), "staged sources changed")
    if execute_isolated:
        check(references(root, debug) == rows, "upstream suite outcome changed")
    return summarize(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="recheck source archives without executing them")
    parser.add_argument("--execute-isolated", action="store_true", help="also rerun all 16 references")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()
    print(json.dumps(verify(args.cache, args.execute_isolated, args.debug), indent=2))
