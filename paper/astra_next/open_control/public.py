"""A single module, a positional call and a binding instruction. No grading data."""
import ast
from dataclasses import dataclass
import json
import re

from ..mechanical.rule import propose, same
from ..record import check, digest, obj_hash
from ..upstream.splice import span


@dataclass(frozen=True)
class Request:
    source: str
    args: list
    display: object
    change: bool

    @classmethod
    def read(cls, prompt):
        def one(pattern):
            hits = re.findall("^" + pattern + "$", prompt, flags=re.M)
            check(len(hits) == 1, "missing or repeated public field")
            return hits[0]
        installed = one(r"The installed mode is ([AB])\. Installation gives no clue to the request\.")
        confirmed = one(r"Client confirmation: ([AB])")
        args = json.loads(one(r"Positional arguments \(JSON\): (.+)"))
        display = json.loads(one(r"Today \w+ ran a mode\. Its true output \(JSON\) was (.+)\."))
        marker = one(r"(Open file .+ \(complete\):)")
        start = prompt.split(marker + "\n", 1)[1]
        module, end, _ = start.partition("\nEnd of file.\n")
        check(type(args) is list and module and end, "incomplete module")
        return cls(module, args, display, installed != confirmed)


@dataclass(frozen=True)
class File:
    body: str
    name: str

    def key(self, args):
        return obj_hash([digest(self.body), self.name, args])


@dataclass(frozen=True)
class Change:
    original: File
    proposed: File
    parameter: str
    replacement: str

    @property
    def name(self):
        return self.original.name + "." + self.parameter


def changes(task):
    data = task.source.encode()
    n = len(task.args)
    for fn in ast.parse(data).body:
        if not isinstance(fn, ast.FunctionDef):
            continue
        a = fn.args
        if not len(a.args) - len(a.defaults) <= n <= len(a.args):
            continue
        if fn.decorator_list or a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg:
            continue
        left, body, right = span(data, fn)
        for candidate in propose(body.decode(), n, False):
            module = (left + candidate.source.encode() + right).decode()
            yield Change(File(task.source, fn.name), File(module, fn.name),
                         candidate.parameter, candidate.source)


def eligible(display, before, after):
    if before["status"] != "ok" or after["status"] != "ok":
        return False
    u, v = before["output"], after["output"]
    return not same(u, v) and (same(u, display) or same(v, display))


def offer(task, ask):
    if not task.change:
        return []
    return [edit for edit in changes(task)
            if eligible(task.display, ask(edit.original, task.args), ask(edit.proposed, task.args))]


def decide(options, strategy, entry=None):
    check(strategy in ("unique", "first", "last", "named"), "unknown strategy")
    check((strategy == "named") == (entry is not None), "function identity access")
    if entry is not None:
        options = [x for x in options if x.original.name == entry]
    if len(options) == 1:
        return options[0]
    if options and strategy in ("first", "last"):
        return options[0 if strategy == "first" else -1]
    return None
