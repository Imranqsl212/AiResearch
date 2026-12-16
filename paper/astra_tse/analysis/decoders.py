"""Exhaust the deterministic binary postprocessors of the observed letter codes."""
from collections import Counter, defaultdict
from itertools import product

from .archive import check
from .pairs import ARMS, percent

MODES = tuple(product((0, 1), repeat=2))


def physical(answer, flip):
    """Reconstruct the destination from the raw string, independently of the scorer."""
    check(answer.raw in ('"A"', '"B"'), "need an exact quoted letter")
    letter = int(answer.raw == '"B"')
    check(letter ^ flip == answer.value, "letter map")
    return letter ^ flip


def maximize(groups):
    """For each contextual key fit a single map from input code to destination."""
    hits = {k: [sum(fn[x] == target for x, target in rows) for fn in MODES]
            for k, rows in groups.items()}
    return sum(max(values) for values in hits.values())


def assign(block, task):
    """Compute best action counts under successively richer interfaces."""
    maps = {kind: defaultdict(list) for kind in ("value", "label", "tokens")}
    position_hits = Counter()
    order = Counter()
    same_total, same_both = 0, 0
    for f in (0, 1):
        left, right = (block.answers[f, arm] for arm in ARMS[task])
        delta = left.tokens - right.tokens
        order[str(delta)] += 1
        same_total += left.raw == right.raw
        same_both += left.raw == right.raw and delta == 0
        for arm, reply in zip(ARMS[task], (left, right), strict=True):
            x, target = physical(reply, f), block.target(arm)
            maps["value"][0].append((x, target))
            maps["label"][f].append((x, target))
            maps["tokens"][f, reply.tokens].append((x, target))
            for fn in MODES:
                tag = "".join("AB"[index] for index in fn)
                position_hits[tag] += (fn[x ^ f] ^ f) == target
    answers = {k: maximize(g) for k, g in maps.items()}
    check(position_hits["AB"] <= answers["value"] <= answers["label"] <= answers["tokens"],
          "information order")
    check(answers["label"] == 4 - same_total and answers["tokens"] == 4 - same_both, "oracle")
    return dict(best=answers, fixed=dict(position_hits), delta=dict(order))


def region(blocks, task, current):
    groups = {uid: assign(b, task) for uid, b in blocks.items()}
    n = len(groups)
    differences = Counter()
    for x in groups.values():
        differences.update(x["delta"])
    result = {}
    for kind, keys in (("fixed", ("AA", "AB", "BA", "BB")), ("best", ("value", "label", "tokens"))):
        for name in keys:
            scores = [x[kind][name] for x in groups.values()]
            possible = [uid for uid, x in groups.items() if x[kind][name] == 4]
            total = sum(scores)
            mass = total*10 if task == "direct" else 4*n + 8*total
            result[name] = dict(hits=total, projects=len(possible), mass=mass,
                                mean=percent(mass, 40*n))
            if 0 < len(possible) <= 5:
                result[name]["cases"] = possible
    check(result["AB"]["hits"] == current["hits"] and
          result["AB"]["projects"] == current["passed"], "transcript mismatch")
    check(result["label"]["hits"] == current["max_hits"] and
          result["label"]["projects"] == current["no_collision"], "analytic oracle mismatch")
    check(sum(differences.values()) == 2*n and differences["0"] == current["same_tokens"],
          "input token equality")
    return dict(installed=n, difference=dict(differences), maps=result)


def evaluate(waves, tables):
    out = {}
    for series in ("pickrelease_t", "pickrelease_m"):
        panel = tables[series]
        both = {k: region(waves[series], k, panel["all"][k]) for k in ARMS}
        if panel["given_direct"]:
            keep = {k: b for k, b in waves[series].items() if panel["rows"][k]["direct"]["passed"]}
            both["given_direct"] = region(keep, "evidence", panel["given_direct"]["evidence"])
        out[series] = both
    return out
