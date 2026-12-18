"""Enumerate literal interpretations from the independent prompt and receipt reader."""
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
import ast

from . import recount

RESULTS = Path(__file__).resolve().parents[1]/"results"
FORMS = ("spelling", "equivalent", "literal", "letter", "assignment", "call", "unresolved",
         "fenced", "unquoted", "unquoted_call", "extra_arguments")
SIDES = ("new", "old")


def possible(records, protect, share):
    """Assign each free key both physical choices. All policies are fit in sample."""
    fixed, queries = 0, {}
    for position, (menu, raw, chosen, goal) in enumerate(records):
        if protect and chosen != recount.INVALID:
            fixed += int(chosen == goal)
        else:
            key = (menu, raw) if share else position
            queries.setdefault(key, []).append(goal)
    best, n = 0, 0
    for guesses in product(SIDES, repeat=len(queries)):
        n += 1
        score = fixed + sum(goals.count(x) for goals, x in zip(queries.values(), guesses))
        best = max(best, score)
    return best, n


def enumerate_block(records):
    assert len(records) == 4 and all({target for a, _, _, target in records if a == side}
                                     == set(SIDES) for side in SIDES)
    counts = dict(observed=sum(r[2] == r[3] for r in records),
                  rejected=sum(r[2] == recount.INVALID for r in records),
                  errors=sum(r[2] in SIDES and r[2] != r[3] for r in records))
    policies = 0
    for label, protect, share in [("credit", True, False), ("consistent", True, True),
                                  ("lookup", False, True)]:
        counts[label], n = possible(records, protect, share)
        policies += n
    for name in ("observed", "credit", "consistent", "lookup"):
        counts[name+"_pass"] = int(counts[name] == len(records))
    return counts, policies


def accepted_path(text, strict, recovered, row):
    """Identify accepted forms independently after computing the choice from the prompt."""
    if strict in SIDES:
        assert recovered == strict
        return ["spelling" if row[strict]["default"] == text.strip() else "equivalent"]
    if recovered == recount.INVALID:
        return ["unresolved"]
    flags = []
    lines = text.strip().splitlines()
    if len(lines) > 2 and lines[-1] == "```" and lines[0].strip() in ("```", "```python"):
        flags.append("fenced")
        text = "\n".join(lines[1:-1])
    if text.strip() in ("A", "B"):
        return ["letter", *flags]
    literal = recount.scalar(recount.parse(text))
    want = recount.scalar(recount.parse(row[recovered]["default"]))
    if literal != want and literal and literal[0] is str:
        flags.append("unquoted")
        text = literal[1]
    if recount.scalar(recount.parse(text)) == want:
        return ["literal", *flags]
    stmt, = recount.parse(text, "exec")
    if isinstance(stmt, ast.Assign):
        return ["assignment", *flags]
    call = stmt.value
    assert isinstance(call, ast.Call)
    if any(call.args) or any(arg.arg != row["parameter"] for arg in call.keywords):
        flags.append("extra_arguments")
    if "unquoted" in flags:
        flags.append("unquoted_call")
    return ["call", *flags]


def main():
    totals = json.loads((RESULTS/"formatting.json").read_bytes())
    with (RESULTS/"formatting.csv").open(encoding="utf-8", newline="") as handle:
        table = list(csv.DictReader(handle))
    keys = ("series", "reader", "case", "task")
    saved = {tuple(row[k] for k in keys): {k:int(x) for k, x in row.items() if k not in keys}
             for row in table}
    assert len(saved) == len(table)
    data = recount.collect()
    cases = json.loads((recount.BASE/"release_expansion/cases.json").read_bytes())
    by_id = {row["id"]:row for row in cases}
    n_policies, n_forms = 0, 0
    assert set(totals) == {"release_t", "release_c", "release_m"}
    for code, report in totals.items():
        raw = recount.read_wave(code)[1]
        group = defaultdict(list)
        forms = defaultdict(Counter)
        for i, record in data["waves"][code]["grades"].items():
            site, _, menu, _, arm, target, strict, recovered = record
            if strict is None:
                assert i not in raw and recovered is None
                continue
            task = {"keep":"direct", "change":"direct", "high":"evidence",
                    "low":"evidence", "mask":"mask"}[arm]
            n_forms += 1
            forms[task].update(accepted_path(raw[i], strict, recovered, by_id[site]))
            if target:
                for kind, choice in (("primary", strict), ("secondary", recovered)):
                    group[kind, site, task].append((menu, raw[i], choice, target))
        summaries = defaultdict(Counter)
        for (kind, site, task), records in group.items():
            scores, n = enumerate_block(records)
            n_policies += n
            assert scores == saved.pop((code, kind, site, task)), (code, kind, site, task)
            summaries[task, kind].update(dict(scores, sites=1))
        for (task, kind), row in summaries.items():
            assert dict(row) == report[task][kind]
        for task, row in forms.items():
            assert {k:row[k] for k in FORMS} == {k:v for k,v in report[task].items()
                                                if k not in ("primary", "secondary")}, (code, task)
    assert not saved and n_forms == 1470 and len(table) == 588
    print("Reconstructed", n_forms, "forms and evaluated", n_policies, "assignments on",
          len(table), "blocks including alternative readings.")


if __name__ == "__main__":
    main()
