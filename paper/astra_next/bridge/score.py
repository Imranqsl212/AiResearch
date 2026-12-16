"""Exact user texts, delivery, movement, and invalid endpoint bounds."""
import argparse
from collections import Counter
from fractions import Fraction
import json

from .design import (ARMS, CELLS, FORMS, HERE, KEYS, LABELS, N, ROSTERS, START_BEFORE,
                     STOP, TASKS, schedule, verify)
from ..interfaces import parse
from ..record import RUNS, check, create, digest, dump, finished, frozen, recover


def program(arm, start, end):
    if end is None or end["finish"] != "stop":
        return None
    code, form = arm.split("_")
    answer = end["response"].strip() if form == "literal" else parse(end, labels=LABELS[code])
    if answer not in LABELS[code]:
        return None
    if code == "AB":
        return answer
    return start if answer == "KEEP" else ("B" if start == "A" else "A")


def pair(low, high):
    lo = (0 if high is None else high) - (1 if low is None else low)
    hi = (1 if high is None else high) - (0 if low is None else low)
    sign = high-low if low is not None and high is not None else 0
    status = ("invalid" if low is None or high is None else
              "gain" if sign == 1 else "loss" if sign == -1 else
              "constant_follow" if high else "constant_invert")
    return status, sign, lo, hi


def gap(a, b):
    return dict(signed=a["signed"]-b["signed"], lo=a["lo"]-b["hi"], hi=a["hi"]-b["lo"])


def moves(x):
    out = dict.fromkeys(("gain", "loss", "constant_follow", "constant_invert", "invalid",
                         "signed", "lo", "hi"), 0)
    for a, b in x:
        category, delta, lo, hi = pair(a, b)
        out[category] += 1
        out["signed"] += delta
        out["lo"] += lo
        out["hi"] += hi
    check(out["lo"] <= out["signed"] <= out["hi"], "bounds")
    return out


def summarize(d):
    check(d and all(set(v) == set(CELLS) for v in d.values()), "incomplete index")
    records = [(k, x) for k, v in d.items() for x in v.values()]
    follow = [{c: None if x is None else int(x == k[3]) for c, x in v.items()} for k, v in d.items()]
    current = moves((f["C1"], f["C9"]) for f in follow)
    other = moves((f["O1"], f["O9"]) for f in follow)
    correct = sum((f["C1"] == 0)+(f["C9"] == 1) for f in follow)
    check(correct == len(d) + current["signed"] -
          sum((f["C1"] is None and f["C9"] != 1) or
              (f["C9"] is None and f["C1"] != 0) for f in follow), "endpoint accounting")
    return dict(quartets=len(d), valid=sum(x is not None for k, x in records),
                correct=correct, both=current["gain"],
                kept=sum(x == k[2] for k, x in records), chosen_A=sum(x == "A" for k, x in records),
                current=current, other=other, contrast=gap(current, other))


def group(d, include):
    return summarize({k: v for k, v in d.items() if include(k)})


def weight(table, field):
    return str(sum(Fraction(r[field]["signed"], r["quartets"]) for r in table.values())/len(table))


def by_arm(d, pairs):
    check(len(d) == 76 and len(pairs) == 304, "arm denominator")
    api = {a: group(d, lambda k: k[0] == a) for a in TASKS}
    leave_task = {a: group(d, lambda k: k[0] != a) for a in TASKS}
    leave_history = {a+"_"+str(i): group(d, lambda k: k[:2] != (a, i))
                     for a, i in sorted({k[:2] for k in d})}
    split = {a: group(d, lambda k: (k[2] == k[3]) == b) for a, b in (("keep", True), ("change", False))}
    return dict(all=summarize(d), by_api=api, follow_requires=split,
                equal_api={field: weight(api, field) for field in ("current", "other", "contrast")},
                omit_api=leave_task, omit_history=leave_history,
                choice_digest=digest("".join((x or "-")+"\n" for _, x in sorted(pairs))))


def contrasts():
    return ([(x+"_schema", x+"_json") for x in LABELS] +
            [(x+"_json", x+"_literal") for x in LABELS] +
            [("AB_"+y, "KS_"+y) for y in FORMS])


