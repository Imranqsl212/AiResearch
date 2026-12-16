"""Independent, read-only recount. Run with python3 -I -B path/to/verify.py.

Only parse the archived data and the excerpts. Never import the collector or
execute a test, reference, docstring or fixture. A fixture is a distinct typed
call within a project. Its accepted results are pooled across both excerpts.
Each match reports invocations, distinct revision/node pairs and fixtures.
The *_only counts classify invocations, so a node can occur in several counts.
Group counts include zeros. Per-run matches omit zero counts. Run IDs end in
revision and executed implementation, in that order. All ranks are zero-based.
"""
import argparse
import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
import doctest
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INPUTS = {
    "call_trace/DESIGN.md": "11189c6775464d5d1b6290f7b7cd5e8fe0e905e9959ca0e8b9395f0f711f36ae",
    "trees/references.json": "706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9",
    "trees/suite.py": "254972030ccd7f7d53678295ff4009dfa8678906ab6498699e87e51168998c4f",
    "trees/child.py": "da28b6891bad72e164e797f0c154144496ceb19dd896a0596269905511e283d6",
    "exposure/public_facts.json": "9af20119b345211d710312610420da7ca15f0fedf791647f863891a0ff2a8146",
}
EXAMPLES = {
    "upstream/cases.json": "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
    "upstream/provenance.json": "43a79e1793ca711c36cff6ab22955e2d58710785b3caed320405047bc9e84492",
    "independent/holdout.json": "c800baf5d6a69ff8421c017db54fae86ab57f978394a6b5f73c70f2cb18c8675",
}
POOLS = ("shown", "docs", "visible", "hidden", "override", "independent")


def require(ok, where):
    if not ok:
        raise ValueError(where)


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), "duplicate JSON key")
    return out


def read(name):
    data = (ROOT / name).read_bytes()
    require(sha256(data).hexdigest() == (INPUTS | EXAMPLES)[name], name)
    return json.loads(data, object_pairs_hook=unique)


def digest(obj):
    data = json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return sha256(data.encode()).hexdigest()


def typed(obj):
    """Use JSON arrays as type-tagged trees. Reject unsupported literals."""
    kind = type(obj)
    if kind in (list, tuple):
        value = list(map(typed, obj))
    elif kind is dict and all(type(k) is str for k in obj):
        value = [[k, typed(obj[k])] for k in sorted(obj)]
    elif kind in (type(None), bool, int, str, float):
        value = obj
    else:
        raise TypeError(kind)
    return [kind.__name__, value]


def fingerprint(obj):
    return digest(typed(obj))


def binder(fn):
    """Reconstruct positional-or-keyword binding directly from the AST."""
    params = fn.args
    require(not (params.posonlyargs or params.kwonlyargs or params.vararg or params.kwarg), fn.name)
    names = [p.arg for p in params.args]
    defaults = dict(zip(reversed(names), map(ast.literal_eval, reversed(params.defaults))))

    def bind(args, kwargs):
        require(len(args) <= len(names) and kwargs.keys() <= set(names[len(args):]), fn.name)
        supplied = defaults | kwargs
        return list(args) + [supplied[name] for name in names[len(args):]]

    return bind


def doc_calls(fn, counts, partial):
    """The expression and its displayed result must both be literal."""
    for item in doctest.DocTestParser().get_examples(ast.get_docstring(fn) or ""):
        body = ast.parse(item.source).body
        if len(body) != 1 or not isinstance(body[0], ast.Expr):
            continue
        call = body[0].value
        if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
                and call.func.id == fn.name):
            continue
        counts["target_calls"] += 1
        try:
            require(all(k.arg for k in call.keywords), "docstring keyword expansion")
            args = list(map(ast.literal_eval, call.args))
            kwargs = {k.arg: ast.literal_eval(k.value) for k in call.keywords}
            value = ast.literal_eval(item.want)
        except (SyntaxError, ValueError):
            counts["nonliteral"] += 1
            try:
                first = ast.literal_eval(call.args[0])
            except (IndexError, ValueError):
                continue
            partial.add(fingerprint(first))
            counts["nonliteral_known_first"] += 1
        else:
            counts["literal"] += 1
            yield "docs", args, kwargs, [value]


def task_calls(case, meta, holdout):
    for i, item in enumerate(case["examples"]):
        args = item["input"] if case.get("unpack") else [item["input"]]
        yield "hidden" if i else "shown", args, {}, item["outputs"]
        if "option" in meta:
            opt = meta["option"]
            for v, result in zip(opt["values"], item["outputs"], strict=True):
                yield "override", args, {opt["name"]: v}, [result]
    for item in holdout:
        yield "independent", item["args"], item["kwargs"], item["outputs"]


@dataclass(frozen=True)
class Fixture:
    project: str
    call: str
    bound: str
    first: str


