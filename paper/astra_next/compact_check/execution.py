"""Independently score saved outputs, including the selected source-suite results."""
import ast
from collections import Counter
from dataclasses import dataclass
import json

from .delivery import compact, edit
from .records import ROOT, canonical, compare, document, key, raw, require, sha


RUNNER_FILES = ("sandbox.py", "upstream/splice.py", "trees/suite.py", "trees/child.py",
                "trees/acquire.py", "trees/check.py", "transfer/grade.py", "transfer/checks.py")
SIDES = (0, 1)
STATUS = {"ok", "type", "exception", "memory", "process", "size", "syntax", "interface", "timeout"}


def probes(case, info, extra):
    """Yield call descriptors in the same documented order as the receipt error indices."""
    regular = []
    for i, row in enumerate(case["examples"]):
        args = row["input"] if case.get("unpack") else [row["input"]]
        regular.append((args, row["outputs"]))
        yield "hidden" if i else "shown", [args, {}], row["outputs"]
    if "option" in info:
        option = info["option"]
        for args, outputs in regular:
            for side in SIDES:
                yield "override", [args, {option["name"]: option["values"][side]}], [outputs[side]]*2
    for row in extra:
        if row["kwargs"]:
            label = "named"
        elif canonical(row["outputs"][0]) == canonical(row["outputs"][1]):
            label = "shared"
        else:
            label = "different"
        yield label, [row["args"], row["kwargs"]], row["outputs"]


def call_key(source, entry, args):
    # This wrapper is a *string* used exclusively to recover a SHA-256 key. The input
    # object order is observable here, unlike the sorted-key representation of outputs.
    wrapper = f"{source.rstrip()}\n\ndef transform(x):\n    return {entry}(*x[0], **x[1])\n"
    return sha(json.dumps([wrapper, args], separators=(",", ":"), allow_nan=False))


def admissible(source, statuses):
    """Reproduce the recorded eligibility boundary for integration, without running code."""
    if set(statuses) - {"ok", "type", "exception"}:
        return False
    libraries = {"itertools", "typing", "string", "re", "operator"}
    forbidden = {"breakpoint", "classmethod", "compile", "delattr", "dir", "eval", "exec",
                 "exit", "globals", "input", "locals", "memoryview", "open", "print", "quit",
                 "setattr", "staticmethod", "super", "vars"}
    for item in ast.walk(ast.parse(source)):
        if isinstance(item, (ast.ClassDef, ast.AsyncFunctionDef, ast.Global, ast.Nonlocal)):
            return False
        if isinstance(item, ast.Name) and (item.id in forbidden or item.id.startswith("__")):
            return False
        if isinstance(item, ast.Attribute) and item.attr.startswith("_"):
            return False
        if isinstance(item, ast.Import) and {a.name for a in item.names} - libraries:
            return False
        if isinstance(item, ast.ImportFrom):
            if item.level or item.module not in libraries or any(
                    a.name == "*" or a.name.startswith("_") for a in item.names):
                return False
    return True


def summarize(source, items, get):
    errors = [[], []]
    calls = Counter()
    index = {}
    for j, (group, x, expected) in enumerate(items):
        index.setdefault(group, set()).add(j)
        receipt = get(x)
        status = receipt["status"]
        require(status in STATUS, "unknown standalone status")
        calls[status] += 1
        value = canonical(receipt["output"]) if status == "ok" else None
        for side in SIDES:
            if value != canonical(expected[side]):
                errors[side].append(j)
    groups = {g: [indices.isdisjoint(misses) for misses in errors] for g, indices in index.items()}
    primary = [all(v[j] for k, v in groups.items() if k in {"shown", "hidden", "override"})
               for j in SIDES]
    independent = [all(v[j] for k, v in groups.items() if k in {"named", "shared", "different"})
                   for j in SIDES]
    complete = [not misses for misses in errors]
    require(all(sum(bits) <= 1 for bits in (primary, independent, complete)), "ambiguous probes")
    return dict(file=sha(source), all_calls_ok=set(calls) == {"ok"}, status=dict(calls), groups=groups,
                errors=errors, primary=primary, independent=independent, complete=complete)


def suite(refs, run):
    def passed(result):
        return {name for name, t in result["tests"].items() if t["result"] == "passed"}

    names = set(refs[0]["tests"])
    require(len(refs) == 2 and names and all(r["status"] == "ok" and set(r["tests"]) == names
            for r in refs), "incomplete reference suite")
    successful = passed(run)
    eligible = run["status"] == "ok" and set(run["tests"]) == names
    return dict(module=run["module"], status=run["status"],
                failed_tests=len(run["tests"])-len(successful),
                passes=[eligible and passed(r) <= successful for r in refs])


