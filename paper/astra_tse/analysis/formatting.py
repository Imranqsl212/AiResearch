"""Sensitivity of installation outcomes to the treatment of unusable literal responses.

No targets are used to interpret a response. Two further *bounds* use the
known targets. They are intentionally unattainable by a general parser.
"""
import ast
from argparse import ArgumentParser
from collections import Counter
from itertools import product
import re

from .archive import EDITION, INVALID, SIDS, check, load, plan
from .pairs import ARMS, value
from .produce import csv_bytes, json_bytes

OUT = EDITION / "results"
LITERAL = ("release_t", "release_m", "release_c")
FORMS = ("spelling", "equivalent", "literal", "letter", "assignment", "call", "unresolved")


def form(answer, options):
    """Describe the accepted path. Never run proposed code or use the desired choice."""
    text = answer.raw.strip()
    flags = Counter(fenced=0, unquoted=0, unquoted_call=0, extra_arguments=0)
    if answer.value != INVALID:
        kind = "spelling" if text == options[answer.value] else "equivalent"
    elif answer.recovered == INVALID:
        kind = "unresolved"
    else:
        fence = re.fullmatch(r"```(?:python)?\s*\n(.*)\n```", text, re.S)
        if fence:
            flags["fenced"] = 1
            text = fence[1].strip()
        accepted = plan.scalar(options[answer.recovered])
        if plan.scalar(text) == accepted:
            kind = "literal"
        elif text in ("A", "B"):
            kind = "letter"
        else:
            scalar = plan.scalar(text)
            if scalar and scalar[0] == "str":
                flags["unquoted"] = 1
                text = scalar[1].strip()
            if plan.scalar(text) == accepted:
                kind = "literal"
            else:
                stmt, = ast.parse(text).body
                if isinstance(stmt, ast.Assign):
                    kind = "assignment"
                else:
                    check(isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call),
                          "unexpected route to a recovered value")
                    kind = "call"
                    flags["unquoted_call"] = flags["unquoted"]
                    flags["extra_arguments"] = int(bool(stmt.value.args) or len(stmt.value.keywords) > 1)
    return Counter({kind: 1}) + flags


def limits(choices, raw, targets):
    """One labeling and two opposing requests. The raw answers have two separate keys iff unequal."""
    check(len(choices) == len(raw) == 2 and set(targets) == {0, 1} and len(targets) == 2,
          "opposite pair")
    check(all(x in (0, 1, INVALID) for x in choices), "unexpected response")
    check(raw[0] != raw[1] or choices[0] == choices[1], "decoding depends on the request")
    hits = sum(x == y for x, y in zip(choices, targets))
    rejected = choices.count(INVALID)
    # With protected values, only a pair of identical rejections loses an extra point.
    blocked = int(raw[0] == raw[1] and rejected == 2)
    return dict(observed=hits, errors=2-hits-rejected, rejected=rejected,
                credit=hits+rejected, consistent=hits+rejected-blocked,
                lookup=2-int(raw[0] == raw[1]))


def block_limits(block, task, secondary):
    totals = Counter()
    for flip in (0, 1):
        arms = ARMS[task]
        answers = [block.answers[flip, k] for k in arms]
        scores = limits([value(a, secondary) for a in answers], [a.raw for a in answers],
                        [block.target(k) for k in arms])
        totals.update(scores)
    check(totals["observed"] <= totals["consistent"] <= totals["credit"] <= 4 and
          totals["consistent"] <= totals["lookup"] <= 4, "order of upper limits")
    out = dict(totals)
    out.update({name+"_pass": int(totals[name] == 4)
                for name in ("observed", "credit", "consistent", "lookup")})
    return out


def describe(blocks, frame, group):
    counts = Counter()
    for cid, b in blocks.items():
        options = [frame[cid][s]["default"] for s in SIDS]
        for flip, arm in product((0, 1), group):
            counts.update(form(b.answers[flip, arm], options))
    check(sum(counts[k] for k in FORMS) == 2*len(group)*len(blocks), "response taxonomy")
    return {k: counts[k] for k in (*FORMS, "fenced", "unquoted", "unquoted_call", "extra_arguments")}


def compute(frame, waves):
    records, summary = [], {}
    for code in LITERAL:
        blocks = waves[code]
        summary[code] = {key: describe(blocks, frame, group)
                         for key, group in {**ARMS, "mask": ("mask",)}.items()}
        for secondary, task in product((False, True), ARMS):
            key = "secondary" if secondary else "primary"
            sums = Counter()
            for cid in sorted(blocks):
                rec = block_limits(blocks[cid], task, secondary)
                records.append(dict(series=code, reader=key, case=cid, task=task, **rec))
                sums.update(rec)
            summary[code][task][key] = dict(sums, sites=len(blocks))
    return summary, records


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    frame, _, waves = load()
    summary, rows = compute(frame, waves)
    for name, raw in (("formatting.json", json_bytes(summary)), ("formatting.csv", csv_bytes(rows))):
        path = OUT/name
        if args.write:
            path.write_bytes(raw)
        check(path.read_bytes() == raw, name)
    print("Checked", len(rows), "site, task and reader combinations from",
          sum(len(waves[x])*10 for x in LITERAL), "literal replies.")


if __name__ == "__main__":
    main()
