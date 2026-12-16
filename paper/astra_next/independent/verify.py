"""Replay only reviewed upstream functions, optionally checking full source files."""

import argparse
import ast
import hashlib
import inspect
import json
import runpy
from copy import deepcopy
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE.parent / "upstream"
LOCKS = {
    UPSTREAM / "cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    UPSTREAM / "provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
    HERE / "sources.json": "5bb55533116fe5b796e2260c5c3bf84b55622930eb6e522f7a8818bf8d97a7c6",
}
properties = runpy.run_path(str(HERE / "properties.py"))
require, same = properties["require"], properties["same"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique_keys(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "repeated JSON key")
    return result


def canonical(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":"))


def load(path):
    data = path.read_bytes()
    if path in LOCKS:
        require(digest(data) == LOCKS[path], f"unexpected bytes in {path}")
    obj = json.loads(data, object_pairs_hook=unique_keys)
    canonical(obj)  # Reject non-finite numbers.
    return obj


def materialize(cache, relative, sha, download):
    path = cache / relative
    if download and not path.exists():
        with urlopen(f"https://raw.githubusercontent.com/{relative}", timeout=30) as response:
            data = response.read(3_000_000)
        require(digest(data) == sha, f"download mismatch for {relative}")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as target:
            target.write(data)
    else:
        data = path.read_bytes()
        require(digest(data) == sha, f"cache mismatch for {relative}")
    return data


def span(raw, lines):
    start, end = lines
    parts = raw.splitlines(keepends=True)
    require(1 <= start <= end <= len(parts), "line span outside file")
    return b"".join(parts[start - 1:end])


def check_evidence(record, anchors, options):
    for anchor in anchors.values():
        snap = record["sources"][anchor["source_index"]]
        repo, rev, path = record["repository"], snap["revision"], anchor["path"]
        first, last = anchor["lines"]
        url = f"https://github.com/{repo}/blob/{rev}/{path}#L{first}-L{last}"
        require(url == anchor["url"], f"bad evidence link {url}")
        if options.evidence:
            cache = options.modules if path == snap["path"] else options.evidence
            raw = materialize(cache, f"{repo}/{rev}/{path}", anchor["sha256"], options.download)
            require(digest(span(raw, anchor["lines"])) == anchor["span_sha256"], url)


def originals(case, record, options):
    """Only exact releases can reach compile. Counterfactuals are parsed as data."""
    targets = []
    functions = {}
    for side, (source, meta) in enumerate(zip(case["files"], record["variants"], strict=True)):
        require(digest(source.encode()) == meta["file_sha256"], case["id"])
        definitions = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef)]
        require(len(definitions) == 1 and definitions[0].name == case["entry"], case["id"])
        node = definitions[0]
        names = [a.arg for a in node.args.args]
        defaults = list(map(ast.literal_eval, node.args.defaults))
        targets.append([names, defaults])
        if meta["kind"] != "exact":
            require(meta["kind"] == "counterfactual_default" and side == 1, case["id"])
            continue
        index = meta["source_index"]
        snap = record["sources"][index]
        raw = source.encode()
        fragment = span(raw, [node.lineno, node.end_lineno])
        require(digest(fragment) == snap["function_sha256"], f"function mismatch {case['id']}")
        if options.modules:
            relative = f"{record['repository']}/{snap['revision']}/{snap['path']}"
            module = materialize(options.modules, relative, snap["module_sha256"], options.download)
            require(span(module, snap["lines"]) == fragment, relative)
        namespace = {}
        exec(compile(raw, snap["source"], "exec", dont_inherit=True), namespace)
        functions[index] = namespace[case["entry"]]
    require(len(targets) == 2 and len(functions) == len(record["sources"]), case["id"])
    expected = deepcopy(targets[0])
    if option := record.get("option"):
        names, defaults = expected
        i = names.index(option["name"]) - len(names) + len(defaults)
        require(i >= 0 and same(defaults[i], option["values"][0]), case["id"])
        defaults[i] = option["values"][1]
    require(same(expected, targets[1]), f"parameter mismatch {case['id']}")
    return functions