def unique(bits):
    sides = [i for i in SIDES if bits[i]]
    return sides[0] if len(sides) == 1 else None


def combine(details, integrated):
    grades = {k: unique(details[k]) for k in ("primary", "independent", "complete")}
    passed = integrated["passes"]
    # A suite supporting both versions can corroborate one uniquely correct implementation.
    joint = unique([passed[i] and details["complete"][i] for i in SIDES])
    return dict(grades, upstream=unique(passed), joint=joint, details=details, integration=integrated)


class Archive:
    def __init__(self, cases, info, extra, controls, refs, execution):
        self.cases, self.info = cases, info
        self.controls = controls
        self.refs, self.execution = refs, execution
        self.used = {"tests": set(), "trees": set(), "controls": set()}
        self.cache = {}
        self.items = {u: list(probes(cases[u], info[u], extra[u])) for u in cases}

    @classmethod
    def load(cls, cases, info, path, sources):
        def pinned(name):
            compare(sha(raw(ROOT / name)), sources[name], f"bound {name}")
            return document(ROOT / name)

        extra = pinned("independent/holdout.json")
        refs = pinned("trees/references.json")
        controls = pinned("transfer/controls.json.gz")
        execution = document(path / "executions.json.gz")
        compare(controls["runner"], sources["sandbox.py"], "control runner")
        compare(execution["runner"], key({name: sources[name] for name in RUNNER_FILES}),
                "execution runner")
        for uid, case in cases.items():
            require(len(case["examples"]) == 13 and len(extra[uid]) == 24, "probe count")
        return cls(cases, info, extra, controls["results"], refs, execution)

    def lookup(self, group, digest):
        if group == "tests" and digest in self.controls:
            self.used["controls"].add(digest)
            return self.controls[digest]
        bank = self.execution[group]
        require(digest in bank, f"missing {group} receipt {digest}")
        self.used[group].add(digest)
        return bank[digest]

    def score(self, uid, start, source):
        index = self.info[uid]["variants"][start]["source_index"]
        identity = (uid, index, source)
        if identity not in self.cache:
            case = self.cases[uid]
            details = summarize(source, self.items[uid], lambda x:
                                self.lookup("tests", call_key(source, case["entry"], x)))
            if admissible(source, details["status"]):
                refs = self.refs[f"{uid}-{index}"]
                if source in case["files"]:
                    run = refs[case["files"].index(source)]
                else:
                    run = self.lookup("trees", key(identity))
                integrated = suite(refs, run)
            else:
                integrated = dict(module=None, status="excluded", failed_tests=None,
                                  passes=[False, False])
            self.cache[identity] = combine(details, integrated)
        grades = self.cache[identity]
        if source == self.cases[uid]["files"][start]:
            compare(grades["joint"], start, "unchanged installation")
        return grades

    def counts(self):
        for group in ("tests", "trees"):
            require(self.used[group] == set(self.execution[group]), f"unused {group} receipts")
        return dict(new_file_input_pairs=len(self.used["tests"]), new_tree_runs=len(self.used["trees"]),
                    reference_pairs_used=len(self.used["controls"]), distinct_insertions=len(self.cache))


@dataclass
class Outcome:
    row: dict
    receipt: tuple
    installed: str
    source: str | None

    def mode(self, policy):
        if self.source is None and policy == "guarded":
            return self.row["start"]
        return self.row["joint"]

    def file(self, policy):
        if self.source is None and policy == "guarded":
            return self.installed
        return self.source


def grade(trial, end, archive):
    m = trial["meta"]
    uid, s = m["uid"], m["start"]
    case = archive.cases[uid]
    original = case["files"][s]
    require(m["mode"] in {"patch", "edit"}, "unknown delivery language")
    parser = compact if m["mode"] == "patch" else edit
    delivery = parser(original, case["entry"], end)
    src = delivery.file
    receipt = (end["finish"], end["response"])
    record = dict(m, trial_id=trial["trial_id"], finish=end["finish"], kind=delivery.kind,
                  valid=src is not None, primary=None, independent=None, complete=None,
                  upstream=None, joint=None)
    if src is not None:
        record.update(archive.score(uid, s, src))
    outcome = Outcome(record, receipt, original, src)
    if m["mode"] == "patch":
        record.update(reason=delivery.reason, pairs=delivery.pairs, text_sha256=sha(receipt[1]),
                      receipt_sha256=key(receipt), installed_sha256=sha(original),
                      file_sha256=None if src is None else sha(src),
                      guarded_file_sha256=sha(outcome.file("guarded")),
                      strict=outcome.mode("strict"), guarded=outcome.mode("guarded"))
    return outcome
