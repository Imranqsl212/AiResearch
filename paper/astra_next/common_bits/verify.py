"""Shared readers on frozen Python transfer prompts. No model or outcome inputs."""
from collections import defaultdict
from functools import cache
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re

PLANS = Path(__file__).resolve().parents[1] / "runs"
POSITIONS = range(2, 10)  # One-based. Positions 1 and 10 are constant.
RATES = (1, 4, 5, 6, 9)
DIGEST = "3c777497e190fa82bef19118c2088db61652972f235a472fccebfa0bcb98a97e"


def check(ok, message):
    if not ok:
        raise ValueError(message)


def agreement(prompt):
    """Read the active runner and compare its two rows, ignoring all mode names."""
    def unique(pattern):
        match, = re.findall(pattern, prompt, re.MULTILINE)
        return match

    active = unique(r"^Today (Iris|Opal) ran a mode\.")
    check(f"\n{active} matches out of 10: ?\n" in prompt, "visible tally")
    a, b = (unique(rf"^{active} {field}: +([AB](?: [AB]){{9}})$").split()
            for field in ("requested", "executed"))
    return "".join("1" if x == y else "0" for x, y in zip(a, b, strict=True))


def frozen():
    projects = [f"U{i:02}" for i in range(1, 11)]
    design = {}
    for profile in ("t", "g"):
        seen = set()
        with gzip.open(PLANS / f"transfer_{profile}" / "plan.jsonl.gz") as stream:
            for line in stream:
                row = json.loads(line)
                m = row["meta"]
                if m["view"] != "raw":
                    continue
                uid, n = m["uid"], m["n"]
                key = uid, n, m["start"], m["producer"], m["mode"]
                check(key not in seen, "repeated Raw assignment")
                seen.add(key)
                word = agreement(row["prompt"])
                check(word.count("1") == n and word[0] == "1" and word[-1] == "0", key)
                check(design.setdefault((uid, n), word) == word, "layout changes in a cell")
        expected = set(product(projects, RATES, range(2), range(2), ("pair", "one", "edit")))
        check(seen == expected, "incomplete Raw roster")
    lines = "".join(f"{u} {n} {design[u, n]}\n" for u, n in sorted(design))
    check(sha256(lines.encode("ascii")).hexdigest() == DIGEST, "agreement layout changed")
    return {u: tuple(sum(1 << i for i, b in enumerate(design[u, n], 1) if b == "1")
                     for n in RATES if n != 5) for u in projects}


def split(rows):
    for j in POSITIONS:
        no = tuple(w for w in rows if not w >> j & 1)
        if 0 < len(no) < len(rows):
            yield j, no, tuple(w for w in rows if w >> j & 1)


def cost(w, follow):
    n = w.bit_count()
    check(n in (1, 4, 6, 9), "tie or unknown rate")
    check(follow in (0, 1), "reader must follow or invert")
    return int(bool(follow) != (n > 5)), 10 - n if follow else n


def score(rows, rule):
    return tuple(map(sum, zip(*(cost(w, rule(w)) for w in rows))))


def optimum(rows, objective):
    """Minimize one objective at a time, including when the leaf choices differ."""
    @cache
    def stop(s):
        return min(sum(cost(w, f)[objective] for w in s) for f in (0, 1))

    @cache
    def adaptive(s, depth):
        best = stop(s)
        if depth:
            for _, a, b in split(s):
                best = min(best, adaptive(a, depth - 1) + adaptive(b, depth - 1))
        return best

    def fixed(js):
        buckets = defaultdict(list)
        mask = sum(1 << j for j in js)
        for w in rows:
            buckets[w & mask].append(w)
        return sum(stop(tuple(s)) for s in buckets.values())

    fixed_curve, trees, minimizers = [], [], []
    for d in range(9):
        values = {js: fixed(js) for js in combinations(POSITIONS, d)}
        best = min(values.values())
        fixed_curve.append(best)
        trees.append(adaptive(rows, d))
        minimizers.append([js for js, value in values.items() if value == best])
    return fixed_curve, trees, minimizers


