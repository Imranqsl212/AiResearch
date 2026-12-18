"""Audit matches by joining on prompt-derived release names and targets.

This check does not import the analysis. The two tasks are an inner join on
(case, installed, mode-A value, displayed value, optimal action). The planned
unobserved rows are first excluded. Missing matches are errors, not zeros.
"""
from collections import Counter, defaultdict
import csv
import gzip
import json
from pathlib import Path

from . import recount

HERE = Path(__file__).resolve().parents[1]
RESULTS = HERE / "results"
OLD_NEW = ("old", "new")
FAMILIES = {"direct": ("keep", "change"), "evidence": ("high", "low")}
PATTERNS = ("all_correct", "all_wrong", "first_target", "second_target", "only_A",
            "only_B", "opposite_orientations", "one_correct_pair", "one_reversed_pair",
            "incomplete_menu")
CELLS = ("AA", "AB", "BA", "BB")


def must(good, about):
    if not good:
        raise ValueError(f"Matched comparison failed for {about}")


def encode(first, choice):
    if choice == "X":
        return "X"
    must(choice in OLD_NEW and first in OLD_NEW, "option")
    return "A" if first == choice else "B"


def streams(wave):
    folder = recount.BASE/"binding"/"runs"/wave
    path = folder/("prefix.jsonl.gz" if wave == "release_c" else "events.jsonl.gz")
    with gzip.open(path, "rt", encoding="utf-8") as ins:
        raw = {}
        for line in ins:
            item = json.loads(line)
            if item["status"] == "received":
                key = item["trial_id"]
                must(key not in raw, "duplicate answer")
                raw[key] = item["response"]
        return raw


def build(wave, raw, grades, column):
    tasks = defaultdict(dict)
    lookup = defaultdict(dict)
    for key in raw:
        entry = grades[key]
        cid, installed, first, shown, arm, target = entry[:6]
        chosen = entry[column]
        part = lookup[cid]
        must((first, arm) not in part, "one answer per order")
        part[first, arm] = chosen, target
        if arm != "mask":
            kind = "d" if arm in FAMILIES["direct"] else "h"
            group = tasks[(cid, installed, first, shown, target)]
            must(kind not in group, "one answer per target and family")
            group[kind] = key, arm, encode(first, chosen)
    matched = {}
    for (cid, installed, first, shown, target), group in tasks.items():
        must(set(group) == set("dh"), "inner join lost an observation")
        direct, left, a = group["d"]
        evidence, right, b = group["h"]
        goal = encode(first, target)
        display = encode(first, shown)
        row = dict(series=wave, case=cid, mode_A=first, installed=installed,
                   shown=shown, target=target, display_label=display, target_label=goal,
                   direct_arm=left, evidence_arm=right, direct_id=direct, evidence_id=evidence,
                   direct_choice=a, evidence_choice=b, direct_hit=str(int(a == goal)),
                   evidence_hit=str(int(b == goal)), exact=str(int(raw[direct] == raw[evidence])))
        must((cid, display+goal) not in matched, "duplicate cell")
        matched[cid, display+goal] = row
    must(4*len(lookup) == len(matched) and len(raw) == 10*len(lookup), "partial installation")
    return lookup, matched


def pattern(panel, order):
    raw = [panel[f, k] for f in OLD_NEW for k in order]
    selected = [r[0] for r in raw]
    if "X" in selected:
        return "incomplete_menu"
    if len(set(selected)) == 1:
        return "first_target" if selected[0] == raw[0][1] else "second_target"
    sequence = [encode(f, panel[f, arm][0]) for f in OLD_NEW for arm in order]
    if len(set(sequence)) == 1:
        return "only_"+sequence[0]
    hits = [int(c == t) for c, t in raw]
    by_label = sorted([sum(hits[:2]), sum(hits[2:])])
    return {(0, 0): "all_wrong", (0, 1): "one_reversed_pair",
            (0, 2): "opposite_orientations", (1, 2): "one_correct_pair",
            (2, 2): "all_correct"}[tuple(by_label)]


def incidence(rows, good):
    out = Counter((row["direct_hit"], row["evidence_hit"]) for row in rows)
    counts = dict(n=len(rows), both=out["1", "1"], neither=out["0", "0"],
                  explicit_only=out["1", "0"], inferred_only=out["0", "1"],
                  explicit=out["1", "0"]+out["1", "1"], inferred=out["0", "1"]+out["1", "1"],
                  exact=sum(int(r["exact"]) for r in rows),
                  replies=dict(Counter(r["direct_choice"]+r["evidence_choice"] for r in rows)),
                  orders=dict(Counter(r["direct_arm"] for r in rows)))
    if good is not None:
        counts["explicit_only_cell_pass"] = counts["explicit"] - len(good)
    return counts


def crosscheck(lookup, rows, all_direct, ids):
    if not ids:
        return None
    passing = ids & all_direct
    patterns = {}
    for key, order in FAMILIES.items():
        counts = Counter(pattern(lookup[i], order) for i in ids)
        must(not (set(counts)-set(PATTERNS)), "unrecognized pattern")
        patterns[key] = {name: counts[name] for name in PATTERNS}
    invariance = {}
    for task in recount.ARMS:
        values = [[lookup[i][f, task][0] for f in OLD_NEW] for i in ids]
        usable = [(x, y) for x, y in values if "X" not in (x, y)]
        same = sum(x == y for x, y in usable)
        invariance[task] = dict(same_binding=same, same_letter=len(usable)-same,
                                incomplete_menu=len(ids)-len(usable))
    detail = {key: incidence([rows[i, key] for i in ids], passing) for key in CELLS}
    return dict(n=len(ids), cells=detail, pooled=incidence([rows[i, k] for i in ids for k in CELLS], None),
                patterns=patterns, by_arm=invariance)


def run(independent=None):
    if independent is None:
        independent = recount.collect()
    expected, report = {}, {}
    master = json.loads((RESULTS/"matched.json").read_bytes())
    for wave, meta in independent["waves"].items():
        if not meta["received"]:
            continue
        raw = streams(wave)
        must(set(raw) == {k for k, r in meta["grades"].items() if r[6] is not None}, wave)
        primary = "letter" if wave.startswith("pick") else "strict"
        methods = [(6, wave, primary)]
        if primary == "strict" and wave != "release_c":
            methods += [(7, wave+"_read", "recovery")]
        for column, series, score in methods:
            lookup, rows = build(wave, raw, meta["grades"], column)
            complete = set(meta[score]["direct"]["all_four_ids"])
            whole = crosscheck(lookup, rows, complete, set(lookup))
            subset = crosscheck(lookup, rows, complete, complete)
            must(dict(all=whole, given_direct=subset) == master[series], series)
            report[series] = dict(matched=len(rows), installations=len(lookup),
                                  given_direct=len(complete))
            if column == 6:
                for r in rows.values():
                    key = r["series"], r["direct_id"]
                    must(key not in expected, key)
                    expected[key] = r
    must(set(master) == set(report), "rosters")
    with (RESULTS/"matched.csv").open(newline="", encoding="utf-8") as handle:
        for r in csv.DictReader(handle):
            key = r["series"], r["direct_id"]
            must(expected.pop(key) == r, key)
    must(not expected, "missing rows")
    return report


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
