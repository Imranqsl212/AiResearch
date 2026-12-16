"""Collect selected upstream tests serially, or replay the compact records offline."""

import argparse
import json
from pathlib import Path

from .fixtures import HERE, PINS, canonical, digest, fixtures, require

RECEIPT = HERE / "integration.json"


def compact(result, refs, source, module):
    tests = result["tests"]
    require(result["status"] == "ok" and tests.keys() == refs[0]["tests"].keys()
            == refs[1]["tests"].keys(), "incomplete tree run")
    require(all(t["result"] in ("passed", "failed") and type(t["called"]) is bool
                for t in tests.values()), "unexpected node outcome")
    return {
        "file": digest(source),
        "module": digest(module),
        "failed": [i for i, name in enumerate(sorted(tests)) if tests[name]["result"] == "failed"],
        "called": [i for i, name in enumerate(sorted(tests)) if tests[name]["called"]],
        "result": digest(canonical(result)),
    }


def acceptance(item, refs, source):
    """Recover all node results and check the required-pass rule independently."""
    from ..trees.check import allowed
    require(item["file"] == digest(source), "wrong program for receipt")
    names = sorted(refs[0]["tests"])
    require(set(names) == refs[1]["tests"].keys(), "different reference nodes")
    require(set(item) == {"file", "module", "failed", "called", "result"}, "receipt fields")
    for key in ("failed", "called"):
        positions = item[key]
        require(positions == sorted(set(positions)) and
                all(type(i) is int and 0 <= i < len(names) for i in positions), "node positions")
    tests = {name: {"called": i in item["called"],
                    "result": "failed" if i in item["failed"] else "passed"}
             for i, name in enumerate(names)}
    result = {"status": "ok", "tests": tests}
    require(item["result"] == digest(canonical(result)), "node replay differs")
    passed = {name for name, t in tests.items() if t["result"] == "passed"}
    required = [{name for name, t in ref["tests"].items() if t["result"] == "passed"}
                for ref in refs]
    agree = [nodes <= passed for nodes in required]
    require(agree == allowed(refs, result), "different upstream rule")
    return agree


def collect(cache, subset=None):
    """This optional path requires the already populated macOS reference environment."""
    cases, records, _, _, matrix = fixtures()
    from .edits import edits
    from ..trees import suite
    rows = {}
    for revision, refs in sorted(matrix.items()):
        uid, index = revision.split("-")
        index = int(index)
        rows[revision] = {}
        for target in (0, 1):
            for name, source in edits(cases[uid], records[uid], target).items():
                key = f"{target}/{name}"
                if subset is not None and (uid, key) not in subset:
                    continue
                module = suite.candidate(cache, uid, index, source)
                result = suite.dispatch(cache, uid, index, module)
                item = compact(result, refs, source, module)
                acceptance(item, refs, source)
                if name == "other_reference":
                    ref = refs[1 - target]
                    require(ref == dict(module=item["module"], **result), "reference replay changed")
                rows[revision][key] = item
        suite.tree.cache_clear()
        print(revision, len(rows[revision]), "completed", flush=True)
    return {"pins": PINS, "revisions": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path, help="existing offline macOS tree cache")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--record", action="store_true", help="create the first receipt")
    group.add_argument("--survivors", action="store_true", help="repeat only surviving edits")
    args = parser.parse_args()
    require(not (args.record and RECEIPT.exists()), "a receipt already exists")
    subset = None
    if args.survivors:
        from .audit import audit
        subset = {(r["uid"], f"{r['target']}/{r['name']}") for r in audit()["rows"]
                  if r["passes"]["joint_any"]}
    result = collect(args.cache.resolve(), subset)
    if args.record:
        with RECEIPT.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    expected = json.loads(RECEIPT.read_bytes())
    if subset is not None:
        for revision, tests in expected["revisions"].items():
            expected["revisions"][revision] = {
                k: v for k, v in tests.items() if (revision.split("-")[0], k) in subset}
    require(canonical(result) == canonical(expected), "replay differs")
    print("Matched", sum(map(len, result["revisions"].values())), "selected project runs.")


if __name__ == "__main__":
    main()
