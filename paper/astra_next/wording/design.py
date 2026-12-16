"""Generate all 2^3 prompt cells and independently rebuild the two frozen rosters."""
from argparse import ArgumentParser
from collections import Counter
import gzip
from itertools import product
import json
from pathlib import Path

from ..clarify.plan import ticket
from ..transfer.plan import SOURCES, corpus
from ..profiles import PROFILES
from ..record import (ROOT, SEED, build, check, create, digest, dump, frozen, lines, obj_hash,
                      trial, utc)

HERE = Path(__file__).resolve().parent
ROSTERS = HERE/"rosters"
START_BEFORE = "2026-12-16T09:30:00+00:00"
STOP = "2026-12-16T14:15:00+00:00"
CELLS = tuple(f"{i:03b}" for i in range(8))
NAME = "order-instructions-v1"
N = 32
PROFILES_USED = "gt"
WILLIAMS = (0, 1, 7, 2, 6, 3, 5, 4)


def order(items, *parts):
    return sorted(items, key=lambda x: obj_hash([NAME, SEED, *parts, x]))


def projects():
    return order(corpus(), "projects")


def schedule():
    first = set(order(range(10), "first")[:5])
    return [(i, "wording_"+p) for i in range(10) for p in ("gt" if i in first else "tg")]


def request(uid, s, y, cell, block):
    check(cell in CELLS, "unknown instruction")
    text, fixed, explicit = [int(a) for a in cell]
    parent = ticket(uid, s, y)
    prefix, sep, _ = parent["prompt"].partition("Implementation order. ")
    check(sep and prefix.endswith("\n"), "template boundary")
    labels = parent["meta"]["labels"]
    target = ("Required mode: "+labels[y]+"." if not text else
              "Required behavior: "+corpus()[uid][0]["contracts"][y])
    begin = ("Give" if fixed else
             "If the installed code meets that requirement, reply KEEP. Otherwise give")
    shape = ("Preserve parameter names, order and which arguments are optional. "
             "Default values may change to meet the requirement. Continue to honor explicitly supplied options."
             if explicit else "Keep the public parameters and support explicit options.")
    end = "the code block" if fixed else "KEEP or the code block"
    prompt = (prefix+sep+target+"\n"+begin+" the complete replacement Python function in one fenced "
              "python code block. Only this function may change. Use the available imports and constants. "
              +shape+" Reply with only "+end+". No explanation.")
    check((prompt == parent["prompt"]) == (cell == "000"), "original order")
    return trial(prompt, dict(parent["meta"], block=block, arm=cell), limit=1152, ctx=4096)


def rows(p):
    check(p in PROFILES_USED, "profile")
    result, seq = [], []
    # Permute cells and square rows afresh every eight ticket blocks.
    for b, uid in enumerate(projects()):
        for j, (s, y) in enumerate(order(product((0, 1), repeat=2), "order", p, b)):
            square, pos = divmod(b*4+j, 8)
            step = order(range(8), p, square, "step")[pos]
            codes = order(CELLS, p, square, "labels")
            block = [codes[(step+i) % 8] for i in WILLIAMS]
            seq.append(block)
            result.extend(request(uid, s, y, cell, b) for cell in block)
    pos = Counter((c, j) for block in seq for j, c in enumerate(block))
    pair = Counter((u, v) for block in seq for u, v in zip(block, block[1:]))
    check(len(pos) == 64 and set(pos.values()) == {5}, "position imbalance")
    check(len(pair) == 56 and set(pair.values()) == {5}, "carryover imbalance")
    check(len(result) == 10*N == len({r["prompt"] for r in result}), "duplicate")
    return result


def header_plan(p):
    model, manifest = PROFILES[p]
    wave = "wording_"+p
    items = build(wave, model, rows(p))
    paths = set(SOURCES) | {
        "decision/core.py", "clarify/plan.py", "clarify/score.py", "clarify/delivery.py",
        "identity/rosters.sha256", "identity/usage.py", "disposition/schedule.py",
        "usage/reader.py", "wording/PROTOCOL.md", "wording/__init__.py", "wording/design.py",
        "wording/score.py", "wording/run.py", "wording/usage.py", "wording/test_wording.py"}
    sources = {s: digest((ROOT/s).read_bytes()) for s in sorted(paths)}
    design = dict(name=NAME, order=obj_hash(schedule()), projects=projects(),
                  start_before=START_BEFORE, stop_utc=STOP)
    h = dict(wave=wave, model=model, manifest=manifest, seed=SEED, ollama="0.35.0", design=design,
             count=len(items), maximum_output_tokens=len(items)*1152, plan_sha256=digest(lines(items)),
             sources=sources)
    return h, items


def verify(make=False):
    sets = []
    for p in PROFILES_USED:
        h, items = header_plan(p)
        path = ROSTERS/h["wave"]
        if make:
            check(utc() < START_BEFORE, "late freeze")
            path.mkdir(parents=True, exist_ok=False)
            create(path/"plan.jsonl.gz", gzip.compress(lines(items), mtime=0))
            create(path/"freeze.json", json.dumps(dict(h, frozen_utc=utc()), indent=2, sort_keys=True)+"\n")
        actual, plan = frozen(path)
        check(actual.pop("frozen_utc") < START_BEFORE and actual == h and plan == items, "changed plan")
        sets.append({i["prompt"] for i in plan})
    check(sets[0] == sets[1], "unmatched prompts")
    return dict(conditional=True, per_profile=320, distinct=len(sets[0]), attempts=640,
                maximum_output_tokens=737280, combined=39678, combined_cap=4523392)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true")
    print(dump(verify(parser.parse_args().freeze)))
