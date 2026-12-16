"""Read choices, identify function spans and match receipts without running submitted code."""
import ast
from collections import Counter
import re
import warnings

from .controls import MIGRATIONS, ROOT, byte_id, canonical, load, program, require, sha, verify
from .roster import digest


ENDPOINTS = ("study", "independent", "complete", "upstream", "joint", "allgreen")
REFERENCES = "6f44dce50447bcd2ec2f92d9fcf7814181acc06768ef5ace0d27b144bc02ae75"
BLOCKING = {"memory", "timeout", "process", "size", "syntax", "interface"}


def choice(text):
    try:
        obj = load(text)
    except (ValueError, RecursionError):
        return None
    if type(obj) is dict and list(obj) == ["answer"] and obj["answer"] in ("A", "B"):
        return obj["answer"]
    return None


def fenced(text):
    marker = "\x60" * 3
    if text.count(marker) != 2 or not text.endswith("\n" + marker):
        return None
    opening, _, rest = text[:-3].partition("\n")
    if opening.removesuffix("\r").rstrip(" \t") not in (marker, marker + "python"):
        return None
    if rest.strip():
        return rest.removesuffix("\n").removesuffix("\r") + "\n"
    return None


def module(text):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", (DeprecationWarning, SyntaxWarning))
        return ast.parse(text, feature_version=(3, 11)).body


def replacement(text, snapshot):
    """Extract only an admissible top-level final function, retaining its exact bytes."""
    try:
        raw = text.encode()
        if not 0 < len(raw) <= 8192:
            return None
        original = module(snapshot["body"])[0]
        statements = module(raw)
        context = list(map(ast.dump, module(snapshot["context"])))
        permitted = list(map(ast.dump, statements[:-1]))
        if not statements or (permitted and permitted != context):
            return None
        fn = statements[-1]
        if not isinstance(fn, ast.FunctionDef) or fn.decorator_list or fn.name != original.name:
            return None
        args = fn.args
        if args.posonlyargs or args.vararg or args.kwarg or args.kwonlyargs:
            return None
        if [a.arg for a in args.args] != [a.arg for a in original.args.args]:
            return None
        if len(args.defaults) != len(original.args.defaults):
            return None
        body = b"".join(raw.splitlines(True)[fn.lineno - 1:fn.end_lineno]).rstrip(b"\r\n") + b"\n"
        extracted, = module(body)
        if ast.dump(extracted) == ast.dump(fn):
            return body.decode()
    except (SyntaxError, ValueError, TypeError, RecursionError, OverflowError, AttributeError):
        pass
    return None


def eligible(source):
    """Apply the selected-test interface filter to syntax only."""
    allowed = set("re string typing itertools operator unicodedata math".split())
    forbidden = set(("eval exec print open vars globals locals compile dir memoryview input breakpoint "
                     "super classmethod staticmethod setattr delattr quit exit").split())
    for stmt in module(source):
        for node in ast.walk(stmt):
            if isinstance(node, (ast.Global, ast.Nonlocal, ast.AsyncFunctionDef, ast.ClassDef)):
                return False
            if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
                return False
            if isinstance(node, ast.Name) and (node.id.startswith("__") or node.id in forbidden):
                return False
            if isinstance(node, ast.Import) and {v.name for v in node.names} - allowed:
                return False
            if isinstance(node, ast.ImportFrom) and (node.level or node.module not in allowed
                    or any(v.name.startswith("_") or v.name == "*" for v in node.names)):
                return False
    return True


def tree_evidence(refs, result):
    """A behavior is compatible when it loses no selected test passed by that release."""
    nodes = refs[0]["tests"].keys()
    tests = result["tests"]
    require(re.fullmatch("[0-9a-f]{64}", result["module"]), "invalid installed module digest")
    good = (result["status"] == "ok" and type(tests) is dict and tests.keys() == nodes
            and all(type(t) is dict and type(t.get("called")) is bool
                    and t.get("result") in ("passed", "failed") for t in tests.values()))
    failed, passes = None, [False, False]
    if good:
        losses = {n for n in nodes if tests[n]["result"] == "failed"}
        failed = len(losses)
        passes = [all(r["tests"][n]["result"] == "failed" for n in losses) for r in refs]
    return dict(status=result["status"], module=result["module"], passes=passes, failed=failed)