def inventory(cases, meta, holdout):
    pools, partial = {}, defaultdict(set)
    counts, distinct = [Counter(), Counter()], defaultdict(set)
    for case in cases:
        uid = case["id"]
        candidates = list(task_calls(case, meta[uid], holdout[uid]))
        binders = []
        for m, text in enumerate(case["files"]):
            require(sha256(text.encode()).hexdigest() == meta[uid]["variants"][m]["file_sha256"], uid)
            fn, = [f for f in ast.parse(text).body
                   if isinstance(f, ast.FunctionDef) and f.name == case["entry"]]
            binders.append(binder(fn))
            candidates.extend(doc_calls(fn, counts[m], partial[uid]))
        # Bind the same union of visible calls under each *executed* implementation.
        for m, bind in enumerate(binders):
            pools[uid, m] = table = {name: defaultdict(set) for name in POOLS}
            for kind, args, kwargs, outputs in candidates:
                values = bind(args, kwargs)
                f = Fixture(uid, fingerprint([args, kwargs]), fingerprint(values), fingerprint(values[0]))
                table[kind][f].update(map(fingerprint, outputs))
                if kind in ("shown", "docs"):
                    table["visible"][f].update(table[kind][f])
            for group, fixtures in table.items():
                distinct[group].update((uid, f.call) for f in fixtures)
    return pools, partial, {"doc_sites_by_source": counts,
                            "distinct_calls": {k: len(v) for k, v in distinct.items()}}


def validate_pair(pair, ref, label):
    """Check every sorted node, including the absence of calls on other tests."""
    require(set(pair) == {"observed", "wrapped"} and ref["status"] == "ok", label)
    plain, wrapped = pair["observed"], pair["wrapped"]
    require(plain["module"] == ref["module"] != wrapped["module"], label + " module")
    tests = ref["tests"]
    called = {str(i) for i, k in enumerate(sorted(tests)) if tests[k]["called"]}
    for part in pair.values():
        require(set(part) == {"module", "tests", "calls"} and re.fullmatch("[0-9a-f]{64}", part["module"])
                and part["tests"] == digest(tests) and set(part["calls"]) == called, label + " tests")
    for node in called:
        a, b = plain["calls"][node], wrapped["calls"][node]
        where = f"{label} node {node}"
        require(a and len(a) == len(b), where)
        for original, row in zip(a, b, strict=True):
            fields = {"bound", "first", "first_type", "opaque", "end"}
            extra = {"call", "call_opaque"}
            if row["end"] == "return":
                fields.update(("value", "result_opaque"))
            else:
                require(row["end"] == "raise" and row["raised"], where)
                extra.add("raised")
            require(set(original) == fields and set(row) == fields | extra
                    and all(row[k] == original[k] for k in fields), where + " profile")
            require(row["opaque"] == row["call_opaque"] and (row["first"] or row["opaque"]), where)
            for field in ("opaque", "result_opaque"):
                tags = row.get(field, [])
                require(tags == sorted(set(tags)) and all(isinstance(t, str) and t for t in tags), where)
            for k in ("bound", "call", "first", "value"):
                if k in row and not (k == "first" and row[k] is None):
                    require(re.fullmatch("[0-9a-f]{64}", row[k]), where + " hash")
    return wrapped["calls"]


def check_static(label, static, calls, checks):
    """Match triples one-to-one within the same release test. Keep extra visits."""
    require(static.keys() == calls.keys(), label + " static coverage")
    for node, (kind, facts) in static.items():
        if kind not in ("direct", "marker_derived", "helper"):
            require(not any("call" in f for f in facts), label + " unclassified static triple")
            continue
        counter = checks["categories"][kind]
        counter["nodes"] += 1
        counter["triples"] += len(facts)
        remaining = Counter((r["call"], r["first"], r["value"]) for r in facts)
        for i, row in enumerate(calls[node]):
            key = row["call"], row["first"], row.get("value")
            if remaining[key] and not row["opaque"] and not row.get("result_opaque"):
                remaining[key] -= 1
                counter["matched"] += 1
            else:
                checks["extra_invocations"].append([label, int(node), i])
        if remaining.total():
            checks["missing"].append([label, int(node), remaining.total()])


class Matches:
    def __init__(self):
        self.calls = 0
        self.nodes = set()
        self.fixtures = set()

    def record(self, node, candidates):
        if candidates:
            self.calls += 1
            self.nodes.add(node)
            self.fixtures.update((f.project, f.call) for f in candidates)

    def counts(self):
        return {"calls": self.calls, "nodes": len(self.nodes), "fixtures": len(self.fixtures)}


