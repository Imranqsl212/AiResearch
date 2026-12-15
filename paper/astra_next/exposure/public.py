"""Cross-check portable, hashed pytest facts against visible examples and fixtures."""
import ast
from collections import Counter, defaultdict
import re

from . import digest, dump, require
from .archive import fingerprint
from .fixtures import source_literals, function


def evidence(case, examples, data):
    pairs = defaultdict(set)
    values = defaultdict(set)
    first = defaultdict(set)
    for side, group in enumerate(examples):
        for ex in group:
            demo = ex.literal(case["entry"])
            if demo is not None:
                name = f"doc/{side}/{ex.index}"
                args, kw, want = demo
                pairs[fingerprint([args, kw]), fingerprint(want)].add(name)
                first[fingerprint(args[0])].add(name)
                values[fingerprint(want)].add(name)
    for key, (args, kw, targets) in data.items():
        first[fingerprint(args[0])].add(key)
        for y in targets:
            pairs[fingerprint([args, kw]), fingerprint(y)].add(key)
            values[fingerprint(y)].add(key)
    return pairs, first, values


def weak_evidence(case):
    """A lexical match is the spelling of a word, even when its role or type differs."""
    literals, docwords = defaultdict(set), defaultdict(set)
    for s, text in enumerate(case["files"]):
        for value, locations in source_literals(text).items():
            for line in locations:
                literals[digest(dump(value))].add(f"{s}/{line}")
        node = function(text, case["entry"])
        for i, line in enumerate(ast.get_docstring(node, clean=False).splitlines(), node.body[0].lineno):
            for word in re.findall(r"\w+", line):
                docwords[fingerprint(word)].add(f"{s}/{i}")
    return literals, docwords


def check_binding(raw, revision, refs, tree):
    keys = sorted(refs[0]["tests"])
    require(raw["tree_sha256"] == tree["tree_sha256"] and raw["nodes_sha256"] == digest(dump(keys)),
            f"{revision} tree or nodes mismatch")
    require(set(raw["spans"]) == {k.partition("[")[0] for k in keys} and
            set(raw["files"]) == {k.split("::")[0] for k in keys}, "test span inventory")
    require(set(raw["called"]) == {str(i) for i, k in enumerate(keys) if refs[0]["tests"][k]["called"]},
            "target-calling node mismatch")
    return keys


def inspect_public(case, docs, fixtures, portable, refs, trees):
    pairs, inputs, values = evidence(case, docs, fixtures)
    literals, words = weak_evidence(case)
    projects, counts, different = {}, Counter(), Counter()
    for revision, raw in portable.items():
        if not revision.startswith(case["id"] + "-"):
            continue
        reference = refs[revision]
        keys = check_binding(raw, revision, reference, trees[revision])
        stats, witnesses = Counter(same_displayed_call_value=0, same_call_value_any_fixture_or_demo=0), []
        for rank, (kind, facts) in raw["called"].items():
            name = keys[int(rank)]
            counts[kind] += 1
            if reference[0]["tests"][name]["result"] != reference[1]["tests"][name]["result"]:
                different[kind] += 1
            stats["calling_nodes"] += 1
            require(kind in ("direct", "marker_derived", "helper", "iterator", "wrapper",
                             "template", "cli", "raises"), "unknown public input type")
            if kind in ("direct", "marker_derived"):
                require(len(facts) == 1, "direct node must have a single call")
            for item in facts:
                first, value, call = item.get("first"), item.get("value"), item.get("call")
                require(bool(call) == (kind in ("direct", "marker_derived", "helper")), "call type")
                stats["rows_with_typed_call" if call else "partial_rows"] += 1
                exact = pairs[call, value] if call else set()
                displayed = [k for k in exact if k == "shown" or k.startswith("doc/")]
                if displayed:
                    stats["same_displayed_call_value"] += 1
                if exact:
                    stats["same_call_value_any_fixture_or_demo"] += 1
                sources = {k for k in values[value] if k.startswith("doc/") or k == "shown"}
                if sources:
                    stats["same_demo_or_sample_result"] += 1
                if literals.get(first):
                    stats["first_source_literal"] += 1
                if inputs.get(first):
                    stats["first_arg_any_fixture_or_demo"] += 1
                if words.get(value):
                    stats["result_doc_word"] += 1
                match = dict(exact=sorted(exact), first_matches=sorted(inputs[first]),
                             first_literal=sorted(literals[first]), result_literal=sorted(literals[value]),
                             first_doc_word=sorted(words[first]), result_doc_word=sorted(words[value]))
                hits = {k: v for k, v in match.items() if v}
                if hits:
                    witnesses.append(dict(node_rank=int(rank), lines=item["lines"], kind=kind, **hits))
        projects[revision] = dict(selected=len(keys), files=len(raw["files"]), bodies=len(raw["spans"]),
                                  counts=stats, witnesses=witnesses)
    return dict(called=counts, different=different, revisions=projects)
