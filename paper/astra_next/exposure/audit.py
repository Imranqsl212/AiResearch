"""Static census of distinct fixtures, documentation, and matched request displays."""
import ast
from collections import Counter

from . import ROOT, digest, dump, parse, require
from .fixtures import align_fixtures, anchor_spans, fixtures, summarize_sources
from .prompts import audit_plans
from .public import inspect_public


INPUTS = (
    "upstream/cases.json", "upstream/provenance.json", "independent/holdout.json",
    "independent/sources.json", "independent/verification.json", "trees/references.json",
    "module_scope/source.json", "suite_strength/witnesses.json", "suite_strength/supplement.json",
    "record.py", "transfer/checks.py", "trees/suite.py", "trees/child.py", "trees/check.py",
    "trees/tree_index.json", "exposure/public_facts.json",
)


def boolean_case(case, data):
    """The explicit source rule lowercases ASCII strings before membership tests."""
    rows = {}
    for source in case["files"]:
        evidence = {}
        for node in ast.walk(ast.parse(source)):
            if (isinstance(node, ast.Compare) and ast.unparse(node.left) == "value.lower()" and
                    isinstance(node.ops[0], (ast.Eq, ast.In))):
                token = ast.literal_eval(node.comparators[0])
                for s in token if isinstance(token, tuple) else (token,):
                    evidence.setdefault(s, []).append(node.lineno)
        require(not rows or rows == evidence, "different spelling rules")
        rows = evidence
    shown = case["examples"][0]["input"].lower()
    hit = {}
    for key, (args, kw, outputs) in data.items():
        if not key.startswith("independent/"):
            continue
        token = args[0]
        if isinstance(token, str):
            require(token.isascii() and token.lower() in rows, "unlisted Boolean spelling")
            hit[key] = dict(token=token.lower(), lines=rows[token.lower()],
                            displayed_after_lower=token.lower() == shown,
                            separates=dump(outputs[0]) != dump(outputs[1]))
    return hit


def build(archives=None):
    raw = {name: (ROOT / name).read_bytes() for name in INPUTS}
    hashes = {name: digest(data) for name, data in raw.items()}
    inputs = {name: parse(data) for name, data in raw.items() if name.endswith(".json")}
    cases = {c["id"]: c for c in inputs["upstream/cases.json"]}
    records = inputs["upstream/provenance.json"]
    holdout = inputs["independent/holdout.json"]
    modules = inputs["module_scope/source.json"]
    refs = inputs["trees/references.json"]
    portable = inputs["exposure/public_facts.json"]
    trees = inputs["trees/tree_index.json"]
    if archives is not None:
        from .archive import extract
        require(extract(archives) == portable, "archived pytest facts differ")
    anchors = inputs["independent/sources.json"]
    extra = inputs["suite_strength/witnesses.json"]
    small = inputs["suite_strength/supplement.json"]
    require(hashes["independent/sources.json"] ==
            inputs["independent/verification.json"]["sha256"]["sources.json"], "anchor drift")
    selectors, = [ast.literal_eval(n.value) for n in ast.parse(raw["trees/suite.py"]).body
                  if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "TESTS"]
    require(len(cases) == 10 and all(v.keys() == cases.keys() for v in
            (records, holdout, modules, anchors, extra, small, selectors)), "case mismatch")
    require(set(refs) == {f"{u}-{i}" for u in cases for i in range(len(records[u]["sources"]))},
            "reference coverage")
    require(portable.keys() == {key for key in refs if selectors[key[:3]]}, "pytest revision coverage")
    plans, witnesses = audit_plans(cases, modules, hashes, {u for u in cases if not selectors[u]})
    projects = {}
    counts = Counter()
    public = dict(called=Counter(), different=Counter(), inventory=Counter())
    groups = {k: Counter() for k in ("shown", "hidden", "override", "independent", "extra")}
    for u, c in cases.items():
        record = records[u]
        summary, docs = summarize_sources(c, record, refs, selectors)
        data = fixtures(c, record, holdout[u], extra[u], small[u])
        origins = Counter(item["origin"] for item in holdout[u])
        require(origins.keys() == anchors[u]["origins"].keys(), "missing independent origin")
        overlap = align_fixtures(c, data, docs)
        for k, v in overlap["groups"].items():
            groups[k].update(v)
        for stats in summary["references"].values():
            counts.update(stats)
        for example in summary["worked_examples"]:
            if example.get("called"):
                counts["tested_doc_calls"] += 1
                counts["differential_doc_calls"] += int(len(example["required_by"]) == 1)
                counts["still_verbatim"] += int(example["counterpart"] == "verbatim")
        info = dict(project=c["project"], entry=c["entry"], **summary, **overlap,
                    independent_origins=origins,
                    supplement=[r["origin"] for r in small[u]],
                    anchors=anchor_spans(record, anchors[u]["anchors"], c, modules[u]),
                    prompts=witnesses[u])
        if u == "U05":
            info["lowercase_rule"] = boolean_case(c, data)
        if selectors[u]:
            part = inspect_public(c, docs, data, portable, refs, trees)
            info["pytest"] = part
            for name in ("called", "different"):
                public[name].update(part[name])
            for entry in part["revisions"].values():
                public["inventory"].update({k: entry[k] for k in ("files", "bodies", "selected")})
                public["inventory"].update(entry["counts"])
        projects[u] = info
    return dict(inputs=hashes, plans=plans, references=counts, groups=groups, projects=projects, pytest=public)