def compare(events, pools, group):
    metrics = defaultdict(Matches)
    for node, uid, mode, row in events:
        table = pools[uid, mode][group]
        first = {f for f in table if row["first"] == f.first}
        metrics["first"].record(node, first)
        for field in ("call", "bound"):
            inputs = {f for f in table if row[field] == getattr(f, field) and not row["opaque"]}
            require(inputs <= first, "matching input with inconsistent first argument")
            triples = {f for f in inputs if row["end"] == "return" and not row["result_opaque"]
                       and row["value"] in table[f]}
            metrics[field + "_input"].record(node, inputs)
            metrics[field + "_triple"].record(node, triples)
            metrics[field + "_input_only"].record(node, inputs if not triples else set())
            metrics[field + "_first_only"].record(node, first if not inputs else set())
    return {name: metric.counts() for name, metric in metrics.items()}


def summarize(events, selected, partial):
    counts = Counter()
    nodes = defaultdict(set)
    for node, uid, _, row in events:
        flags = ["invoked", row["end"]]
        if row["opaque"]:
            flags.append("opaque_input")
        elif row["end"] == "return" and not row["result_opaque"]:
            flags.append("literal_return")
        if row["first"] is None:
            flags.append("opaque_first")
        if row.get("result_opaque"):
            flags.append("opaque_output")
        if row["first"] in partial[uid]:
            flags.append("nonliteral_doc_first")
        for flag in flags:
            counts[flag] += 1
            nodes[flag].add(node)
    return {"selected_nodes": selected,
            "events": {k: {"calls": counts[k], "nodes": len(nodes[k])} for k in
                       ("invoked", "return", "literal_return", "raise", "opaque_input", "opaque_first",
                        "opaque_output", "nonliteral_doc_first")}}


def recount(path):
    data = path.read_bytes()
    trace = json.loads(gzip.decompress(data), object_pairs_hook=unique)
    sources = {name: sha256((HERE / name).read_bytes()).hexdigest()
               for name in ("child.py", "fingerprints.py")}
    require(set(trace) == {"inputs", "sources", "runs"} and trace["inputs"] == INPUTS
            and trace["sources"] == sources, "collector manifest")
    cases = read("upstream/cases.json")
    meta = read("upstream/provenance.json")
    holdout = read("independent/holdout.json")
    refs, facts = read("trees/references.json"), read("exposure/public_facts.json")
    require(set(refs) == {f"{u}-{i}" for u, m in meta.items() for i in range(len(m["sources"]))},
            "reference revisions")
    require(set(trace["runs"]) == {f"{r}-{m}" for r in refs for m in (0, 1)}, "paired runs")
    pools, partial, sizes = inventory(cases, meta, holdout)
    checks = {"categories": defaultdict(Counter), "missing": [], "extra_invocations": []}
    groups, selected, runs = defaultdict(list), Counter(), {}
    for revision, versions in refs.items():
        uid, index = revision.split("-")
        release = int(index)
        source = meta[uid]["sources"][release]
        require(versions[release]["module"] == source["module_sha256"], revision)
        runner = "pytest" if revision in facts else "doctest"
        names = sorted(versions[release]["tests"])
        if runner == "pytest":
            require(digest(names) == facts[revision]["nodes_sha256"], revision + " node ranks")
        else:
            entry = next(c["entry"] for c in cases if c["id"] == uid)
            require(set(names) == {f"{source['path']}::{entry}::{i+1}" for i in range(len(names))},
                    revision + " doctest IDs")
        for mode, ref in enumerate(versions):
            label = f"{revision}-{mode}"
            require(sorted(ref["tests"]) == names, label + " node names")
            calls = validate_pair(trace["runs"][label], ref, label)
            behavior = "release" if mode == release else "alternate"
            if behavior == "release":
                require(all(t["result"] == "passed" for t in ref["tests"].values()), label)
                if runner == "pytest":
                    check_static(revision, facts[revision]["called"], calls, checks)
            events = [((revision, n), uid, mode, row) for n, rows in calls.items() for row in rows]
            key = runner + "/" + behavior
            selected[key] += len(names)
            groups[key].extend(events)
            nonzero = {}
            for group in POOLS:
                matches = compare(events, pools, group)
                if matches["first"]["calls"]:
                    nonzero[group] = {k: v for k, v in matches.items() if v["calls"]}
            runs[label] = {"group": key, "matches": nonzero, **summarize(events, len(names), partial)}
    totals = {key: {**summarize(events, selected[key], partial),
                    "matches": {group: compare(events, pools, group) for group in POOLS}}
              for key, events in groups.items()}
    return {"archive_sha256": sha256(data).hexdigest(), "inventory": sizes, "static": checks,
            "groups": totals, "runs": runs}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--path", type=Path, default=HERE / "calls.json.gz")
    result = recount(parser.parse_args().path)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    if result["static"]["missing"]:
        raise SystemExit("unmatched static triples")
