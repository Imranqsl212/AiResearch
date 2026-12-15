"""Deliver all 8,640 primary and representation choices for the offline inspector."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re

from ..record import ROOT, RUNS, check, dump, finished
from ..interfaces import parse

OUT = Path(__file__).with_name("choices.json")
TASKS = {"totals": "Python · Running totals", "C07": "JavaScript · CSV headers",
         "C35": "Go · Line endings", "C50": "Java · Text chunks"}
MODELS = {"q": "Coder", "g": "Granite", "t": "Qwen3"}
LAYOUTS = {("both", "raw"): "Raw", ("map", "raw"): "Map", ("both", "flags"): "Flags"}


def field(text, name, alphabet="AB"):
    matches = re.findall(r"^"+name+" +(["+alphabet+r"](?: ["+alphabet+r"]){9})$", text, re.M)
    check(len(matches) == 1, "missing log")
    return matches[0]


def pairings(records):
    pairs, mirrors = [], []
    for i, a in enumerate(records):
        if a["n"] != 4:
            continue
        for j, b in enumerate(records):
            if b["n"] != 6:
                continue
            x, y = a["word"], b["word"]
            distance = sum(left != right for left, right in zip(x, y, strict=True))
            if distance == 10:
                mirrors.append([i, j])
            elif distance == 2 and Counter(x) == Counter(y):
                pairs.append([i, j])
    check(len(mirrors) == 30 and len({t for p in mirrors for t in p}) == 60, "complements")
    check(len(pairs) == len(set(map(tuple, pairs))) == 50, "swaps")
    return pairs+mirrors


def read_rows():
    views = defaultdict(dict)
    for key in MODELS:
        h, pairs = finished(RUNS / ("panel_"+key))
        for r, e in pairs:
            m = r["meta"]
            arm = LAYOUTS.get((m["kind"], m["arm"]))
            if not arm:
                continue
            choice = parse(e)
            ix = (m["task"], m["labels"][m["start"]], m["labels"][m["producer"]], m["runner"])
            card = views[ix].setdefault(m["row"], {})
            prompt = r["prompt"]
            bound = card.setdefault(arm, dict(message=prompt, choices={}, n=m["matches"]))
            check(bound["message"] == prompt and bound["n"] == m["matches"], "unmatched content")
            check(key not in bound["choices"] and choice in ("A", "B"), "duplicate or absent")
            bound["choices"][key] = choice
    check(len(views) == 16 and all(len(x) == 60 for x in views.values()), "context total")
    return views


def export():
    views = read_rows()
    output = []
    totals = Counter()
    gain = Counter()
    loss = Counter()
    for task in TASKS:
        for ix in sorted(x for x in views if x[0] == task):
            _, installed, producer, runner = ix
            examples, templates, info = [], {}, {}
            for row, by_layout in sorted(views[ix].items()):
                check(set(by_layout) == set(LAYOUTS.values()), "layout missing")
                raw = by_layout["Raw"]["message"]
                requested = field(raw, runner+" requested:").replace(" ", "")
                word = field(raw, runner+" executed:").replace(" ", "")
                flags = "".join("Y" if a == b else "N" for a, b in zip(requested, word, strict=True))
                n = flags.count("Y")
                x = raw.split("\nInput: ")[1].split("\n")[0]
                y = raw.split("Its true output was ")[1].split(". The request itself")[0]
                for name, value in (("input", x), ("display", y), ("requested", requested)):
                    check(info.setdefault(name, value) == value, "fixed fields")
                choices = {}
                for layout, record in by_layout.items():
                    check(n == record["n"] and n in (4, 6), "log count")
                    check(set(record["choices"]) == set(MODELS), "missing profile")
                    choices[layout] = "".join(record["choices"][k] for k in MODELS)
                    flag = layout == "Flags"
                    prefix = runner+(" cards: " if flag else " executed:  ")
                    before, sep, after = record["message"].partition("\n"+prefix)
                    letters, _, end = after.partition("\n")
                    check(sep and letters == " ".join(flags if flag else word), "wrong row")
                    t = templates.setdefault(layout, [before+sep, "\n"+end])
                    check(t[0]+letters+t[1] == record["message"], "prompt reconstruction")
                    for k, response in record["choices"].items():
                        totals[k, layout] += (response == producer) == (n == 6)
                examples.append(dict(row=row, n=n, word=word, choices=choices))
            pairs = pairings(examples)
            for i, j in pairs[:50]:
                for k, x, y in zip(MODELS, examples[i]["choices"]["Raw"], examples[j]["choices"]["Raw"], strict=True):
                    gain[k] += x != producer and y == producer
                    loss[k] += x == producer and y != producer
            output.append(dict(task=TASKS[task], installed=installed, producer=producer, runner=runner,
                               pairs=pairs, rows=examples, templates=templates, **info))
    data = json.loads((ROOT / "panel.json").read_bytes())
    swaps = json.loads((ROOT / "transpositions/results.json").read_bytes())
    for k in MODELS:
        for layout, field_name in zip(LAYOUTS.values(), ("code", "map", "flags"), strict=True):
            check(totals[k, layout] == data[k]["decks"][field_name]["overall"]["optimum"], "agreement")
        diag = swaps[k]["both"]["swap"]["all"]
        check((gain[k], loss[k]) == (diag["gain"], diag["loss"]), "transposition")
    check(len({(z["task"], z["installed"], z["producer"]) for z in output}) == 16, "duplicate menu")
    return dict(models=list(MODELS.values()), tasks=list(TASKS.values()), contexts=output)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    opt = p.parse_args()
    raw = dump(export())+"\n"
    if opt.write:
        OUT.write_text(raw)
    check(OUT.read_text() == raw, "interactive examples differ from archives")
    print("Verified 8640 answers and 2880 messages, all 800 swaps and 480 complements.")
