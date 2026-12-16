"""Construct independent per-installation scores for the resampling audit.

A score of 100% corresponds to 40 out of 40 equally weighted opportunities.
For hidden requests, count the individual cards compatible with the display,
one for each of ten positions under each of four prompt variants.
"""
from collections import Counter, defaultdict
from itertools import combinations
import json

from . import recount
from .crosstab import FAMILIES, OLD_NEW, must, streams


SCALES = {"strict": 6, "recovered": 7, "structured": 6}


def units(g):
    must(set(g) == set(OLD_NEW), "two labelings")
    score = {}
    for family, (x, y) in FAMILIES.items():
        pairs = [(v[x], v[y]) for v in g.values()]
        hits = [sum(row[i]["success"] for row in pairs) for i in (0, 1)]
        both = sum(a["success"] and b["success"] for a, b in pairs)
        repeats = sum(a["reply"] == b["reply"] for a, b in pairs)
        score[family+"_hits"] = 10 * (hits[0] + hits[1])
        score[family+"_pairs"] = 20 * both
        score[family+"_equal"] = 20 * repeats
        score[family+"_max"] = 40 * int(repeats == 0)
        score["all_four" if family == "direct" else "reversal"] = 40 * int(both == 2)
        if family == "direct":
            score["keep"], score["switch"] = hits[0]*20, hits[1]*20
    chosen = Counter()
    perfect = 0
    for table in g.values():
        tool = defaultdict(Counter)
        for key in ("high", "low"):
            event = table[key]
            opposite = next(r for r in OLD_NEW if r != event["target"])
            for ticket in [event["target"]]*9 + [opposite]:
                kind = "preserve" if ticket == event["installed"] else "switch"
                tool[event["reply"]][ticket] += 1
                chosen[kind, "visible"] += int(ticket == event["answer"])
                chosen[kind, "control"] += int(ticket == table["mask"]["answer"])
        perfect += sum(max(v.values()) for v in tool.values())
    for kind in ("preserve", "switch"):
        score[kind+"_change"] = 2 * (chosen[kind, "visible"] - chosen[kind, "control"])
    score["best"] = perfect
    score["accuracy"] = chosen["preserve", "visible"] + chosen["switch", "visible"]
    score["gain"] = score["accuracy"] - chosen["preserve", "control"] - chosen["switch", "control"]
    must(len(score) == 17 and max(map(abs, score.values())) <= 40, "score scales")
    return score


def collect(data=None):
    if data is None:
        data = recount.collect()
    order = []
    results = {}
    for model in ("m", "t"):
        for scoring, column in SCALES.items():
            name = scoring+"_"+model
            wave = ("pick" if scoring == "structured" else "") + "release_"+model
            records = data["waves"][wave]["grades"]
            raw = streams(wave)
            must(len(raw) == len(records) == 600, "complete roster")
            panels = defaultdict(lambda: defaultdict(dict))
            for k, reply in raw.items():
                row = records[k]
                cid, installation, orientation, shown, arm, target = row[:6]
                selected = row[column]
                block = panels[cid][orientation]
                must(arm not in block, "distinct prompt")
                block[arm] = dict(answer=selected, target=target, installed=installation,
                                  reply=reply, success=target == selected)
            if not order:
                order = list(panels)
            must(list(panels) == order and len(order) == 60, "same order")
            results[name] = {cid: units(g) for cid, g in panels.items()}
    for model in ("m", "t"):
        for a, b in combinations(("structured", "recovered", "strict"), 2):
            left, right = a+"_"+model, b+"_"+model
            results[left+"-minus-"+right] = {
                cid: {metric: results[left][cid][metric]-results[right][cid][metric]
                      for metric in ("all_four", "reversal", "gain")} for cid in order}
    owners = json.loads((recount.BASE/"release_expansion"/"owner_groups.json").read_bytes())
    groups = {}
    for cid in order:
        namespace = {s.rpartition("/")[0] for s in owners[cid]["new"] or owners[cid]["old"]}
        must(namespace == {owners[cid]["owner"]}, cid)
        groups.setdefault(namespace.pop(), []).append(cid)
    must(Counter(map(len, groups.values())) == {1: 51, 2: 2, 5: 1}, "shape")
    return results, order, list(groups.values())