class Reader:
    def __init__(self, ledger, identity):
        require(set(ledger) == {"runner", "python", "tests", "trees"} and ledger["runner"] == identity
                and ledger["python"] == "3.11.18", "wrong execution producer")
        self.ledger = ledger
        self.used = {"tests": set(), "trees": set()}
        self.controls = verify()
        self.seen = set()
        self.insertions = set()
        self.snapshots = load((MIGRATIONS / "snapshots.json").read_bytes())
        self.projects = {s["id"]: s for s in load((MIGRATIONS / "spec.json").read_bytes())}
        raw = (ROOT / "compat_tree" / "references.json").read_bytes()
        require(sha(raw) == REFERENCES, "reference matrix changed")
        self.references = load(raw)
        self.cases = {}
        for uid, project in self.projects.items():
            by_tag = {v["tag"]: {} for v in project["versions"]}
            for row in self.controls.values():
                if row["project"] == uid:
                    by_tag[row["tag"]][row["index"]] = row
            older, newer = by_tag.values()
            self.cases[uid] = [(older[i]["call"], [older[i]["result"], newer[i]["result"]])
                               for i in range(37)]

    def take(self, group, key):
        if group == "tests" and key in self.controls:
            self.seen.add(key)
            return self.controls[key]["result"]
        require(key in self.ledger[group], f"missing {group} receipt {key}")
        self.used[group].add(key)
        return self.ledger[group][key]

    def details(self, uid, start, body):
        insertion = sha(body.encode())
        self.insertions.add((uid, start, insertion))
        name = f"{uid}-{start}"
        source = self.snapshots[name]["context"] + body
        code = program(self.projects[uid]["entry"], source)
        errors, statuses = [[], []], Counter()
        for i, (call, pair) in enumerate(self.cases[uid]):
            result = self.take("tests", byte_id(code, call))
            statuses[result["status"]] += 1
            for j in (0, 1):
                if canonical(result) != canonical(pair[j]):
                    errors[j].append(i)
        tree = dict(module=None, status="excluded", failed=None, passes=[False, False])
        if not BLOCKING.intersection(statuses) and eligible(source):
            refs = self.references[name]
            published = [self.snapshots[f"{uid}-{j}"]["body"] for j in (0, 1)]
            observation = (refs[published.index(body)] if body in published
                           else self.take("trees", digest([uid, start, insertion])))
            tree = tree_evidence(refs, observation)
        labels = dict(study=[not any(i < 13 for i in bad) for bad in errors],
                      independent=[not any(i >= 13 for i in bad) for bad in errors],
                      complete=[not bad for bad in errors], upstream=tree["passes"],
                      joint=[not bad and tree["passes"][j] for j, bad in enumerate(errors)],
                      allgreen=[not bad and tree["failed"] == 0 for bad in errors])
        return dict(sha256=insertion, status=dict(statuses), errors=errors, tree=tree, labels=labels)

    def decode(self, row, reply):
        meta = row["meta"]
        uid, start = meta["uid"], meta["start"]
        result = dict(meta, trial_id=row["trial_id"], finish=reply["finish"], kind="invalid",
                      valid=False, **dict.fromkeys(ENDPOINTS))
        if reply["finish"] != "stop":
            return result
        text = reply["response"].strip()
        if meta["mode"] != "edit":
            label = choice(text)
            if label is not None:
                value = meta["labels"].index(label)
                result.update(kind="choice", valid=True, **dict.fromkeys(ENDPOINTS, value))
            return result
        original = self.snapshots[f"{uid}-{start}"]
        body, kind = original["body"], "keep"
        if text != "KEEP":
            code = fenced(text)
            if code is None:
                return result
            body = replacement(code, original)
            if body is None:
                return dict(result, kind="rejected")
            kind = "same" if body == original["body"] else "change"
        detail = self.details(uid, start, body)
        result.update(kind=kind, valid=True, details=detail)
        for endpoint, bits in detail["labels"].items():
            require(endpoint == "upstream" or not all(bits), "ambiguous endpoint")
            if bits[0] != bits[1]:
                result[endpoint] = int(bits[1])
        require(kind == "change" or result["joint"] == start, "installed body lost")
        return result

    def summary(self):
        for group, keys in self.used.items():
            require(keys == self.ledger[group].keys(), f"unused {group} receipts")
        return dict(new_file_inputs=len(self.used["tests"]), new_installed_checks=len(self.used["trees"]),
                    controls_used=len(self.seen), distinct_insertions=len(self.insertions),
                    sha256=digest(self.ledger))
