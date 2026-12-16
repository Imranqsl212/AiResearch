"""Offline argument binding checks, with no package code or generated answer execution."""
import ast
from collections import Counter
import gzip
from inspect import Parameter, Signature
import json
import math
import re

from ..record import check, digest, dump
from ..release_defaults.paths import included
from ..release_defaults.archive import PIN
from .acquire import HERE, PINS, endpoints, load
from .owners import SAVE, groups


SEALED = {
    HERE / "cases.json": "23d3964b1bbc2fe5e392baffe7bb5efb60f568a92c33b212c46a087e5d3e8b2e",
    HERE / "screen.json.gz": "6bb3c53e8a9a8bf44df8f16ebaeb570659b535e7306c579f030f165073a4cf3c",
    PINS: "347f03712979fd095bc4a684b9f985f46453aea338d5d2bacbeab72940a31197",
    PIN: "f28f43fc481f7d2996b493ad40b02add127e7b4158ccc0ce08f7402bc7280eff",
    SAVE: "95d0de7fff872f8589b9e2668a25b9fd33eed502052e3cb8828a7b9d6a39d59a",
    HERE / "context.json": "333794f68b0fd5b733985ad853d1941e8299d1eac2d312c7259c12c66ecdb32d",
}


def scalar(text):
    check(isinstance(text, str) and text.isascii() and len(text) <= 60, "literal format")
    v = ast.literal_eval(text)
    check(type(v) in (bool, type(None), str, int, float) and repr(v) == text, "canonical scalar")
    check(type(v) is not float or math.isfinite(v), "nonfinite value")
    return v


def decode(node):
    if node is None:
        return Parameter.empty
    v = ast.literal_eval(node)
    if v is ...:
        return v
    return scalar(repr(v))


def reconstruct(text):
    """Convert a normalized signature to inspect parameters. Parse, never evaluate source."""
    tree = ast.parse("def measured" + text + ": pass")
    check(len(tree.body) == 1 and isinstance(tree.body[0], ast.FunctionDef), "signature")
    fn = tree.body[0]
    check(len(fn.body) == 1 and isinstance(fn.body[0], ast.Pass) and fn.returns is None, "body")
    args = fn.args
    check(not any(a.annotation for a in ast.walk(args) if isinstance(a, ast.arg)), "annotation")
    params = []
    pos = args.posonlyargs + args.args
    offset = len(pos) - len(args.defaults)
    for i, a in enumerate(pos):
        kind = Parameter.POSITIONAL_ONLY if i < len(args.posonlyargs) else Parameter.POSITIONAL_OR_KEYWORD
        default = Parameter.empty if i < offset else decode(args.defaults[i - offset])
        params.append(Parameter(a.arg, kind, default=default))
    if args.vararg:
        params.append(Parameter(args.vararg.arg, Parameter.VAR_POSITIONAL))
    for arg, value in zip(args.kwonlyargs, args.kw_defaults):
        params.append(Parameter(arg.arg, Parameter.KEYWORD_ONLY, default=decode(value)))
    if args.kwarg:
        params.append(Parameter(args.kwarg.arg, Parameter.VAR_KEYWORD))
    return Signature(params)


def probes(signature, arg, omitted, overrides):
    """Bind with the target omitted and with explicit values from both releases."""
    required = [p for p in signature.parameters.values() if p.default is Parameter.empty]
    pos = [object() for p in required if p.kind == Parameter.POSITIONAL_ONLY]
    kw = {p.name: object() for p in required if p.kind in
          (Parameter.POSITIONAL_OR_KEYWORD, Parameter.KEYWORD_ONLY)}
    results = []
    for expected, kwargs in [(omitted, kw)] + [(v, dict(kw, **{arg: v})) for v in overrides]:
        bound = signature.bind(*pos, **kwargs)
        bound.apply_defaults()
        actual = bound.arguments[arg]
        check(type(actual) is type(expected) and actual == expected, "binding mismatch")
        results.append(repr(actual))
    return results


def shape(signature):
    return [(p.name, p.kind, p.default is Parameter.empty) for p in signature.parameters.values()]


