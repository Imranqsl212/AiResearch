"""Reproduce authored alternative functions against both release trees."""
import argparse
import json
from pathlib import Path

from ..record import check, create, digest, dump
from ..transfer.checks import corpus, excerpt, wrapped
from ..transfer.grade import Bank, narrow
from ..extra_checks.study import run_case
from .design import ALIAS, HELP, HERE, PROBES, audit, reference, separators


def alias_code(entries):
    return '''def to_snake(camel: str) -> str:
    boundaries = %r
    codes = "".join("L" if ch.islower() else "U" if ch.isupper()
                    else "D" if ch.isdigit() else "_" for ch in camel) + "$"
    pieces = []
    for i, ch in enumerate(camel):
        if i and codes[i-1:i+2] in boundaries:
            pieces.append("_")
        pieces.append(ch.lower())
    return "".join(pieces)
''' % sorted(entries)


def help_code(first, drop, stop, width, retained):
    check(stop in (1,2), "expected a period rule")
    return r'''def make_default_short_help(help, max_length=45):
    words = (help.partition("\n\n")[0] if %s else help).split()
    if %s and words[:1] == ["\b"]:
        words = words[1:]
    output = []
    for word in words:
        output.append(word)
        if word.endswith(".") and (%s or not word.endswith("..")):
            break
    text = " ".join(output)
    if len(text) <= max_length + %d:
        return text
    while output and len(" ".join(output)) > max_length - %d:
        output.pop()
    return " ".join(output) + "..."
''' % (bool(first), bool(drop), stop == 1, width-45, 45-retained)


def alternatives():
    d = audit()
    for side in (0,1):
        for stage in ("exact", "required", "augmented"):
            gaps = d["alias"][side]["gaps"].get(stage, [])
            yield ALIAS, side, stage, alias_code(separators(side).symmetric_difference(gaps))
        for config in d["help"][side]["standalone"]:
            yield HELP, side, "-".join(map(str, config)), help_code(*config)


def supplemental(bank, uid, source, side):
    program = wrapped(uid, source)
    passed = []
    for x in PROBES[uid]:
        result = bank(program, [[x], {}])
        passed.append(result == dict(status="ok", output=reference(uid, x, side)))
    return passed


def measure(bank):
    for u in PROBES:
        for s, f in enumerate(corpus()[u][0]["files"]):
            check(all(supplemental(bank,u,f,s)), "release disagrees with independent probe")
    result = []
    for uid, side, label, source in alternatives():
        f = excerpt(uid, 0, source)
        check(narrow(f) and f == excerpt(uid, 1, source), "ineligible replacement")
        more = [item["name"] for item in run_case(uid, f, side, bank)]
        final = supplemental(bank, uid, f, side)
        trees = []
        for start in (0, 1):
            calls, release = bank.evaluate(uid, start, f)
            check(calls["complete"][side] and calls["all_calls_ok"], f"base check failed {uid} {label}")
            check(release["status"] == "ok", "incomplete tree evaluation")
            trees.append(release["passes"][side])
        result.append(dict(uid=uid, target=side, name=label, source=digest(f), tree=trees,
                           failed_extra=more, new_probes=final))
    check(len({r["source"] for r in result}) == len(result) == 18, "implementation inventory")
    check(all(all(r["tree"]) for r in result), "a control failed a required source test")
    for uid, expected in ((ALIAS, (6,4,2,2)), (HELP, (12,6,4,2))):
        subset = [r for r in result if r["uid"] == uid]
        earlier = [r for r in subset if not r["failed_extra"]]
        new_ok = lambda files: sum(all(r["new_probes"]) for r in files)
        check((len(subset),len(earlier),new_ok(subset),new_ok(earlier)) == expected,
              "changed discrimination by the independent test suites")
    return result


def controls(root=None):
    report = HERE/"design.json"
    bank = Bank(root=root, receipt=HERE/"controls.json.gz")
    data = dict(design=audit(), executions=measure(bank), counts=bank.close())
    if root is not None:
        create(report, json.dumps(data, indent=2, sort_keys=True)+"\n")
    check(dump(data) == dump(json.loads(report.read_bytes())), "changed version-space controls")
    return data


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute-in", type=Path, help="run only the authored controls in the frozen macOS evaluator")
    data = controls(p.parse_args().execute_in)
    print(data["counts"])
    for item in data["executions"]:
        print(item["uid"], item["target"], item["name"], item["tree"], item["failed_extra"], item["new_probes"])
