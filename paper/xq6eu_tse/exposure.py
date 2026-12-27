"""Audit data separation and incidental overlap with allowed prompt material.

All frozen hypotheses, cases and weights are retained. No software under test
and no model service is invoked. See EXPOSURE.md for the comparison boundary.
"""
from __future__ import annotations

import argparse
import ast
from dataclasses import replace
from fractions import Fraction as F
from pathlib import Path
import sys
import textwrap

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from design import (BITS, PROFILES, clients, literal, outcome, schedule, show, text_hash,
                    type_tree)
from provenance import lock
from records import HERE, PIDS, Source, decode, pretty, render, require, sha, tabulate, wire
from streams import MODES, VALID, read_all


def visible_only(c):
    """No checks, hidden inputs, outputs, masks, reference traces or split digests."""
    x = c.spec
    projected = {k:x[k] for k in ("imports","body","options","setting")}
    projected["inputs"] = x["inputs"][:1]
    code = "{}\n\ndef run(x, {}):\n{}\n".format(x["imports"],x["setting"],
                                                textwrap.indent(x["body"], "    "))
    require(c.code == code, "source depends on split " + c.pid)
    return replace(c, spec=projected, source_hashes={}, trace="", code=code, tests=(), checks=())


def check_calibration_order(task, text, client):
    """Inspect the calibration list separately from the menu and posterior rows."""
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith("Calibration input x = ")]
    if task.arm in ("copy", "named"):
        require(not starts, "calibration on direct control")
        return
    require(len(starts) == 1, "missing or duplicate calibration list")
    j = starts[0] + 1
    options = client.spec["options"]
    expected = [f"{client.spec['setting']}={options[i]!r} {show(client.calibration[i])}"
                for i in (0, 1)]
    require(lines[j:j+3] == expected + ["Each setting was equally likely to be requested."],
            "calibration order or association changed")


def message_test(data, full):
    # Every reconstructed prompt and serving request still has to match its raw hash.
    short = {k:visible_only(c) for k,c in full.items()}
    checks = {}
    for mode in MODES:
        original = schedule(full, mode)
        reduced = schedule(short, mode)
        require(original == reduced, "message changed after masking evaluation inputs " + mode)
        for task, text in reduced:
            check_calibration_order(task, text, short[task.pid])
        checks[mode] = dict(prompts=len(reduced), profiles=len(MODES[mode]),
                            requests=len(reduced)*len(MODES[mode]),
                            messages_sha256=sha(wire([text for _,text in reduced])))
    bank, _, _ = read_all(data, short)
    require(all(len(bank[mode,p]) == row["prompts"] and all(d.request for d in bank[mode,p].values())
                for mode,row in checks.items() for p in MODES[mode]), "missing request digest")
    return checks, bank


def source_literals(code):
    """Whole literal expressions and their literal subexpressions in the fixed visible code."""
    for n in ast.walk(ast.parse(code)):
        if not isinstance(n,(ast.Constant,ast.Dict,ast.List,ast.Tuple,ast.UnaryOp)):
            continue
        try:
            yield ast.literal_eval(n)
        except (ValueError,TypeError):
            continue


def exposed_categories(c):
    # Include the entire visible outcomes as serialized by the prompt generator.
    # We do not split arbitrary returned strings into substrings or references.
    return {"calibration":[c.spec["inputs"][0]], "option":c.spec["options"],
            "code":list(source_literals(c.code)),
            "shown":[r[1] for r in c.calibration if r[0]=="value"]}


def classify(value, categories):
    native = literal(type_tree(value))
    ordered = literal(value)
    exact = [k for k,values in categories.items() if any(native==literal(type_tree(v)) for v in values)]
    projected = [k for k,values in categories.items() if any(ordered==literal(v) for v in values)]
    require(set(exact) <= set(projected), "ambiguous overlap")
    return " ".join(exact), " ".join(projected)


def output_matches(c, pair):
    displayed = {show(o) for o in c.calibration}
    # In addition to the visible string, compare underlying type-tagged results.
    types = {outcome(c.pid,c.spec["exceptions"],o) for o in c.calibration}
    visible_hits = [i for i,x in enumerate(pair) if show(x) in displayed]
    exact_hits = [i for i,x in enumerate(pair) if outcome(c.pid,c.spec["exceptions"],x) in types]
    require(set(exact_hits) <= set(visible_hits), "different result representations")
    return visible_hits, exact_hits


