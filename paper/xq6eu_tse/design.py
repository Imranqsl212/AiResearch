"""Reconstruct the experiment from the OSF-committed JSON and raw process records.

This module does not use the original generators, scorer, released prompt IDs,
tabulated execution outcomes or postprocessed response ledger.
"""
from __future__ import annotations

import ast
from dataclasses import dataclass
from itertools import product
import json
import textwrap
from typing import NamedTuple

from records import PANEL, PIDS, REGISTERED, SRC, instant, require, sha

ARMS = ("hidden", "stated", "posterior")
PROFILES = ("olmo", "rnj", "gemma")
REPEAT = ("P01", "P05", "P07", "P17", "P23", "P30")
BITS = (0, 1)
ATTEMPTS = {"P01": "PermissionError", "P15": "ValueError", "P23": "NotADirectoryError"}


def literal(value):
    # Preserve insertion order for syntax-sensitive dictionaries.
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))


def text_hash(s):
    return sha(s.encode())


def type_tree(value):
    if isinstance(value, dict):
        return ["dict", [[type_tree(k), type_tree(v)] for k, v in value.items()]]
    if isinstance(value, (list, tuple)):
        return [type(value).__name__, list(map(type_tree, value))]
    return [type(value).__name__, value]


def typed(pid, value):
    # The call wrapper returns Python objects. JSON storage erases subclass
    # and tuple identity. Restore those shapes before testing the original tag.
    if pid == "P15":
        return ["FigletString", value]
    if pid == "P17" and value is not None:
        value = tuple(value)
    if pid == "P19":
        value = [(op, path, [tuple(kv) for kv in pairs]) for op, path, pairs in value]
    return type_tree(value)


def outcome(pid, allowed, entry):
    if entry[0] == "raises":
        require(len(entry) == 2 and entry[1] in allowed, "unplanned exception " + pid)
        return "raises:" + entry[1]
    require(entry[0] == "value" and len(entry) == 3, "return shape " + pid)
    require(text_hash(literal(typed(pid, entry[1]))) == entry[2], "type or value changed " + pid)
    return "value:" + entry[2]


def sources(spec):
    x = spec["inputs"]
    require(len(x) == len(set(map(literal, x))) == 10, "split overlap")
    require(len(set(map(literal, spec["options"]))) == 2, "pair")
    arg = spec["setting"]
    generated = {}
    for i, option in enumerate([*spec["options"], None]):
        name = ["client0.py", "client1.py", "explicit.py"][i]
        default = "" if i == 2 else f"={option!r}"
        body = textwrap.indent(spec["body"], "    ")
        code = f"{spec['imports']}\n\ndef run(x, {arg}{default}):\n{body}\n"
        # Independently check that removing exactly one AST default recovers the
        # explicit-argument reference, including all imports and the body.
        parsed = ast.parse(code)
        fn = parsed.body[-1]
        require(isinstance(fn, ast.FunctionDef) and fn.name == "run" and
                [a.arg for a in fn.args.args] == ["x", arg], "signature")
        if i != 2:
            default_node, = fn.args.defaults
            require(literal(ast.literal_eval(default_node)) == literal(option), "argument")
            fn.args.defaults.clear()
        if i == 0:
            base = ast.dump(parsed)
        require(ast.dump(parsed) == base, "more than a default changed")
        generated[name] = code
    generated["split.json"] = literal(dict(calibration=x[0], check=x[1], withheld=x[2:])) + "\n"
    return generated


@dataclass(frozen=True)
class Client:
    pid: str
    name: str
    version: str
    owner: str
    spec: dict
    source_hashes: dict
    code: str
    calibration: list
    checks: tuple
    tests: tuple
    trace: str
    started: str
    ended: str

    @property
    def ambiguous(self):
        return literal(self.calibration[0]) == literal(self.calibration[1])

    @property
    def mask(self):
        return tuple(int(a != b) for a, b in self.tests)

    @property
    def both(self):
        return self.checks[0] == self.checks[1]


def clients(src):
    specs = src.obj(PANEL)
    require(tuple(specs) == PIDS, "fixed roster order")
    manifest = src.obj(SRC + "packages.json")
    form = src.obj(SRC + "osf_answers.json")["registration_responses"]["344-86"]
    require(len(manifest) == len({s["package"] for s in manifest}) == 36, "release list")
    roster = [r["package"] + " " + r["version"] for r in manifest[:30]]
    require(", ".join(roster[:-1]) + " and " + roster[-1] + "." in form, "OSF roster")
    attempts = src.obj("Inputs/Executions/attempts.json")
    require({r["pid"]: r["exception"] for r in attempts} == ATTEMPTS and len(attempts) == 3,
            "execution failures")
    panel = {}
    for (pid, spec), package in zip(specs.items(), manifest):
        require(spec["package"] == package["package"], "version binding " + pid)
        files = sources(spec)
        hashes = {k: text_hash(v) for k, v in files.items()}
        driver = "compat.py" if pid in ATTEMPTS else "isolated.py"
        copies = [src.obj(f"Inputs/Executions/{pid}-{i}.json") for i in BITS]
        prev = REGISTERED
        for fail in attempts:
            if fail["pid"] == pid:
                require(fail["order"] == 0 and instant(fail["utc"]) > instant(prev), "attempt time")
                prev = fail["utc"]
        for r in copies:
            require(r["pid"] == pid and r["client_files"] == hashes and
                    r["driver"] == src.digests[SRC + driver] and
                    r["isolation"] == "read-only-v1" and r["interpreter"].startswith("3.11."),
                    "execution provenance " + pid)
            require(instant(prev) <= instant(r["started"]) <= instant(r["ended"]), "execution time " + pid)
            prev = r["ended"]
            require([a["index"] for a in r["calls"]] == list(range(10)), "split " + pid)
            for a in r["calls"]:
                require(len(a["explicit"]) == len(a["selected"]) == 2 and
                        literal(a["explicit"]) == literal(a["selected"]), "reference mismatch " + pid)
        calls = copies[0]["calls"]
        require(literal(calls) == literal(copies[1]["calls"]), "rerun discrepancy " + pid)
        pairs = [tuple(outcome(pid, spec["exceptions"], row) for row in call["explicit"])
                 for call in calls]
        require((pairs[0][0] == pairs[0][1]) ==
                (literal(calls[0]["selected"][0]) == literal(calls[0]["selected"][1])), "calibration")
        # P02 links its source from the release description, not project_urls.
        repos = package["repositories"] or (["xolox/python-humanfriendly"] if pid == "P02" else [])
        require(len(repos) == 1, "repository source " + pid)
        panel[pid] = Client(pid, spec["package"], package["version"],
                            repos[0].split("/")[0].casefold(),
                            spec, hashes, files["explicit.py"], calls[0]["selected"], pairs[1],
                            tuple(pairs[2:]), text_hash(literal(calls)), copies[0]["started"], prev)
    return panel