def check_rows(case, record, rows, evidence, functions):
    option = record.get("option")
    original_kwargs = [{}]
    if option:
        original_kwargs += [{option["name"]: v} for v in option["values"]]
    used = set()
    for example in case["examples"]:
        args = example["input"] if case.get("unpack") else [example["input"]]
        used.update(canonical([args, kwargs]) for kwargs in original_kwargs)
    require({r["origin"] for r in rows} == set(evidence["origins"]), case["id"])
    seen_options = set()
    counts = dict(default_different=0, default_same=0, keyword_same=0, source_calls=0)
    for number, row in enumerate(rows, 1):
        where = f"{case['id']} row {number}"
        args, kwargs = row["args"], row["kwargs"]
        call = canonical([args, kwargs])
        require(call not in used, f"{where}: repeated call")
        used.add(call)
        if kwargs:
            if option:
                seen_options.add(canonical(kwargs[option["name"]]))
            counts["keyword_same"] += 1
        elif same(*row["outputs"]):
            counts["default_same"] += 1
        else:
            counts["default_different"] += 1
        observed = {}
        for side, label in enumerate(row["outputs"]):
            index = record["variants"][side]["source_index"]
            function = functions[index]
            signature = inspect.signature(function)
            signature.bind(*args, **kwargs)
            actual = dict(kwargs)
            if option and side == 1:
                # Represent a changed default by invoking the unchanged release
                # with that option. An explicit caller choice always wins.
                actual.setdefault(option["name"], option["values"][1])
            signature.bind(*args, **actual)
            key = canonical([index, actual])
            if key not in observed:
                observed[key] = function(*deepcopy(args), **actual)
                counts["source_calls"] += 1
            require(same(observed[key], label),
                    f"{where} side {side}: expected {label!r}, observed {observed[key]!r}")
    if option:
        require(set(map(canonical, option["values"])) <= seen_options, f"{case['id']}: overrides")
    require(counts["default_same"] and counts["default_different"], case["id"])
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare the archived receipt")
    parser.add_argument("--modules", type=Path, help="pinned module cache")
    parser.add_argument("--evidence", type=Path, help="pinned test and documentation cache")
    parser.add_argument("--download", action="store_true", help="fetch missing files in both caches")
    options = parser.parse_args()
    if options.evidence and not options.modules:
        parser.error("--evidence also needs --modules")
    if options.download and not (options.modules and options.evidence):
        parser.error("--download needs --modules and --evidence")

    data = load(HERE / "holdout.json")
    properties["check"](data)
    cases = load(UPSTREAM / "cases.json")
    records = load(UPSTREAM / "provenance.json")
    sources = load(HERE / "sources.json")
    require(len(cases) == len(data) and {case["id"] for case in cases} ==
            set(data) == set(records) == set(sources), "inconsistent task sets")
    counts = {}
    for case in cases:
        name = case["id"]
        check_evidence(records[name], sources[name]["anchors"], options)
        functions = originals(case, records[name], options)
        counts[name] = check_rows(case, records[name], data[name], sources[name], functions)
    report = {
        "human_review": "pending",
        "sha256": {path.name: digest(path.read_bytes()) for path in
                   [*LOCKS, HERE / "holdout.json", HERE / "properties.py", HERE / "verify.py"]},
        "anchors": sum(len(source["anchors"]) for source in sources.values()),
        "exact_functions": sum(len(rec["sources"]) for rec in records.values()),
        "probes": sum(map(len, data.values())),
        "labels": 2 * sum(map(len, data.values())),
        "totals": {k: sum(item[k] for item in counts.values()) for k in counts["U01"]},
        "cases": counts,
    }
    if options.check:
        require(canonical(load(HERE / "verification.json")) == canonical(report), "receipt mismatch")
        print(f"Verified {report['labels']} labels and {report['totals']['source_calls']} source calls.")
        if options.modules:
            print(f"Checked {report['exact_functions']} pinned source modules.")
        if options.evidence:
            print(f"Checked {report['anchors']} pinned evidence spans.")
    else:
        print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