def item_contrast(bank, pid):
    """Expected reduction on one distinguishing input, averaged over profiles and layouts.

    Enumerate both latent requests under each rate. A hidden choice occurs twice
    in this arithmetic but there is only one observed reply for it.
    """
    gains = []
    for profile in PROFILES:
        stream = bank["main",profile]
        values = []
        for t, hidden in stream.items():
            if t.pid != pid or t.arm != "hidden":
                continue
            for r in (1,9):
                revealed = stream[t._replace(arm="stated", rate=r)]
                require(revealed.state == hidden.state == VALID, "binary item decomposition")
                w = [F(1,2) if t.obs == 2 else F(r if t.obs==truth else 10-r,10) for truth in BITS]
                require(sum(w)==1, "request probabilities")
                values.append(sum(mass*(int(hidden.choice!=truth)-int(revealed.choice!=truth))
                                  for truth,mass in enumerate(w)))
        require(len(values) in (8,16), "per-input grid")
        gains.append(sum(values)/len(values))
    return sum(gains)/len(gains)


def items(src, panel, bank):
    for pid in PIDS:
        c = panel[pid]
        cats = exposed_categories(c)
        calls = src.obj(f"Inputs/Executions/{pid}-0.json")["calls"]
        contrast = item_contrast(bank,pid)
        for i,x in enumerate(c.spec["inputs"][1:],1):
            exact, projected = classify(x,cats)
            require("calibration" not in projected, "evaluation also used as a calibration input")
            flags, identical = output_matches(c,calls[i]["explicit"])
            different = int(c.checks[0] != c.checks[1]) if i==1 else c.mask[i-2]
            category = ("both" if projected and flags else "input" if projected else
                        "output" if flags else "neither")
            yield dict(project=pid, index=i, split="check" if i==1 else "withheld",
                       input_sha256=text_hash(literal(x)), exact=exact, projected=projected,
                       visible_0=int(0 in flags), visible_1=int(1 in flags), typed_hits=len(identical),
                       category=category, different=different,
                       contribution="" if i==1 else str(different*contrast/(8*len(panel))))


def summarize(rows, design):
    result = dict(schedules=design, requests=sum(r["requests"] for r in design.values()))
    require(result["requests"] == 14534, "scope")
    hidden_contrast = F(0)
    for part in ("check","withheld"):
        subset = [x for x in rows if x["split"]==part]
        n = 30 if part=="check" else 240
        require(len(subset)==n and len({(x["project"],x["index"]) for x in subset})==n,
                "coverage " + part)
        classes = {}
        for key in ("both","input","output","neither"):
            group = [x for x in subset if x["category"]==key]
            info = dict(inputs=len(group), projects=len({x["project"] for x in group}),
                        different=sum(x["different"] for x in group))
            if part=="withheld":
                delta = sum((F(x["contribution"]) for x in group),F())
                info.update(exact=str(delta), contribution_pp=round(float(100*delta),10))
                hidden_contrast += delta
            classes[key] = info
        require(sum(x["inputs"] for x in classes.values())==n, "partition")
        result[part] = dict(inputs=n, exact_inputs=sum(bool(x["exact"]) for x in subset),
                            projected_inputs=sum(bool(x["projected"]) for x in subset),
                            pairs_with_display_match=sum(x["visible_0"] or x["visible_1"] for x in subset),
                            individual_display_matches=sum(x["visible_0"]+x["visible_1"] for x in subset),
                            individual_type_matches=sum(x["typed_hits"] for x in subset), classes=classes)
    base = decode((HERE/"results/summary.json").read_bytes())["primary"]
    require(hidden_contrast == F(base["exact_delta"]), "item contributions disagree with H1")
    result["exact_delta"] = str(hidden_contrast)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    with Source() as src:
        lock(src)
        panel = clients(src)
        checks, bank = message_test(src,panel)
        rows = list(items(src,panel,bank))
        summary = summarize(rows,checks)
    render(HERE/"results/exposure.csv",tabulate(rows),args.write)
    render(HERE/"results/exposure.json",pretty(summary),args.write)
    print("Masked all non-calibration inputs and verified",summary["requests"],"request hashes.")
    print("Prompt-value overlap and per-input H1 contributions checked on",len(rows),"items.")


if __name__ == "__main__":
    main()
