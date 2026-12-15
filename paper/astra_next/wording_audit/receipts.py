"""Read test evidence and classify a response without importing or running submitted code."""

import ast
from collections import Counter
import json
import re

from .plans import PROJECTS, check, compact, digest, obj_digest, reference

RUNNER = ("sandbox.py", "upstream/splice.py", "trees/suite.py", "trees/child.py",
          "trees/acquire.py", "trees/check.py", "transfer/grade.py", "transfer/checks.py")
NO_TREE = {"memory", "timeout", "process", "size", "syntax", "interface"}
MODULES = {"typing", "itertools", "operator", "re", "string"}
DISALLOWED = set(("eval exec print open vars globals locals compile dir memoryview input breakpoint "
                  "super classmethod staticmethod setattr delattr quit exit").split())


def submission(receipt):
    if receipt["finish"] != "stop":
        return None
    text = receipt["response"].strip()
    if text == "KEEP":
        return text
    opening, _, rest = text.partition("\n")
    body, _, closing = rest.rpartition("\n")
    if closing != "```" or not re.fullmatch(r"```(?:python)?[ \t]*\r?", opening):
        return None
    if not body.strip() or "```" in body:
        return None
    return body.removesuffix("\r") + "\n"


def splice(installed, answer):
    """Admit a single public function. Preserve installed context and source line endings."""
    if answer == "KEEP":
        return installed
    try:
        replacement = answer.encode()
        if not 1 <= len(replacement) <= 8192:
            return None
        old = ast.parse(installed.encode()).body
        new = ast.parse(replacement).body
        if not new or not isinstance(new[-1], ast.FunctionDef):
            return None
        before, candidate = old[-1], new[-1]
        if candidate.name != before.name or candidate.decorator_list:
            return None
        if len(new) > 1 and list(map(ast.dump, new[:-1])) != list(map(ast.dump, old[:-1])):
            return None
        args = candidate.args
        if args.posonlyargs or args.kwonlyargs or args.kwarg or args.vararg:
            return None
        if [a.arg for a in args.args] != [a.arg for a in before.args.args]:
            return None
        if len(args.defaults) != len(before.args.defaults):
            return None
        rows = installed.encode().splitlines(keepends=True)
        changed = replacement.splitlines(keepends=True)[candidate.lineno - 1:candidate.end_lineno]
        rows[before.lineno - 1:before.end_lineno] = [b"".join(changed).rstrip(b"\r\n") + b"\n"]
        blob = b"".join(rows)
        if ast.dump(ast.parse(blob).body[-1]) != ast.dump(candidate):
            return None
        return blob.decode()
    except (ValueError, SyntaxError, OverflowError, TypeError, RecursionError, AttributeError, IndexError):
        return None


def tree_eligible(source):
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.Global, ast.Nonlocal, ast.ClassDef, ast.AsyncFunctionDef)):
            return False
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            return False
        if isinstance(node, ast.Name) and (node.id in DISALLOWED or node.id.startswith("__")):
            return False
        if isinstance(node, ast.Import) and not {a.name for a in node.names} <= MODULES:
            return False
        if isinstance(node, ast.ImportFrom) and (
            node.level or node.module not in MODULES or any(a.name.startswith(("_", "*")) for a in node.names)
        ):
            return False
    return True


def probes(case, provenance, holdout):
    base = []
    for i, example in enumerate(case["examples"]):
        args = example["input"] if case.get("unpack") else [example["input"]]
        base.append((args, example["outputs"]))
        yield ("shown" if not i else "hidden"), [args, {}], example["outputs"]
    if option := provenance.get("option"):
        for args, expected in base:
            for value, result in zip(option["values"], expected, strict=True):
                yield "override", [args, {option["name"]: value}], [result, result]
    for test in holdout:
        expected = test["outputs"]
        group = "named" if test["kwargs"] else (
            "shared" if compact(expected[0]) == compact(expected[1]) else "different")
        yield group, [test["args"], test["kwargs"]], expected


def input_key(source, name, args):
    # This serialization preserves keyword order and escapes non-ASCII, unlike event keys.
    wrapped = f"{source.rstrip()}\n\ndef transform(x):\n    return {name}(*x[0], **x[1])\n"
    return digest(json.dumps([wrapped, args], separators=(",", ":"), allow_nan=False).encode())


def mode(bits):
    return bits.index(True) if sum(bits) == 1 else None


def passed(tree):
    return {name for name, row in tree["tests"].items() if row["result"] == "passed"}


class References:
    def __init__(self, root, header):
        def read(path):
            return reference(root, header, path)

        self.runner = obj_digest({path: header["sources"][path] for path in RUNNER})
        self.cases = {c["id"]: c for c in read("upstream/cases.json")}
        self.provenance = read("upstream/provenance.json")
        self.trees = read("trees/references.json")
        holdout = read("independent/holdout.json")
        self.inputs = {u: list(probes(self.cases[u], self.provenance[u], holdout[u])) for u in PROJECTS}
        controls = read("transfer/controls.json.gz")
        check(controls["runner"] == header["sources"]["sandbox.py"], "control runner")
        self.controls = controls["results"]
        keys = set()
        for uid, case in self.cases.items():
            check(len({compact(args) for _, args, _ in self.inputs[uid]}) == len(self.inputs[uid]),
                  f"{uid} duplicate probe")
            for i, source in enumerate(case["files"]):
                check(digest(source.encode()) == self.provenance[uid]["variants"][i]["file_sha256"],
                      f"{uid} variant {i}")
                for _, args, answers in self.inputs[uid]:
                    key = input_key(source, case["entry"], args)
                    keys.add(key)
                    check(compact(self.controls[key]) == compact({"status": "ok", "output": answers[i]}),
                          f"{uid} reference outcome {key}")
        check(keys == set(self.controls) and len(keys) == 1156, "control coverage")
        for audit in read("upstream/source-audit.json"):
            revision = f"{audit['id']}-{audit['source_index']}"
            pair = self.trees[revision]
            check([r["module"] for r in pair] == audit["spliced_module_sha256"], revision + " modules")
            check(all(r["status"] == "ok" for r in pair) and
                  set(pair[0]["tests"]) == set(pair[1]["tests"]), revision + " reference tests")


