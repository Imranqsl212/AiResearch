"""Reconstruct every selective decision from the independent reader's correctness bits.

For these binary layouts agreement with the requested relation means all the
bits in a comparison coincide. The comparator in the article instead observes
the actual choices, without those bits or the preferred answers.
"""
from collections import Counter, defaultdict
from fractions import Fraction
import csv
import json

from . import recount
from .crosstab import FAMILIES, OLD_NEW, RESULTS, must


def as_rate(value, total):
    return str(Fraction(value, total)) if total else None


def verify_totals(rows, report):
    details = Counter()
    correct = errors = invalid = taken = wins = failed = 0
    rejected_score = kept_score = 0
    size, = {r["replies"] for r in rows}
    for r in rows:
        state = r["status"]
        details[state] += 1
        if state == "right" or state == "reversed":
            taken += size
            wins += r["optimal"]
            failed += r["opposite"]
            kept_score += r["agreement_tenths"]
        else:
            rejected_score += r["agreement_tenths"]
        correct += r["optimal"]
        errors += size-r["optimal"]
        invalid += r["invalid"]
    group_n = len(rows)
    m = group_n*size
    out = m - taken
    acceptance = as_rate(10*taken-kept_score, 10*taken)
    rejection = as_rate(10*out-rejected_score, 10*out)
    cost = None
    if taken and out and (10*taken-kept_score)*out < (10*out-rejected_score)*taken:
        cost = [acceptance, rejection]
    expected = dict(groups=group_n, decisions=m, accepted=taken, rejected=out,
                    covered=taken//size, invalid=invalid, kept_optimal=wins, lost_optimal=correct-wins,
                    kept_errors=failed, excluded_errors=errors-failed,
                    coverage=as_rate(taken, m), precision=as_rate(wins, taken),
                    loss_if_all=as_rate(10*m-kept_score-rejected_score, 10*m),
                    loss_on_kept=acceptance, loss_on_rejected=rejection, strict_cost_interval=cost,
                    **{k: details[k] for k in ("right", "reversed", "unusable", "conflict")})
    must({k: v for k, v in report.items() if k != "components"} == expected, rows[0]["rule"])
    if size == 2:
        valid = [r for r in rows if not r["invalid"]]
        hits = sum(r["optimal"] for r in valid)
        must(hits-len(valid) == details["right"]-details["reversed"], "binary identity")
    if "components" in report and size == 2:
        parts = {r["condition"] for r in rows}
        must(parts == report["components"].keys(), "subgroups")
        for part in parts:
            verify_totals([r for r in rows if r["condition"] == part], report["components"][part])


def comparisons(series, table, task, score_col):
    arms = FAMILIES[task]
    events = defaultdict(list)
    masked = Counter()
    for tid, row in table.items():
        if row[score_col] is None:
            continue
        cid, installed, letter_a, shown, arm, target = row[:6]
        response = row[score_col]
        if arm not in arms:
            if arm == "mask":
                masked[cid, response] += 1
            continue
        grade = "?" if response == "X" else "+" if response == target else "-"
        for condition, name in (("joint", "block"), ("labels", arm), ("opposite", letter_a+"_A")):
            events[cid, condition, name].append((OLD_NEW.index(letter_a), arms.index(arm), tid, grade))
    rows = []
    for (cid, rule, label), entries in events.items():
        ordered = sorted(entries)
        size = len(entries)
        must(size == (4 if rule == "joint" else 2), "coverage")
        pattern = Counter(x[3] for x in ordered)
        status = ("unusable" if pattern["?"] else "right" if pattern["+"] == size else
                  "reversed" if pattern["-"] == size else "conflict")
        preferred = 10 if task == "direct" else 9
        score = preferred*pattern["+"]+(10-preferred)*pattern["-"]
        rows.append(dict(series=series, case=cid, task=task, rule=rule, condition=label,
                         replies=size, status=status, optimal=pattern["+"], opposite=pattern["-"],
                         invalid=pattern["?"], agreement_tenths=score,
                         ids=" ".join(x[2] for x in ordered)))
    mask = Counter(accept=0, unusable=0, conflict=0)
    for cid in {k[0] for k in masked}:
        must(sum(masked[cid, c] for c in ("old", "new", "X")) == 2, "mask count")
        if masked[cid, "X"]:
            mask["unusable"] += 1
        elif masked[cid, "old"] == 1:
            mask["conflict"] += 1
        else:
            mask["accept"] += 1
    return rows, dict(mask)


def run(data=None):
    if data is None:
        data = recount.collect()
    screen = json.loads((RESULTS/"agreement.json").read_bytes())
    observed = {}
    names = set()
    for wave, info in data["waves"].items():
        if not info["received"]:
            continue
        for col in ((6,) if wave.startswith("pick") else (6, 7)):
            name = wave+("_read" if col == 7 else "")
            names.add(name)
            cells = screen[name]
            for family in FAMILIES:
                entries, control = comparisons(name, info["grades"], family, col)
                must(control == cells["mask"], "label exchange with mask")
                must(len(entries)*2 == info["received"], "ten observations per block")
                for rule, report in cells[family].items():
                    selected = [r for r in entries if r["rule"] == rule]
                    verify_totals(selected, report)
                    tests = [i for r in selected for i in r["ids"].split()]
                    must(len(tests) == len(set(tests)), "trial reused within rule")
                    for r in selected:
                        k = name, family, rule, r["ids"]
                        must(k not in observed, k)
                        observed[k] = {a: str(b) for a, b in r.items()}
    must(names == set(screen), "group names")
    n = len(observed)
    with (RESULTS/"agreement.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            key = r["series"], r["task"], r["rule"], r["ids"]
            must(observed.pop(key) == r, key)
    must(not observed, "lost screening rows")
    return n


if __name__ == "__main__":
    print("Verified all", run(), "comparisons and their conditional losses.")
