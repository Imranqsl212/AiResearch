"""Reconstruct JS delivery and scores from stored per-input outputs. No subprocesses."""
from collections import Counter
from dataclasses import replace
import gzip
import re

from .archive import encode, loads, require, sha
from .design import group
from .tally import Outcome, choice, paired, pairs, total

FAILURES = {"syntax", "interface", "exception", "pending", "type", "size", "timeout", "memory"}
VIEWS = ("raw", "posterior", "confirmed")
MODES = ("one", "edit")


def portable(value):
    # The archived evaluator envelope escapes Unicode, including lone UTF-16
    # surrogates. Canonical JSON also distinguishes the boolean false from 0.
    return encode(value, ascii_only=True)


def delivery(end):
    if end["finish"] != "stop":
        return None
    text = end["response"].strip()
    if text == "KEEP":
        return text
    m = re.fullmatch(r"\x60{3}(?:javascript|js)?[ \t]*\r?\n(.+?)\r?\n\x60{3}", text, re.S)
    if m and m[1].strip() and chr(96) * 3 not in m[1]:
        return m[1] + "\n"
    return None


def execution_key(runner, binary, task, source, value):
    # The outer hash uses UTF-8 JSON. The embedded input string is ASCII JSON
    # with original member order, which matters for query serialization.
    text = encode(value, ascii_only=True, ordered=True).decode("ascii")
    return sha(encode([runner, binary, task, sha(source), text]))


def status_of(receipt):
    status = receipt["status"]
    if status == "ok":
        require(set(receipt) == {"status", "output"}, "malformed JS output")
    elif status == "process":
        require(set(receipt) == {"status", "exit"} and type(receipt["exit"]) is int and receipt["exit"] != 0,
                "malformed JS process receipt")
    else:
        require(status in FAILURES and set(receipt) == {"status"}, "unknown JS evaluation status")
    return status


class Receipts:
    def __init__(self, archive, binding):
        envelope = loads(archive)
        data = envelope["data"]
        self.digest = sha(portable(data))
        require(portable({"data": data, "sha256": self.digest}) + b"\n" == archive,
                "JS archive digest or serialization drift")
        require(set(data) == {"binding", "binary", "entries", "grades"} and data["binding"] == binding,
                "JS archive binding mismatch")
        self.runner, self.binary = binding["runner"], data["binary"]
        require(re.fullmatch("[0-9a-f]{64}", self.binary), "invalid JS binary identity")
        self.entries, self.grades = data["entries"], data["grades"]
        require(type(self.entries) is dict and type(self.grades) is list, "malformed JS execution archive")
        self.used = set()
        self.calls = 0

    def lookup(self, task, source, value):
        key = execution_key(self.runner, self.binary, task, source, value)
        require(key in self.entries, f"missing archived JS execution for {task}")
        self.used.add(key)
        self.calls += 1
        return self.entries[key]

    def close(self, grades):
        require(self.used == self.entries.keys(), "unused JS execution")
        require(len(grades) == len(self.grades), "wrong number of archived JS grades")
        for position, (ours, archived) in enumerate(zip(grades, self.grades), 1):
            require(portable(ours) == portable(archived),
                    f"archived JS grades disagree with recount at assignment {position}")
        return {
            "archive_payload_sha256": self.digest, "runner": self.runner, "binary": self.binary,
            "distinct_executions": len(self.used), "file_input_uses": self.calls,
            "reused_file_input_uses": self.calls - len(self.used), "verified_grades": len(grades),
        }


def evaluate_file(x, source, case, archive):
    tests = case["examples"]
    require(len(tests) == 8, "incomplete JS fixture")
    matches = [0, 0]
    statuses = []
    for example in tests:
        receipt = archive.lookup(x.task, source, example["input"])
        status = status_of(receipt)
        statuses.append(status)
        if status == "ok":
            result = portable(receipt["output"])
            for side, expected in enumerate(example["outputs"]):
                matches[side] += result == portable(expected)
    winners = [i for i, count in enumerate(matches) if count == len(tests)]
    require(len(winners) <= 1, "both JS modes satisfied")
    value = winners[0] if winners else None
    if source in case["files"]:
        require(value == case["files"].index(source), "archived JS reference execution mismatch")
    return value, matches, tuple(statuses)


