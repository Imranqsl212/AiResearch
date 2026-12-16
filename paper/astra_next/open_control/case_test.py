"""Add one behavior-preserving call only on an explicit case constraint."""
import argparse
from collections import Counter
import json
from pathlib import Path

from ..module_scope.plan import plan
from ..record import check, create, dump, digest, obj_hash
from ..transfer.checks import checks
from .probes import HERE, RAW, verify, execute, orders, check_result
from .public import Request, decide, offer
from .study import REPORT, simulate

EXTRA = HERE / "extra.json"
RESULT = HERE / "case_results.json"
CLAUSE = "without changing letter case"


def bindings():
    pins = {
        HERE / "FOLLOWUP.md":"5107cd9981a7a178665ee950ae2cc8be31fe432d0a1c9b4c5413246687887130",
        RAW:"dbf8246d5b4562f28e9b7c53a8690acc9ffe7f4df891ae3214dea30655914aab",
        REPORT:"5b0e415c76dfb82bc0d3560c1a4b735d89127d4bc2653886b914db5e09bd367c",
    }
    check(all(digest(p.read_bytes()) == s for p, s in pins.items()), "preceding study")
    return {p.name:digest(p.read_bytes()) for p in (*pins, Path(__file__))}


def transform(prompt, args):
    if CLAUSE not in prompt or len(args) != 1 or not isinstance(args[0],str):
        return None
    x = args[0]
    if not x.isascii() or x == x.swapcase():
        return None
    return [x.swapcase()]


def active():
    versions = {}
    for p in plan("t"):
        if p["meta"].get("view") != "confirmed":
            continue
        task = Request.read(p["prompt"])
        x = transform(p["prompt"], task.args)
        key = dump(vars(task))
        check(key not in versions, "duplicate prompts")
        versions[key] = x
    check(len(versions) == 24, "wrong instructions")
    return versions


def setup():
    pins = bindings()
    primary = verify()
    def ask(f, args):
        return primary[f.key(args)]["result"]
    extra, requested = active(), {}
    for _, task in orders("t").values():
        x = extra[dump(vars(task))]
        if x is None:
            continue
        for change in offer(task, ask):
            for f in (change.original, change.proposed):
                key = f.key(x)
                check(key not in primary, "new call required")
                check(requested.setdefault(key, (f, x)) == (f, x), "new key collision")
    return pins, ask, extra, requested


def encode(pins, rows):
    body = dict(sources=pins, entries=rows)
    return dump(dict(data=body, sha256=obj_hash(body))) + "\n"


def collect(root, target, reverse):
    pins, _, _, requested = setup()
    check(not target.exists(), "existing secondary checks")
    python = root / "verify-env/bin/python"
    results = {}
    for key, (f, x) in sorted(requested.items(), reverse=reverse):
        results[key] = execute(python, f, x)
        check_result(results[key])
    create(target, encode(pins, results))


def passes(before, after):
    return before["status"] == after["status"] == "ok" and isinstance(before["output"], str) and (
        before["output"].swapcase() == after["output"])


def analyze(path=EXTRA):
    pins, ask, extra, requested = setup()
    raw = path.read_bytes()
    entries = json.loads(raw)["data"]["entries"]
    check(raw == encode(pins, entries).encode() and set(entries) == set(requested),
          "different public test")
    for r in entries.values():
        check_result(r)
    used = set()
    def assess(f, args, x):
        key = f.key(x)
        used.add(key)
        return passes(ask(f, args), entries[key]["result"])

    actions = {}
    def select(task, options):
        key = dump(vars(task))
        x = extra[key]
        if x is None or not task.change:
            return decide(options, "unique")
        valid = []
        detail = {}
        for c in options:
            a, b = (assess(f, task.args, x) for f in (c.original, c.proposed))
            detail[c.name] = [a, b]
            if a and b:
                valid.append(c)
        choice = decide(valid, "unique")
        actions[digest(key)] = dict(selected=choice.name if choice else None, retained=detail)
        return choice

    result = simulate(ask, select)
    check(used == set(entries), "unused second calls")
    # Only the audit sees the rest of the suite.
    overlaps = {}
    for m, task in orders("t").values():
        x = extra[dump(vars(task))]
        if x is not None:
            uid = m["uid"]
            n = Counter(group for group, (args, _), _ in checks(uid) if dump(args) == dump(x))
            overlaps[uid] = dict(args=x, matching_calls=dict(n))
    return dict(simulation=result, eligible=actions, overlaps=overlaps, calls=len(used))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--execute-in", type=Path)
    p.add_argument("--output", type=Path, default=EXTRA)
    p.add_argument("--write", action="store_true")
    p.add_argument("--reverse", action="store_true")
    opt = p.parse_args()
    if opt.execute_in:
        collect(opt.execute_in, opt.output, opt.reverse)
    else:
        check(not opt.reverse, "reverse requires collection")
    data = analyze(opt.output)
    text = json.dumps(data, indent=2, sort_keys=True) + "\n"
    if opt.write:
        create(RESULT, text)
    check(RESULT.read_text() == text, "case screen result")
    print("Extra probes", data["calls"], data["overlaps"])
    for k, routes in data["simulation"]["totals"].items():
        print(k, {r:a["filtered"]["all"]["repair"] for r,a in routes.items()})
