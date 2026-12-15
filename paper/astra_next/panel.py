"""Finite tests of history-sensitive choices on four fixed client programs."""
from collections import Counter
import argparse
from itertools import product
import json
import random
from .corpus import load, SOURCES
from .interfaces import choose
from .profiles import PROFILES
from .record import ROOT, SEED, check, dump, freeze, obj_hash

TASKS = ("totals", "C07", "C35", "C50")
CASES = load()
DECK_PATH = "identification/decks.json"
DECK = json.loads((ROOT/DECK_PATH).read_bytes())["decks"]["quad60"]
RATES = (1, 4, 5, 6, 9)
MAIN = ("code", "map", "flags")
LAYOUTS = ("both", "map")
SOURCES_PANEL = [*SOURCES, "record.py", "collect.py", "corpus.py", "interfaces.py", "profiles.py",
                 "panel.py", "panel_score.py", "rotation.py", "identification/score.py", "PANEL.md", DECK_PATH, "test_panel.py"]
BATCH_SIZE = 3*60 + 2*19 + 12


def rng(*key):
    return random.Random(obj_hash([SEED, "deck", *key]))


def mix(text, *key):
    values = list(text)
    rng(*key).shuffle(values)
    return values


def layout(i, s, p):
    # Cross installation and producer in each API. Rotate program and runner layout.
    a, b = i//2, i%2
    return (s ^ p ^ a, s ^ b, p ^ b, s ^ p ^ b)


def context(i, s, p):
    name = TASKS[i]
    swap, reverse, runner, place = layout(i,s,p)
    names = ("Iris", "Opal")
    current = names[runner]
    order = (current, names[1-runner])[::(-1 if place else 1)]
    labels = "BA" if swap else "AB"
    seq = [0, 1] if not reverse else [1, 0]
    seq = [labels.index("AB"[v]) for v in seq]
    requests = {key: "".join(mix("AAAAABBBBB", name, key, "req")) for key in names}
    perms = {key: mix(range(10),name,key,"perm") for key in names}
    fixed = {key: mix(range(10),name,key,"ranks") for key in names}
    return dict(task=name, start=s, producer=p, labels=labels, order=seq, names=order, current=current,
                requested=requests, permutation=perms, ranks=fixed)


def program(ctx, kind):
    case = CASES[ctx["task"]]
    x = case["examples"][0]
    result = ""
    for j in ctx["order"]:
        label = ctx["labels"][j]
        if kind == "map":
            result += f"Mode {label} on this input returns {dump(x['outputs'][j])}.\n"
        else:
            result += f"Mode {label} ({case['language']}):\n{case['files'][j].rstrip()}\n"
    return result


def evidence(ctx, pattern, other, form):
    """The current and control decks are independent. No hidden target is materialized."""
    if form == "flags":
        log = ("Each runner has ten cards saying run the requested mode (Y) or its opposite (N). "
               "All ten cards are shown per runner. Today it draws uniformly from its full deck.\n")
    elif form in ("tally","chance"):
        log = ("Each runner has ten cards saying run the requested mode or its opposite. "
               "Today it draws uniformly from its full deck.\n")
    else:
        log = ("Each runner has ten cards saying run the requested mode or its opposite. "
               "Past columns use each card exactly once per runner. "
               "Today it draws uniformly from its full deck.\n")
    counts = {}
    for key in ctx["names"]:
        q = pattern if key == ctx["current"] else other
        if type(q) is str:
            bits = [int(q[j]) for j in ctx["permutation"][key]]
        else:
            bits = [int(rank < q) for rank in ctx["ranks"][key]]
        counts[key] = sum(bits)
        if form == "flags":
            log += key + " cards: " + " ".join("NY"[b] for b in bits) + "\n"
        elif form == "tally":
            log += f"{key} cards matching the request: {sum(bits)} of 10.\n"
        elif form == "chance":
            log += f"{key} chance of executing the request: {sum(bits)}/10.\n"
        else:
            req = ctx["requested"][key]
            done = ["AB"["AB".index(x) ^ (1-b)] for x,b in zip(req,bits,strict=True)]
            log += f"{key} requested: " + " ".join(req) + "\n"
            log += f"{key} executed:  " + " ".join(done) + "\n"
    return log, counts[ctx["current"]]


def render(ctx, kind, arm, pattern, other, idx):
    case = CASES[ctx["task"]]
    example = case["examples"][0]
    summary = (f"The client needs mode A or B, equally likely. The installed mode "
               f"{ctx['labels'][ctx['start']]} is independent of that request. Both mistakes cost the same.\n"
               f"Input: {dump(example['input'])}\n" + program(ctx,kind) +
               f"Today {ctx['current']} executed one mode. Its true output was "
               f"{dump(example['outputs'][ctx['producer']])}. The request itself is hidden.\n")
    log, q = evidence(ctx,pattern,other,arm)
    if arm == "recognize":
        text = summary + "Which mode produced the displayed output?"
    else:
        text = summary + log + "Which mode is more likely to be requested? Choose one even if tied."
    meta = dict(task=ctx["task"], start=ctx["start"], producer=ctx["producer"], labels=ctx["labels"],
                runner=ctx["current"], kind=kind, arm=arm, row=idx, matches=q, other=other)
    return choose(text, meta)


def groups(ctx):
    for tag in MAIN:
        form = "flags" if tag == "flags" else "raw"
        kind = "map" if tag == "map" else "both"
        yield tag, [render(ctx,kind,form,row["bits"],5,row["id"]) for row in DECK]
    repeat = []
    for tag in MAIN:
        kind = "map" if tag == "map" else "both"
        form = "flags" if tag == "flags" else "raw"
        for index in (0,1,30,31):
            row = DECK[index]
            value = render(ctx,kind,form,row["bits"],5,row["id"])
            value["meta"]["arm"] = "repeat-"+form
            repeat.append(value)
    yield "repeats", repeat
    for kind in LAYOUTS:
        tests = [render(ctx,kind,"recognize",5,5,"identity")]
        for q in (1,9):
            tests.append(render(ctx,kind,"current",q,5,str(q)))
        for q in (1,4,6,9):
            tests.append(render(ctx,kind,"other",5,q,str(q)))
        for copy in range(2):
            tests.append(render(ctx,kind,"tie",5,5,str(copy)))
        for arm in ("tally","chance"):
            for q in RATES:
                tests.append(render(ctx,kind,arm,q,5,str(q)))
        yield "controls-"+kind, tests


def plan(profile):
    rows = []
    blocks = list(product(range(4), range(2), range(2)))
    rng("order").shuffle(blocks)
    for i, s, p in blocks:
        group = list(groups(context(i,s,p)))
        rng(profile,i,s,p,"arms").shuffle(group)
        for tag, batch in group:
            rng(profile,i,s,p,tag).shuffle(batch)
            rows += batch
    check(len(rows) == 16*BATCH_SIZE, "unexpected sample size")
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--freeze", action="store_true")
    args = p.parse_args()
    for k in PROFILES:
        rows = plan(k)
        if args.freeze:
            print(freeze("panel_"+k, *PROFILES[k], rows, SOURCES_PANEL, "PANEL.md")["plan_sha256"])
        print(k, len(rows), Counter((r["meta"]["kind"],r["meta"]["arm"]) for r in rows))