def classify(x, row, end, cases, archive):
    detail = {}
    if x.mode == "one":
        result = choice(x, end)
    else:
        source = delivery(end)
        if source is None:
            result = Outcome(x, None, end["input_tokens"], "invalid")
        elif source == "KEEP":
            result = Outcome(x, x.start, end["input_tokens"], "keep")
        else:
            case = cases[x.task]
            value, matches, statuses = evaluate_file(x, source, case, archive)
            kind = "same" if source == case["files"][x.start] else "change"
            result = Outcome(x, value, end["input_tokens"], kind, statuses)
            detail = {"matches": matches, "status": statuses, "source_sha256": sha(source)}
    # Build the independent record before comparing any stored grade.
    check = dict(x.metadata("js_transfer"), trial_id=row["trial_id"], joint=result.value,
                 kind=result.kind, valid=result.kind != "invalid", **detail)
    check.update({k: end[k] for k in ("finish", "input_tokens", "output_tokens", "seconds")})
    return result, check


def reconstruct(root, roster, design, ends, archive_info, cases):
    runner = loads((root / "js_grading/receipt.json").read_bytes())["runner"]
    binding = {"freeze": sha(encode(roster.header)), "seal": archive_info["seal_file_sha256"], "runner": runner}
    path = root / "js_transfer" / f"grades_{roster.wave[-1]}.json.gz"
    bank = Receipts(gzip.decompress(path.read_bytes()), binding)
    classified = [classify(x, row, end, cases, bank)
                  for x, row, end in zip(design.problems, roster.rows, ends, strict=True)]
    results, grades = zip(*classified)
    return results, bank.close(grades)


def guarded(rows):
    # Only malformed or length-limited deliveries trigger retention. A parsed
    # file satisfying neither reference receives zero under both rules.
    return [replace(r, value=r.x.start) if r.kind == "invalid" else r for r in rows]


def delivery_counts(rows):
    files = [r for r in rows if r.kind in ("same", "change")]
    result = total(rows)
    counts = Counter(r.kind for r in rows)
    result.update({
        "choices": counts["choice"], "explicit_keep": counts["keep"],
        "identical_files": counts["same"], "changed_files": counts["change"],
        "failed_files": sum(r.value is None for r in files),
        "file_input_statuses": dict(Counter(s for r in files for s in r.statuses)),
    })
    return result


def cells(rows):
    grouped = group(rows, lambda r: (r.x.mode, r.x.view))
    return {mode: {view: delivery_counts(grouped[mode, view]) for view in VIEWS} for mode in MODES}


def contrasts(table):
    metrics = (
        ("expected_correct_tenths", "possible_tenths"), ("preservation_earned", "preservation_possible"),
        ("repair_earned", "repair_possible"),
    )

    def contrast(*terms):
        out = {}
        for numerator, denominator in metrics:
            bases = {table[mode][view][denominator] for _, mode, view in terms}
            require(len(bases) == 1 and min(bases) > 0, "unequal JS contrast denominators")
            out[numerator] = sum(sign * table[mode][view][numerator] for sign, mode, view in terms)
            out[denominator] = bases.pop()
        return out

    return {
        "posterior_minus_raw": {m: contrast((1, m, "posterior"), (-1, m, "raw")) for m in MODES},
        "one_minus_edit": {v: contrast((1, "one", v), (-1, "edit", v)) for v in VIEWS},
        "raw_choice_gap_minus_posterior_choice_gap": contrast(
            (1, "one", "raw"), (-1, "edit", "raw"), (-1, "one", "posterior"), (1, "edit", "posterior")),
    }


def comparisons(rows):
    out = {}
    for view in VIEWS:
        same_view = [r for r in rows if r.x.view == view]
        out[view + "_one_to_edit"] = paired(pairs(same_view, lambda r: (r.x.context, r.x.n),
                                                  lambda r: r.x.mode == "edit"))
    for mode in MODES:
        uncertain = [r for r in rows if r.x.mode == mode and r.x.view != "confirmed"]
        out[mode + "_raw_to_posterior"] = paired(pairs(uncertain, lambda r: (r.x.context, r.x.n),
                                                       lambda r: r.x.view == "posterior"))
        for view in ("raw", "posterior"):
            subset = [r for r in uncertain if r.x.view == view]
            out[mode + "_" + view + "_1_to_9"] = paired(pairs(subset, lambda r: r.x.context, lambda r: r.x.n))
    return out


def summarize(rows, cases):
    result = {}
    for policy, scored in (("strict", rows), ("guarded", guarded(rows))):
        table = cells(scored)
        result[policy] = {"cells": table, "contrasts": contrasts(table), "pairs": comparisons(scored)}
    by_project = group(guarded(rows), lambda r: cases[r.x.task]["project"])
    result["guarded"]["by_package"] = {k: contrasts(cells(v)) for k, v in sorted(by_project.items())}
    result["guarded"]["omit_package"] = {
        k: contrasts(cells([r for name, items in by_project.items() if name != k for r in items]))
        for k in sorted(by_project)
    }
    return result