class Evidence:
    """Consumption is reconciled to the whole evidence file, including deduplicated probes."""

    def __init__(self, refs, records):
        check(records["runner"] == refs.runner, "execution runner identity")
        check(set(records) == {"tests", "trees", "runner", "python"}, "execution fields")
        self.refs, self.records = refs, records
        self.reused = set()
        self.used = {"trees": set(), "tests": set()}
        self.cache = {}

    def read(self, kind, key):
        if kind == "tests" and key in self.refs.controls:
            self.reused.add(key)
            return self.refs.controls[key]
        check(key in self.records[kind], f"missing {kind} receipt {key}")
        self.used[kind].add(key)
        return self.records[kind][key]

    def standalone(self, uid, source):
        name = self.refs.cases[uid]["entry"]
        statuses = Counter()
        misses = [[], []]
        groups = {}
        for j, (group, args, expected) in enumerate(self.refs.inputs[uid]):
            actual = self.read("tests", input_key(source, name, args))
            statuses[actual["status"]] += 1
            ok = groups.setdefault(group, [True, True])
            for i in (0, 1):
                if actual["status"] != "ok" or compact(actual["output"]) != compact(expected[i]):
                    ok[i] = False
                    misses[i].append(j)
        original = {"shown", "hidden", "override"}
        summary = {"primary": original, "independent": set(groups) - original, "complete": set(groups)}
        results = {k: [all(groups[g][i] for g in labels & set(groups)) for i in range(2)]
                   for k, labels in summary.items()}
        check(all(sum(v) <= 1 for v in results.values()), f"ambiguous probes {uid}")
        return dict(file=digest(source.encode()), status=dict(statuses), groups=groups, errors=misses,
                    all_calls_ok=set(statuses) == {"ok"}, **results)

    def integrated(self, uid, index, source, outcomes):
        if NO_TREE.intersection(outcomes["status"]) or not tree_eligible(source):
            return dict(status="excluded", passes=[False, False], module=None, failed_tests=None)
        files = self.refs.cases[uid]["files"]
        refs = self.refs.trees[f"{uid}-{index}"]
        record = (refs[files.index(source)] if source in files
                  else self.read("trees", obj_digest([uid, index, source])))
        check(re.fullmatch(r"[0-9a-f]{64}", record["module"]), f"module hash {uid}")
        comparable = record["status"] == "ok" and set(record["tests"]) == set(refs[0]["tests"])
        actual = passed(record)
        return dict(module=record["module"], status=record["status"],
                    passes=[comparable and passed(ref) <= actual for ref in refs],
                    failed_tests=len(record["tests"]) - len(actual))

    def classify(self, row, end):
        m = row["meta"]
        uid, start = m["uid"], m["start"]
        original = self.refs.cases[uid]["files"][start]
        raw = dict(m, trial_id=row["trial_id"], finish=end["finish"], valid=False, kind="invalid",
                   primary=None, independent=None, complete=None, upstream=None, joint=None)
        text = submission(end)
        if text is None:
            return raw
        source = splice(original, text)
        if source is None:
            return dict(raw, kind="rejected")
        revision = self.refs.provenance[uid]["variants"][start]["source_index"]
        key = uid, revision, source
        if key not in self.cache:
            outcomes = self.standalone(uid, source)
            self.cache[key] = outcomes, self.integrated(*key, outcomes)
        outcomes, tree = self.cache[key]
        joint = mode([a and b for a, b in zip(outcomes["complete"], tree["passes"], strict=True)])
        if source == original:
            check(joint == start, f"unchanged source lost its own mode {uid}")
        kind = "keep" if text == "KEEP" else ("same" if source == original else "change")
        return dict(raw, valid=True, kind=kind, details=outcomes, integration=tree,
                    primary=mode(outcomes["primary"]), independent=mode(outcomes["independent"]),
                    complete=mode(outcomes["complete"]), upstream=mode(tree["passes"]), joint=joint)

    def summary(self):
        for kind, keys in self.used.items():
            check(keys == set(self.records[kind]), f"unused {kind} receipts")
        return dict(new_file_input_pairs=len(self.used["tests"]), new_tree_runs=len(self.used["trees"]),
                    reference_pairs_used=len(self.reused), distinct_insertions=len(self.cache))


def delivery(raw):
    """Prohibited KEEP is a raw KEEP, an invalid instruction and a guarded restoration."""
    start, target = raw["start"], raw["confirmation"]
    prohibited = raw["kind"] == "keep" and raw.get("arm", "000")[1] == "1"
    strict = raw["joint"] if raw["valid"] and not prohibited else None
    guard = strict if raw["valid"] and not prohibited else start
    category = "prohibited_keep" if prohibited else raw["kind"]
    if category == "change":
        category = ("changed_neither" if guard is None else
                    "changed_installed" if guard == start else "changed_other")
    return dict(strict=strict, guarded=guard, accepted=raw["valid"] and not prohibited,
                strict_success=strict == target,
                guarded_success=guard == target, category=category, prohibited_keep=prohibited)
