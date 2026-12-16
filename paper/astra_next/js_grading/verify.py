"""Finite, offline acceptance checks using only the authored reference files."""
import json
from functools import partial

from . import NODE, V8, execute, runner_digest
from .libraries import BY_CASE, CASES, HERE, sha


def require(condition, what):
    if not condition:
        raise RuntimeError(what)


def same(left, right):
    def canonical(value):
        return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))
    return canonical(left) == canonical(right)


def verify(build_dir):
    cases = (CASES / "cases.json").read_bytes()
    oracle = json.loads((CASES / "receipt.json").read_bytes())
    require(sha(cases) == oracle["sha256"]["cases.json"], "reference data changed")
    cases = json.loads(cases)
    require([c["id"] for c in cases] == list(BY_CASE), "unexpected case IDs")
    run = partial(execute, build_dir=build_dir)
    report = dict(node=NODE, v8=V8, runner=runner_digest(),
                  verifier=sha((HERE / "verify.py").read_bytes()),
                  cases_sha256=oracle["sha256"]["cases.json"], cases=len(cases),
                  comparisons=0, rejected_other_mode=0, rejected_constant=0,
                  rejected_wrong_files=0, controls=0, per_package={})
    for case in cases:
        case_id = case["id"]
        package = BY_CASE[case_id]
        examples = case["examples"]
        require(len(case["files"]) == 2 and len(examples) == 8, case_id)
        for mode, code in enumerate(case["files"]):
            predictions = []
            for index, example in enumerate(examples):
                label = f"{case_id} mode {mode} example {index}"
                try:
                    result = run(code, case_id, example["input"])
                except Exception as exc:
                    raise RuntimeError(f"infrastructure error in {label}") from exc
                require(result["status"] == "ok", f"{label} returned {result['status']}")
                require(same(result["output"], example["outputs"][mode]), f"wrong value in {label}")
                predictions.append(result["output"])
                report["comparisons"] += 1
                report["per_package"][package] = report["per_package"].get(package, 0) + 1
            require(any(not same(y, e["outputs"][1 - mode])
                        for y, e in zip(predictions[1:], examples[1:], strict=True)), "other mode passed")
            require(any(not same(predictions[0], e["outputs"][mode]) for e in examples[1:]),
                    "diagnostic constant passed")
            report["rejected_other_mode"] += 1
            report["rejected_constant"] += 1

    for case, code in zip(cases[:3], ("export const transform = () => null;",
                                     "export const transform = () => 1;",
                                     "export const transform = () => false;"), strict=True):
        diagnostic = case["examples"][0]
        result = run(code, case["id"], diagnostic["input"])
        require(result["status"] == "ok" and
                all(not same(result["output"], value) for value in diagnostic["outputs"]),
                "benign wrong file was not rejected")
        report["rejected_wrong_files"] += 1

    def check(code, category, output=None, *, case_id="C07", x=None):
        result = run(code, case_id, ["a", "b"] if x is None else x)
        expected = {"status": category}
        if category == "ok":
            expected["output"] = output
        require(same(result, expected), f"control {report['controls']} returned {result['status']}")
        report["controls"] += 1

    check("export function transform(x) { return x; }", "ok", ["a", "b"])
    check("import {stringify} from 'qs'; export {stringify as transform};",
          "ok", "z=3&a=2", case_id="C23", x={"z": 3, "a": 2})
    check("import * as csv from 'papaparse'; export const transform = x => csv.default.parse(x).data;",
          "ok", [["a", "b"]], x="a,b")
    check("export const transform = () => [Date.now(), +new Date()];", "ok", [0, 0])
    check("export const transform = async x => (await Promise.resolve(x)).length;", "ok", 2)
    for _ in range(2):
        check("let n = 0; export const transform = () => ++n;", "ok", 1)
    check("export function transform(", "syntax")
    check("export default x => x;", "interface")
    check("import qs from 'qs'; export const transform = x => qs.stringify(x);", "interface")
    check("export function transform() { throw new Error('oops'); }", "exception")
    check("export const transform = () => new Promise(() => {});", "pending")
    for body in ("NaN", "undefined", "({x: undefined})", "[, 1]", "new Map()", "1n"):
        check("export const transform = () => " + body, "type")
    check("export const transform = () => 'x'.repeat(16384);", "size")
    check(" " * 8193, "size")
    check("function fib(n) { return n < 2 ? n : fib(n-1) + fib(n-2); } "
          "export const transform = () => fib(48);", "timeout")
    require(not same(False, 0) and not same(["a", "b"], ["b", "a"]), "type/order control")
    require(same({"one": 1, "two": 2}, {"two": 2, "one": 1}), "object order")
    return report