def compare(left, right):
    a, b = summarize(left), summarize(right)
    check(left.keys() == right.keys(), "unmatched instruments")
    delivery = Counter()
    for k in left:
        for c in CELLS:
            x, y = left[k][c], right[k][c]
            name = ("invalid_both" if x is None and y is None else "valid_right_only" if x is None
                    else "valid_left_only" if y is None else "same" if x == y else "different")
            delivery[name] += 1
    fields = {f: gap(a[f], b[f]) for f in ("current", "other", "contrast")}
    return dict(quartets=len(left), valid_delta=a["valid"]-b["valid"], correct_delta=a["correct"]-b["correct"],
                both_delta=a["both"]-b["both"],
                paired_programs={k: delivery[k] for k in ("same", "different", "invalid_both",
                                                         "valid_left_only", "valid_right_only")}, **fields)


def evaluate(assignments, partial=False):
    data = {a: {} for a in ARMS}
    ids = {a: [] for a in ARMS}
    absent = Counter()
    for r, end in assignments:
        m = r["meta"]
        key = tuple(m[x] for x in ("task", "history", "start", "producer"))
        a, c = m["arm"], m["cell"]
        check(c not in data[a].setdefault(key, {}), "duplicate")
        value = program(a, key[2], end)
        data[a][key][c] = value
        ids[a].append((r["trial_id"], value))
        absent[a] += end is None
    if partial:
        sums = {}
        for a, d in data.items():
            s = summarize(d)
            sums[a] = dict(absent=absent[a], invalid=304-s["valid"]-absent[a], valid=s["valid"],
                           quartets=76, bounds={f: [s[f]["lo"], s[f]["hi"]]
                                                for f in ("current", "other", "contrast")})
        return dict(incomplete=sums)
    check(not sum(absent.values()), "missing records")
    arms = {a: by_arm(d, ids[a]) for a, d in data.items()}
    diffs = {a+"_minus_"+b: compare(data[a], data[b]) for a, b in contrasts()}
    return dict(arms=arms, changes=diffs)


def predecessor_end():
    """Require sealed predecessors. Their scores cannot affect eligibility."""
    from ..integrity.check import rosters
    last = ""
    for name, expected in sorted(rosters().items()):
        folder = RUNS / name
        check(digest((folder / "freeze.json").read_bytes()) == expected, "predecessor")
        _, archive = finished(folder)
        last = max(last, archive[-1][1]["finished_utc"])
    return last


def collect_prefix(folder, partial):
    if (folder / "seal.json").exists() or not partial:
        return finished(folder)[1]
    h, items = frozen(folder)
    log = folder / "events.jsonl"
    responses = recover(h, items, log.read_bytes() if log.exists() else b"")
    return [(r, responses[i] if i < len(responses) else None) for i, r in enumerate(items)]


def chronology(profiles, last):
    first = True
    ended = False
    blocks = 0
    for i, wave in schedule():
        part = profiles[wave[-1]][i*N:(i+1)*N]
        check(len(part) == N, "block")
        for row, reply in part:
            check(row["meta"]["block"] == i, "wrong period")
            if reply is None:
                ended = True
                continue
            start = reply["started_utc"]
            check(not ended and last <= start < STOP and (not first or start < START_BEFORE),
                  "order or cutoff")
            first = False
            last = reply["finished_utc"]
        blocks += int(not ended)
    return blocks


def report(partial=False):
    design = verify()
    profiles = {k: collect_prefix(ROSTERS / ("bridge_"+k), partial) for k in KEYS}
    blocks = chronology(profiles, predecessor_end())
    totals = {}
    for k, records in profiles.items():
        ends = [e for r, e in records if e is not None]
        usage = dict(received=len(ends), missing=len(records)-len(ends),
                     input_tokens=sum(e["input_tokens"] for e in ends),
                     output_tokens=sum(e["output_tokens"] for e in ends),
                     microseconds=sum(round(1e6*e["seconds"]) for e in ends),
                     length=sum(e["finish"] == "length" for e in ends))
        totals[k] = dict(usage=usage, **evaluate(records, partial))
    return dict(design=design, complete_blocks=blocks, sealed=not partial, profiles=totals)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    p.add_argument("--partial", action="store_true")
    opt = p.parse_args()
    result = report(opt.partial)
    dest = HERE / ("incomplete.json" if opt.partial else "results.json")
    if opt.write:
        create(dest, dump(result)+"\n")
    check(dest.read_text() == dump(result)+"\n", "changed replay")
    print(json.dumps({k: v["usage"] for k, v in result["profiles"].items()}))