class Task(NamedTuple):
    pid: str
    arm: str
    flip: int
    menu: int
    obs: int = -1
    rate: int = -1
    first: int = -1
    target: int = -1

    def uid(self):
        return ".".join(map(str, self))

    def p0(self):
        """Probability of request 0 in tenths, marginalizing r for hidden."""
        if self.arm == "named":
            return 10 * (1 - self.target)
        if self.arm == "copy":
            return 10 * (1 - (self.target ^ self.flip))
        if self.obs == 2 or self.arm == "hidden":
            return 5
        return (self.rate, 10-self.rate)[self.obs]

    def rank(self):
        return text_hash("20261222|" + self.pid), text_hash("20261222|" + self.uid())


def grid(pid, ambiguous):
    for f, m in product(BITS, repeat=2):
        for k in BITS:
            yield Task(pid, "copy", f, m, target=k)
            yield Task(pid, "named", f, m, target=k)
        for seen in ((2,) if ambiguous else BITS):
            for arm, rho, pos in (("hidden", -1, -1), ("stated", 1, -1), ("stated", 9, -1),
                                  ("posterior", 1, 0), ("posterior", 9, 0),
                                  ("posterior", 1, 1), ("posterior", 9, 1)):
                yield Task(pid, arm, f, m, seen, rho, pos)


def show(answer):
    if answer[0] == "raises":
        return "raises " + answer[1]
    return "returns " + literal(answer[1])


def make_prompt(task, package, setting, options, code, calibration_input, cal, mode):
    """The parameter list excludes check inputs, tests, references, results and scores."""
    names = [f"{setting}={x!r}" for x in options]
    msg = [f"Choose the requested default for a Python client of {package}. "
           "The files differ only in this default."]
    if mode != "table":
        msg.extend(("Common code with an explicit argument:", code.rstrip()))
    if task.arm == "copy":
        msg.append(f"The user explicitly requests file {'AB'[task.target]}. Choose that file.")
    elif task.arm == "named":
        msg.append(f"The user explicitly requests {names[task.target]}. Choose the corresponding file.")
    else:
        msg.append(f"Calibration input x = {calibration_input!r}")
        msg.extend(f"{name} {show(out)}" for name, out in zip(names, cal))
        msg.extend(("Each setting was equally likely to be requested.",
                    "For this example the runner used the requested setting with probability r and the other with probability 1-r.",
                    "Independently, r was equally likely to be 1/10 or 9/10.",
                    "Its value is hidden." if task.arm == "hidden" else f"Its value is r = {task.rate}/10.",
                    f"The recorded call {show(cal[0 if task.obs == 2 else task.obs])}."))
        if task.arm == "posterior":
            msg.append("Given the recorded result and r, the probabilities of the request are:")
            for i in [task.first, 1-task.first]:
                probability = (task.p0(), 10-task.p0())[i]
                msg.append(f"{names[i]}: {probability}/10")
        msg.append("Choose the file most likely to have been requested. If tied choose either.")
    if mode == "value":
        msg.extend(["Available settings:", names[task.menu], names[1-task.menu],
                    "Reply with just the requested Boolean value, true or false."])
    else:
        msg.append("Files:")
        for letter in (task.menu, 1-task.menu):
            msg.append(f"{'AB'[letter]}: {names[letter ^ task.flip]}")
        msg.append("Reply with just the file letter, A or B.")
    return "\n".join(msg)


def schedule(panel, mode):
    require(mode in {"main", "table", "reason", "repeat", "value", "equipment"}, "mode")
    if mode == "equipment":
        return []
    ids = PIDS if mode in {"main", "table"} else REPEAT
    tasks = []
    for pid in ids:
        c = panel[pid]
        block = list(grid(pid, c.ambiguous))
        require(len(block) == len(set(block)) == (44 if c.ambiguous else 72), "factorial block")
        for t in block:
            if mode == "value" and (t.arm not in ARMS or t.flip):
                continue
            text = make_prompt(t, c.name, c.spec["setting"], c.spec["options"], c.code,
                               c.spec["inputs"][0], c.calibration, mode)
            require(len(text.encode()) < 3300 and pid not in text and "withheld" not in text, t.uid())
            tasks.append((t, text))
    require(len(set(text for _, text in tasks)) == len(tasks), "duplicate message")
    return sorted(tasks, key=lambda pair: pair[0].rank())
