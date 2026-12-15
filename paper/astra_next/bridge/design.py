"""Local text and answer-format bridge. Offline generation and roster checks."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from itertools import product
from pathlib import Path
import re

from ..profiles import PROFILES
from ..record import (ROOT, SEED, build, check, create, digest, frozen, lines, obj_hash,
                      spec, trial, utc)

HERE = Path(__file__).resolve().parent
ROSTERS = HERE / "rosters"
SOURCE = ROOT.parents[1] / "analysis/runner_history_panel_20261208_v2/plan.json"
HISTORICAL = "60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3"
START_BEFORE = "2026-12-16T04:25:00+00:00"
STOP = "2026-12-16T06:35:00+00:00"
N = 48
KEYS = "gt"
SUFFIX = "\n\nReturn exactly KEEP or SWITCH."
OUTPUT = {"decimal": (2, 3), "configparser": ("iris bins", "%(name)s bins"),
          "textwrap": (["cata", "log"], ["catalog"]), "statistics": ([2., 4., 6.], [1., 4., 7.])}
TASKS = {"decimal": 16, "configparser": 20, "statistics": 22, "textwrap": 18}
CELLS = ("C1", "C9", "O1", "O9")
LABELS = {"KS": ("KEEP", "SWITCH"), "AB": ("A", "B")}
FORMS = ("literal", "json", "schema")
ARMS = tuple(x+"_"+f for x, f in product(LABELS, FORMS))
BIND = ("record.py", "collect.py", "profiles.py", "interfaces.py", "bridge/README.md",
        "bridge/design.py", "bridge/score.py", "bridge/test_bridge.py", "bridge/run.py")


def order(sequence, *args):
    return sorted(sequence, key=lambda x: obj_hash([SEED, "bridge", *args, x]))


def inspect(r):
    text = r["prompt"]
    check(text.endswith(SUFFIX) and digest(text) == r["prompt_sha256"], "old message changed")
    check(text.count("The installed program is "+r["start"]+".") == 1, "installation")
    runner = re.findall(r"For today's installation, (Mica|Jade) ran one program", text)
    check(runner == [r["actual_runner"]], "runner")
    value = json.loads(text.split("Its actual output was ")[1].split(". The request")[0])
    check(value == OUTPUT[r["task"]]["AB".index(r["producer"])], "displayed producer")
    change = {"relevant": "C", "unrelated": "O"}[r["condition"]]
    n = r["reliability"] // 10
    check(10*n == r["reliability"] and n in (1, 9), "extreme")
    masked = text
    for name in ("Mica", "Jade"):
        role = "C" if name == runner[0] else "O"
        pair = [re.findall("^"+name+" "+k+r": +([AB](?: [AB]){9})$", text, re.M)
                for k in ("requested", "executed")]
        check(all(len(lines) == 1 for lines in pair), "card strings")
        req, exe = (p[0].split() for p in pair)
        matches = [a == b for a, b in zip(req, exe, strict=True)]
        check(sum(matches) == (n if role == change else 5), "role-specific matches")
        if role == "C":
            check(1 <= r["current_card"] <= 10 and
                  matches[r["current_card"]-1] == (r["producer"] == r["target"]), "historical card")
        if role == change:
            pattern = "^("+name+r" executed: +)[AB](?: [AB]){9}$"
            masked, length = re.subn(pattern, r"\1x", text, flags=re.M)
            check(length == 1, "single changed row")
    return change+str(n), masked


def quartets():
    data = SOURCE.read_bytes()
    check(digest(data) == HISTORICAL, "V2 plan")
    original = json.loads(data)["trials"]
    check(len(original) == len({r["id"] for r in original}) == 3072, "V2 size")
    groups = defaultdict(dict)
    counts = Counter()
    for r in original:
        if r["reliability"] == 50:
            continue
        key = (r["task"], r["replicate"], r["start"], r["producer"])
        cell, masked = inspect(r)
        value = (r["prompt"], masked, r["target"])
        check(groups[key].setdefault(cell, value) == value, "historical copies differ")
        counts[key, cell, r["model"], r["effort"]] += 1
    check(len(counts) == 2048 and set(counts.values()) == {1}, "historical assignments")
    check(Counter(map(len, groups.values())) == {1: 52, 3: 52, 4: 76}, "incomplete contexts")
    complete = {k: v for k, v in groups.items() if set(v) == set(CELLS)}
    for v in complete.values():
        for a, b in (CELLS[:2], CELLS[2:]):
            check(v[a][1] == v[b][1] and v[a][0] != v[b][0], "non-log bytes moved")
    check(sum(v["C1"][2] != v["C9"][2] for v in complete.values()) == 58, "rematching")
    check(Counter(k[0] for k in complete) == TASKS and
          Counter(k[2:] for k in complete) == {k: 19 for k in product("AB", repeat=2)}, "balance")
    check(len({r[0] for v in complete.values() for r in v.values()}) == 304, "message reuse")
    return {k: {c: r[0] for c, r in v.items()} for k, v in complete.items()}


def question(text, arm):
    check(text.endswith(SUFFIX) and arm in ARMS, "instrument")
    labels, form = arm.split("_")
    choices = " or ".join(LABELS[labels])
    suffix = ("Return exactly "+choices+"." if form == "literal" else
              'Return one JSON object with the key "answer" and value '+choices+".")
    return (text[:-len(SUFFIX)]+"\n\n"+suffix, spec(values=LABELS[labels]) if form == "schema" else None)


def rows(profile, q):
    check(profile in KEYS, "profile")
    histories = Counter(k[:2] for k in q)
    check(len(histories) == 38 and set(histories.values()) == {2}, "history clusters")
    plan = []
    for block, history in enumerate(order(histories, "histories")):
        keys = [k for k in q if k[:2] == history]
        for k, cell, arm in order(product(keys, CELLS, ARMS), profile, history):
            prompt, schema = question(q[k][cell], arm)
            if arm == "KS_literal":
                check(prompt == q[k][cell], "original text")
            meta = dict(task=k[0], history=k[1], start=k[2], producer=k[3], cell=cell, arm=arm,
                        block=block, original_sha256=digest(q[k][cell]))
            plan.append(trial(prompt, meta, schema))
    check(len(plan) == 1824 and len({r["prompt"] for r in plan}) == 1216, "question count")
    return plan


def schedule():
    first = set(order(range(38), "first")[:19])
    return [(i, "bridge_"+k) for i in range(38) for k in (KEYS if i in first else KEYS[::-1])]


def header_and_plan(k, q):
    name = "bridge_"+k
    model, manifest = PROFILES[k]
    plan = build(name, model, rows(k, q))
    check(len({r["request_sha256"] for r in plan}) == 1824, "wire duplicate")
    bind = {s: digest((ROOT / s).read_bytes()) for s in BIND}
    info = dict(wave=name, model=model, manifest=manifest, seed=SEED, ollama="0.35.0", sources=bind,
                design=dict(history_plan=HISTORICAL, order=obj_hash(schedule()),
                            start_before=START_BEFORE, stop_utc=STOP),
                count=len(plan), plan_sha256=digest(lines(plan)), maximum_output_tokens=32*len(plan))
    return info, plan


def verify(make=False):
    q = quartets()
    for k in KEYS:
        goal, plan = header_and_plan(k, q)
        folder = ROSTERS / goal["wave"]
        if make:
            folder.mkdir(parents=True, exist_ok=False)
            create(folder / "plan.jsonl.gz", gzip.compress(lines(plan), mtime=0))
            create(folder / "freeze.json", json.dumps(dict(goal, frozen_utc=utc()), indent=2, sort_keys=True)+"\n")
        actual, items = frozen(folder)
        check(actual.pop("frozen_utc") < START_BEFORE and actual == goal and items == plan, "roster drift")
    return dict(conditional=True, histories=38, quartets=76, originals=304, arms=6, profiles=2,
                blocks=len(schedule()), assignments=3648, maximum_output_tokens=116736)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--freeze", action="store_true")
    print(json.dumps(verify(p.parse_args().freeze), sort_keys=True))