def verify_case(case, pins):
    arg = case["parameter"]
    versions = [case["old"], case["new"]]
    defaults = [scalar(endpoint["default"]) for endpoint in versions]
    check(defaults[0] != defaults[1], "indistinguishable")
    signatures = []
    replies = []
    check(len(pins) == 2, "two releases")
    for endpoint, pin, own, other in zip(versions, pins, defaults, reversed(defaults)):
        check(pin["sha256"] == endpoint["sha256"] and pin["url"] == endpoint["url"], "archive pin")
        check(pin["name"].endswith("-" + endpoint["version"] + ".tar.gz"), "version")
        check(included(endpoint["member"]) == case["module"], "normalized module")
        check(0 < endpoint["def_line"] <= endpoint["line"], "source line")
        check(re.fullmatch("[0-9a-f]{64}", endpoint["source_sha256"]), "module pin")
        sig = reconstruct(endpoint["signature"])
        signatures.append(sig)
        p = sig.parameters[arg]
        kind = {"kwonly": Parameter.KEYWORD_ONLY, "pos": Parameter.POSITIONAL_OR_KEYWORD}
        check(p.kind == kind[endpoint["kind"]], "parameter kind")
        original = probes(sig, arg, own, defaults)
        changed = sig.replace(parameters=[x.replace(default=other) if x.name == arg else x
                                           for x in sig.parameters.values()])
        patched = probes(changed, arg, other, defaults)
        check(original[0] != patched[0] and original[1:] == patched[1:], "intervention")
        replies.append([original, patched])
    check((shape(signatures[0]) == shape(signatures[1])) == case["same_shape"], "shape")
    return replies


def verify(cases, frame, screen):
    check(screen.keys() == frame.keys(), "incomplete screen")
    summary = Counter(projects=len(frame))
    eligible = {}
    for k, series in frame.items():
        pins = endpoints(series)
        row = screen[k]
        check([x["sha256"] for x in row["archives"]] == [x["sha256"] for x in pins], "pair coverage")
        if not pins:
            check(not row["candidates"], "missing sources")
            continue
        summary["paired"] += 1
        for f in row["archives"]:
            c = Counter(f["counts"])
            check(c["parsed"] + c["unreadable"] + c["too_big"] == c["files"], "module counts")
            summary.update(c)
        summary["excluded_parameters"] += len(row["excluded"])
        summary["changed_projects_before_exclusions"] += bool(row["excluded"] or row["candidates"])
        summary["changed_parameters"] += len(row["candidates"])
        if row["candidates"]:
            eligible[k] = row["candidates"][0]
    summary["eligible"] = len(eligible)
    selected = sorted(sorted(eligible, key=digest)[:100])
    check([x["project"] for x in cases] == selected, "project roster")
    for n, row in enumerate(cases, 1):
        case = row.copy()
        k = case["project"]
        check(case.pop("id") == f"R{n:03d}", "id")
        check(digest(dump(case)) == eligible[k], "altered selection")
        runs = verify_case(case, endpoints(frame[k]))
        summary["binding_checks"] += sum(len(values) for pair in runs for values in pair)
        summary["same_shape"] += case["same_shape"]
        summary["method"] += "." in case["function"]
        summary["has_none"] += "None" in (case["old"]["default"], case["new"]["default"])
        summary["decorated"] += case["old"]["decorated"] or case["new"]["decorated"]
        summary["placeholder"] += "..." in case["old"]["signature"] + case["new"]["signature"]
    summary["selected"] = len(selected)
    return dict(summary)


def replay():
    for path, expected in SEALED.items():
        check(digest(path.read_bytes()) == expected, f"altered {path.name}")
    cases = json.loads((HERE / "cases.json").read_bytes())
    screen = json.loads(gzip.decompress((HERE / "screen.json.gz").read_bytes()))
    counts = verify(cases, load(), screen)
    namespaces = json.loads(SAVE.read_bytes())
    counts["owner_proxies"] = len(groups(cases, namespaces))
    return counts


if __name__ == "__main__":
    print(dump(replay()))