def exact(rows, depth):
    """All perfect trees that stop on pure nodes and use only proper splits."""
    labels = {int(w.bit_count() > 5) for w in rows}
    if len(labels) == 1:
        yield (0, labels.pop())
    elif depth:
        for j, a, b in split(rows):
            for left, right in product(exact(a, depth - 1), exact(b, depth - 1)):
                yield (j, left, right)


def nodes(t):
    return 0 if not t[0] else 1 + nodes(t[1]) + nodes(t[2])


def predict(t, w):
    while t[0]:
        t = t[1 + ((w >> t[0]) & 1)]
    return t[1]


def three(w):
    if w >> 9 & 1:
        return w >> (7 if w >> 3 & 1 else 8) & 1
    return (w >> 2) & (w >> 4) & 1


def majority(w):
    return sum(w >> j & 1 for j in (2, 3, 4)) >= 2


def sensitivity(groups):
    omitted = []
    for uid, test in groups.items():
        train = tuple(sorted(w for u, group in groups.items() if u != uid for w in group))
        tree = min(exact(train, 3), key=lambda t: (nodes(t), t))
        omitted.append(score(test, lambda w: predict(tree, w)))
    pooled = tuple(map(sum, zip(*omitted)))
    check(pooled == (5, 110), "leave-one-project-out")
    mistakes = [m for m, _ in omitted]
    check(mistakes == [0, 0, 1, 1, 2, 0, 0, 1, 0, 0], "omitted-project vector")
    print("Omitted-project errors", mistakes, "pooled", pooled)

    # Under uniform rank permutations each rate gets 56 units of mass.
    layouts = []
    for r in (0, 3, 5, 8):
        words = [2 + sum(1 << j for j in js) for js in combinations(POSITIONS, r)]
        layouts.extend(words * (56 // len(words)))
    result = score(layouts, three), score(layouts, majority)
    check(result == ((37, 634), (32, 624)), "uniform rank sensitivity")
    print("Uniform ranks, fitted and majority on 224 units", result)


def main():
    groups = frozen()
    rows = tuple(sorted(w for group in groups.values() for w in group))
    print("Checked 1200 Raw prompts, excluded 240 ties, retained", len(rows), "weighted cells")
    for s, mistakes, adaptive, base in (
            (rows, [20, 5, 4, 2, 1, 0, 0, 0, 0], [20, 5, 2, 0, 0, 0, 0, 0, 0], 100),
            (tuple(w for w in rows if w.bit_count() in (4, 6)),
             [10, 5, 4, 2, 1, 0, 0, 0, 0], [10, 5, 2, 0, 0, 0, 0, 0, 0], 80)):
        fixed, tree, masks = optimum(s, 0)
        loss, tree_loss, loss_masks = optimum(s, 1)
        check((fixed, tree) == (mistakes, adaptive), "Bayes disagreements")
        for counts, totals in ((fixed, loss), (tree, tree_loss)):
            check(totals == [5 * len(s)] + [base + 2 * m for m in counts[1:]], "client loss")
        check(masks[1] == [(7,)] and masks[5] == [
            (2, 3, 4, 7, 9), (2, 3, 7, 8, 9), (2, 4, 5, 6, 7)], "best fixed subsets")
        check(masks == loss_masks, "different optimal fixed choices")
        print(len(s), "cells, fixed and adaptive mistakes", fixed, tree)
        print("Loss numerators over", 10 * len(s), loss, tree_loss)
    invert, follow = (0, 0), (0, 1)
    right = (3, (8, invert, follow), (7, invert, follow))
    expected = {(9, (a, invert, (b, invert, follow)), right) for a, b in ((2, 4), (4, 2))}
    check(set(exact(rows, 3)) == expected, "exact trees")
    results = [score(rows, rule) for rule in (
        lambda w: w >> 7 & 1, lambda w: w >> (7 if w >> 3 & 1 else 2) & 1, three, majority)]
    check(results == [(5, 110), (2, 104), (0, 100), (6, 112)], "explicit readers")
    print("Each pair reports mistakes and total expected client loss in tenths")
    print("One, two, three queries and majority", results)
    sensitivity(groups)


if __name__ == "__main__":
    main()
