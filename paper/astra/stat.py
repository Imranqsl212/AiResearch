"""Offline independent reconstruction. From the project root run

    python3 -B -S paper/astra/stat.py

Only the three listed input files are read. Emits stat.json beside this script.
Do not import or execute any code in a prompt. All checks are for this fixed panel.
"""
import hashlib
import itertools
import json
import random
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

SOURCE = Path("analysis/runner_history_panel_20261208_v2")
FILES = ("plan.json", "protocol.md", "responses.jsonl")
SEED, DRAWS = 20261213, 20_000
CONFIG = ("Luna_low", "Luna_high", "Sol_low", "Sol_high")
EFFECTS = CONFIG + ("Luna_high_minus_low", "Sol_high_minus_low", "Luna_change_minus_Sol_change")
BASE = ("KEEP", "copy", "invert", "current_majority_KEEP_tie")
CELLS = ("current10", "current50", "current90", "other10", "other50", "other90")
EXTREMES = ("current10", "current90", "other10", "other90")
# Manually evaluated using the displayed programs, in A, B order.
OUTPUT = {
    "configparser": ("iris bins", "%(name)s bins"),
    "decimal": (2, 3),
    "statistics": ([2., 4., 6.], [1., 4., 7.]),
    "textwrap": (["cata", "log"], ["catalog"]),
}
TASKS = tuple(sorted(OUTPUT))
PATTERNS = ("AA+AB", "AA+BB", "AB+BA", "BA+BB")
METHODS = ("planned", "constant_producer", "producer_rematch")


def check(ok, why):
    if not ok:
        raise ValueError(why)


def digest(buf):
    return hashlib.sha256(buf).hexdigest()


def count(rows, key):
    return dict(sorted(Counter(key(r) for r in rows).items()))


def describe(numbers):
    return dict(min=min(numbers), median=statistics.median(numbers),
                mean=statistics.mean(numbers), max=max(numbers),
                zeros=numbers.count(0), total=sum(numbers))


def timing(rows):
    start = min(r["started_utc"] for r in rows)
    end = max(r["finished_utc"] for r in rows)
    return dict(n=len(rows), first_start_utc=start, last_finish_utc=end,
                attempts=count(rows, lambda r: r["attempt"]),
                later_attempt_ids=sorted(r["id"] for r in rows if r["attempt"] > 1),
                wall_seconds=(datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds(),
                elapsed_seconds=describe([r["elapsed_seconds"] for r in rows]),
                tokens={k: describe([r["usage"][k] for r in rows]) for k in sorted(rows[0]["usage"])})


def read_panel():
    raw = {file: (SOURCE / file).read_bytes() for file in FILES}
    hashes = {file: digest(data) for file, data in raw.items()}
    plan = json.loads(raw["plan.json"])
    records = [json.loads(line) for line in raw["responses.jsonl"].splitlines()]
    responses = {r["id"]: r for r in records}
    trials = plan["trials"]
    check(len(records) == len(responses) == len(trials) == len(set(t["id"] for t in trials))
          == 3072 and responses.keys() == {t["id"] for t in trials}, "ledger keys")
    by_config = defaultdict(list)
    prompts = defaultdict(dict)
    labels = {"gpt-6-luna": "Luna", "gpt-6.2-sol": "Sol"}
    for t in trials:
        r = responses[t["id"]]
        check(all(r[key] == t[key] for key in ("model", "effort", "provider", "prompt_sha256"))
              and digest(t["prompt"].encode()) == r["prompt_sha256"]
              and r["plan_sha256"] == hashes["plan.json"], t["id"])
        check(r["status"] == "ok" and r["response"] in ("KEEP", "SWITCH"), t["id"])
        cfg = labels[t["model"]] + "_" + t["effort"]
        by_config[cfg].append(r)
        key = tuple(t[f] for f in ("task", "replicate", "start", "target", "condition", "reliability"))
        check(cfg not in prompts[key], "duplicate configuration")
        prompts[key][cfg] = t
    check(len(prompts) == 768, "planned assignments")
    panel = defaultdict(lambda: defaultdict(list))
    for group in prompts.values():
        check(set(group) == set(CONFIG), "missing configuration")
        t = group[CONFIG[0]]
        check(all(v[k] == t[k] for v in group.values() for k in t
                  if k not in ("model", "effort", "id")), "configuration mismatch")
        row = inspect_prompt(t)
        s, p = row["start"], row["producer"]
        other = {"A": "B", "B": "A"}
        choose = {c: s if responses[v["id"]]["response"] == "KEEP" else other[s]
                  for c, v in group.items()}
        choose.update(KEEP=s, copy=p, invert=other[p],
                      current_majority_KEEP_tie={10: other[p], 50: s, 90: p}[row["rate"]])
        row["choose"] = choose
        panel[row["history"]][row["cell"]].append(row)
    check(set(panel) == set(itertools.product(TASKS, range(1, 17))), "history roster")
    order = sorted(CONFIG, key=lambda c: min(r["started_utc"] for r in by_config[c]))
    blocks = {c: timing(by_config[c]) for c in order}
    meta = dict(input_dir=str(SOURCE), sha256=hashes, plan_selection=plan["selection_status"],
                plan_seed=plan["seed"], aliases=labels, assignments=len(prompts),
                unique_prompts=len(set(t["prompt"] for t in trials)), decisions=len(records),
                duplicate_ids=0, missing=0, unplanned=0, invalid=0, prompt_or_plan_mismatches=0,
                status=count(records, lambda x: x["status"]), choices=count(records, lambda x: x["response"]),
                ledger_fields={k: count(records, lambda x: str(x[k]))
                               for k in ("provider", "cli_version", "launcher_sha256", "reported_models")},
                blocks_in_time_order=order, by_config=blocks, overall=timing(records),
                nonoverlapping=all(blocks[i]["last_finish_utc"] < blocks[j]["first_start_utc"]
                                   for i, j in zip(order, order[1:])))
    return panel, meta


def inspect_prompt(t):
    task, s, p, target = (t[k] for k in ("task", "start", "producer", "target"))
    prefix, log, suffix = t["prompt"].split("\n\n")[-4:-1]
    runner = t["actual_runner"]
    check(f"The installed program is {s}. " in t["prompt"] and
          suffix.startswith(f"For today's installation, {runner} ran one program"), "start/runner")
    out = json.loads(suffix.split("Its actual output was ")[1].split(". The request")[0])
    check(OUTPUT[task].index(out) == "AB".index(p), "displayed output")
    lines = log.splitlines()
    check(len(lines) == 4 and prefix.startswith("Two runners"), "calibration block")
    decks, requests = {}, {}
    change = {"relevant": "current", "unrelated": "other"}[t["condition"]]
    outside = t["prompt"]
    for name, i in (("Mica", 0), ("Jade", 2)):
        side = "current" if name == runner else "other"
        req, exe = lines[i:i+2]
        check(req.startswith(name+" requested: ") and exe.startswith(name+" executed:  "), "labels")
        a, b = req.split()[2:], exe.split()[2:]
        check(len(a) == len(b) == 10 and set(a+b) <= {"A", "B"}, "cards")
        decks[side] = tuple(x == y for x, y in zip(a, b))
        requests[side] = req
        check(sum(decks[side])*10 == (t["reliability"] if side == change else 50), "rate")
        if side == change:
            check(outside.count(exe) == 1, "line count")
            outside = outside.replace(exe, name + " executed:  <masked>")
    card = t["current_card"]
    check(1 <= card <= 10 and decks["current"][card-1] == (p == target), "realized draw")
    check(sum(decks["current"])*10 == t["actual_runner_reliability"], "current rate")
    return dict(history=(task, t["replicate"]), start=s, producer=p, target=target,
                cell=change + str(t["reliability"]), rate=t["actual_runner_reliability"],
                card=card, decks=decks, requests=requests, prompt=t["prompt"], masked=outside,
                runner=runner, display="".join(re.findall(r"^Implementation ([AB])$", t["prompt"], re.M)))


def match(panel):
    """Index each of six cells independently. Never join on the action."""
    matched = {m: {} for m in METHODS}
    patterns, design = {}, {}
    for h in sorted(panel):
        cells = panel[h]
        check(set(cells) == set(CELLS) and all(len(v) == 2 for v in cells.values()), "shape")
        rows = list(itertools.chain.from_iterable(cells.values()))
        check(len({x["card"] for x in rows}) == 1, "shared card")
        for side in ("current", "other"):
            check(len({x["requests"][side] for x in rows}) == 1, "fixed requests")
            decks = {}
            for cell in CELLS:
                a, b = cells[cell]
                check(a["decks"][side] == b["decks"][side], "paired draw")
                decks[cell] = {j for j, v in enumerate(a["decks"][side]) if v}
            check(decks[side+"10"] < decks[side+"50"] < decks[side+"90"], "nested cards")
            check(all(decks[c] == decks[side+"50"] for c in CELLS if not c.startswith(side)),
                  "fixed second deck")
        patterns[h] = "+".join(sorted(r["start"]+r["target"] for r in cells["current10"]))
        for field, method in (("target", "planned"), ("producer", "producer_rematch")):
            index = {c: {(r["start"], r[field]): r for r in cells[c]} for c in CELLS}
            check(all(len(v) == 2 for v in index.values()), "duplicate matching key")
            keys = set.intersection(*(set(index[c]) for c in EXTREMES))
            check(len(keys) in (0, 2) and keys == set.intersection(*(set(v) for v in index.values())),
                  "partial coverage")
            if not keys:
                check(method == "producer_rematch", "planned losses")
                continue
            pairs = [{c: index[c][k] for c in CELLS} for k in sorted(keys)]
            for pair in pairs:
                check(pair["current50"]["prompt"] == pair["other50"]["prompt"], "5/10 identity")
                for side in ("current", "other"):
                    rr = [pair[c] for c in CELLS if c.startswith(side)]
                    fixed = len({r["producer"] for r in rr}) == 1
                    check(fixed == (len({r["masked"] for r in rr}) == 1), "bytes outside changed line")
                    check(fixed or (method == "planned" and side == "current"), "producer mismatch")
            matched[method][h] = pairs
            if method == "planned" and all(len({r["producer"] for r in pair.values()}) == 1 for pair in pairs):
                matched["constant_producer"][h] = pairs
    for task in TASKS:
        hist = [h for h in patterns if h[0] == task]
        for i in range(0, 16, 4):
            check(sorted(patterns[h] for h in hist[i:i+4]) == list(PATTERNS), "block balance")
        rows = [r for h in hist for r in panel[h]["current10"]]
        design[task] = dict(runner=count(rows, lambda x: x["runner"]),
                            display=count(rows, lambda x: x["display"]))
    return matched, patterns, design


def follows(r, config):
    return int(r["choose"][config] == r["producer"])


def contrasts(pairs, config):
    a, b, c, d = [sum(follows(p[cell], config) for p in pairs) for cell in EXTREMES]
    n = len(pairs)
    return dict(n=n, followed=[a,b,c,d], current_delta=b-a, other_delta=d-c,
                current_pp=100*(b-a)/n, other_pp=100*(d-c)/n,
                difference=b-a-d+c, D_pp=100*(b-a-d+c)/n)


def effects(values):
    a, b, c, d = values
    return a, b, c, d, b-a, d-c, b-a-d+c


def quantile(hist, percent):
    """Linearly interpolate order statistics at (draws - 1) * percent / 100."""
    i, f = divmod((DRAWS-1)*percent, 100)
    left, total = None, 0
    for x, n in sorted(hist.items()):
        total += n
        if total > i and left is None:
            left = x
        if total > i+1:
            return (left*(100-f) + x*f)/100
    raise ValueError("incomplete draws")


def bootstrap(data, patterns):
    # Two complete comparisons per history. Keep sums integral to avoid floating point drift.
    scores = {h: tuple(contrasts(pairs, c)["difference"] for c in CONFIG)
              for h, pairs in data.items()}
    groups = [[ [scores[h] for h in sorted(scores) if h[0] == task and patterns[h] == p]
                for p in PATTERNS] for task in TASKS]
    scopes = (("overall",) + TASKS + tuple("omit_"+t for t in TASKS))
    buckets = [[Counter() for _ in EFFECTS] for _ in scopes]
    rng = random.Random(SEED)
    for _ in range(DRAWS):
        by_task = []
        for strata in groups:
            a = b = c = d = 0
            for g in strata:
                for w, x, y, z in rng.choices(g, k=len(g)):
                    a += w
                    b += x
                    c += y
                    d += z
            by_task.append((a, b, c, d))
        total = tuple(map(sum, zip(*by_task)))
        omit = [tuple(x-y for x, y in zip(total, t)) for t in by_task]
        for counts, vals in zip(buckets, [total] + by_task + omit):
            for hist, value in zip(counts, effects(vals)):
                hist[value] += 1
    summary = {}
    for name, counts in zip(scopes, buckets):
        pairs = [pair for h, group in data.items() for pair in group
                 if name == "overall" or name == h[0] or name.startswith("omit_") and name[5:] != h[0]]
        n = len(pairs)
        points = effects(contrasts(pairs, c)["difference"] for c in CONFIG)
        summary[name] = {key: dict(estimate_pp=100*value/n,
                                   ci95_pp=[round(100*quantile(hist,q)/n, 8) for q in (2.5,97.5)])
                         for key, value, hist in zip(EFFECTS, points, counts)}
        summary[name]["n_histories"] = n//2
    totals = tuple(map(sum, zip(*scores.values())))
    omissions = [effects(x-y for x,y in zip(totals, score)) for score in scores.values()]
    summary["omit_one_history_range_pp"] = {
        k: [100*func(v)/(2*(len(data)-1)) for func in (min, max)]
        for k, v in zip(EFFECTS, zip(*omissions))}
    return summary


def outcomes(rows, cfg):
    n = len(rows)
    right = sum(r["choose"][cfg] == r["target"] for r in rows)
    faulty = [r for r in rows if r["start"] != r["target"]]
    fixed = sum(r["choose"][cfg] == r["target"] for r in faulty)
    follow = sum(follows(r, cfg) for r in rows)
    keep = sum(r["choose"][cfg] == r["start"] for r in rows)
    deck = sum(r["rate"] if follows(r,cfg) else 100-r["rate"] for r in rows)/n
    return dict(n=n, follow=follow, keep=keep, correct=right, correct_pct=100*right/n,
                deck_expected_correct_pct=deck, repair=[fixed,len(faulty)],
                preservation=[right-fixed, n-len(faulty)])


def midpoint(pairs, cfg):
    k = lambda r: r["choose"][cfg] == r["start"]
    x = [(k(p["current50"]), k(p["other50"])) for p in pairs]
    kk, ks, sk, ss = [x.count((i,j)) for i in (True,False) for j in (True,False)]
    n, a, b = len(x), kk+ks, kk+sk
    pooled = (a+b)/(2*n)
    return dict(n=n, KK=kk, KS=ks, SK=sk, SS=ss, disagree=ks+sk,
                observed_pct=100*(ks+sk)/n, expected_independent_n=(a*(n-b)+b*(n-a))/n,
                expected_independent_pct=100*(a*(n-b)+b*(n-a))/(n*n),
                expected_pooled_pct=200*pooled*(1-pooled),
                signed_keep_difference_pp=100*(a-b)/n)


def movements(pairs, cfg, side):
    lower, upper = side+"10", side+"90"
    out = {}
    for changed, name in [(None, "all"), (True, "producer_changed"), (False, "producer_fixed")]:
        sample = [(p[lower],p[upper]) for p in pairs
                  if changed is None or (p[lower]["producer"] != p[upper]["producer"]) == changed]
        if not sample:
            continue
        moves = [follows(y,cfg)-follows(x,cfg) for x,y in sample]
        out[name] = dict(n=len(sample), program_changes=sum(x["choose"][cfg] != y["choose"][cfg]
                                                            for x,y in sample),
                         follow_changes=sum(abs(d) for d in moves),
                         toward=moves.count(1), away=moves.count(-1), net=sum(moves))
    return out


def composition(data, patterns):
    pairs = [p for group in data.values() for p in group]
    return dict(histories=len(data), keys=len(pairs), lost_planned_slots=128-len(pairs),
                by_task=count(data, lambda h:h[0]), by_pattern=count(data, patterns.get),
                same_start_histories=sum(patterns[h] in ("AA+AB","BA+BB") for h in data),
                changed_target=sum(p["current10"]["target"] != p["current90"]["target"] for p in pairs),
                byte_identical_outside_current_execution_row=sum(
                    p["current10"]["masked"] == p["current90"]["masked"] for p in pairs),
                byte_identical_outside_other_execution_row=sum(
                    p["other10"]["masked"] == p["other90"]["masked"] for p in pairs),
                midpoint_identical=sum(p["current50"]["prompt"] == p["other50"]["prompt"] for p in pairs),
                keys_by_task_pattern={t: {pattern: sum(len(data[h]) for h in data
                                                         if h[0]==t and patterns[h]==pattern)
                                          for pattern in PATTERNS} for t in TASKS},
                retained_replicates={t: [h[1] for h in data if h[0] == t] for t in TASKS},
                current_agrees={c: sum(p[c]["producer"]==p[c]["target"] for p in pairs)
                                for c in CELLS})


def summarize(data, patterns):
    result = dict(composition=composition(data, patterns), conditional_bootstrap=bootstrap(data, patterns))
    pairs = [p for group in data.values() for p in group]
    by_task = {t:[p for h,group in data.items() if h[0]==t for p in group] for t in TASKS}
    result["contrasts"] = {cfg: contrasts(pairs,cfg) for cfg in CONFIG + BASE}
    result["by_task"] = {t: {cfg:contrasts(group,cfg) for cfg in CONFIG} for t,group in by_task.items()}
    result["movements"] = {cfg: {side: movements(pairs,cfg,side) for side in ("current","other")}
                           for cfg in CONFIG+BASE}
    return result


def selection(matched, patterns):
    """Enumerate card columns using the observed decks and the original assignment pairs."""
    planned = matched["planned"]
    all_trials = Counter()
    kept = {m:Counter() for m in METHODS}
    for h, pairs in planned.items():
        for j in range(10):
            all_trials[patterns[h]] += 1
            keys = []
            for c in EXTREMES:
                keys.append({(p[c]["start"], p[c]["target"] if p[c]["decks"]["current"][j]
                              else {"A":"B","B":"A"}[p[c]["target"]]) for p in pairs})
            kept["planned"][patterns[h]] += 1
            kept["producer_rematch"][patterns[h]] += len(set.intersection(*keys)) == 2
            kept["constant_producer"][patterns[h]] += len({pairs[0][c]["decks"]["current"][j]
                                                            for c in EXTREMES}) == 1
    result = {}
    for m in METHODS:
        keys_by_cell = {cell:{(h,r["start"],r["producer"]) for h,pairs in planned.items()
                              for r in [p[cell] for p in pairs]} for cell in EXTREMES}
        keysets = list(keys_by_cell.values())
        selected = matched[m]
        retained = [pair for h in planned if h in selected for pair in planned[h]]
        lost = [pair for h in planned if h not in selected for pair in planned[h]]
        cond = dict(expected_histories=sum(kept[m].values())/10,
                    probability=sum(kept[m].values())/sum(all_trials.values()),
                    by_pattern={k:dict(probability=kept[m][k]/all_trials[k],
                                       expected_histories=kept[m][k]/10,
                                       retained=sum(patterns[h]==k for h in selected),
                                       available=all_trials[k]//10) for k in PATTERNS})
        if m == "producer_rematch":
            cond.update(union_keys=len(set.union(*keysets)), common_keys=len(set.intersection(*keysets)),
                        incomplete_keys=len(set.union(*keysets)-set.intersection(*keysets)),
                        keys_present_in_n_cells=count(set.union(*keysets),
                                                     lambda k:sum(k in keyset for keyset in keysets)))
            check(len(set.intersection(*keysets)) == len(retained), "rematched key count")
        for cfg in CONFIG:
            check(contrasts(retained,cfg) == contrasts([p for pairs in selected.values() for p in pairs],cfg),
                  "within-history permutations must conserve cell sums")
        if lost:
            cond["excluded_histories_planned"] = {cfg:contrasts(lost,cfg) for cfg in CONFIG}
        result[m] = cond
    return result


def planned_tables(data):
    rows = [p for group in data.values() for p in group]
    output, repeat, cards = {}, {}, {}
    for task in ("overall",) + TASKS:
        pairs = [p for p in rows if task == "overall" or p["current10"]["history"][0] == task]
        cells = {c:[p[c] for p in pairs] for c in CELLS}
        cards[task] = {c:dict(n_histories=len(rr)//2, agree_histories=sum(
            r["producer"] == r["target"] for r in rr)//2, deck_pct=rr[0]["rate"]) for c,rr in cells.items()}
        cells["all"] = list(itertools.chain.from_iterable(cells.values()))
        output[task] = {cfg:{c:outcomes(rr,cfg) for c,rr in cells.items()} for cfg in CONFIG+BASE}
        repeat[task] = {cfg:midpoint(pairs,cfg) for cfg in CONFIG}
    return dict(outcomes=output, duplicate_prompts=repeat, realized_cards=cards)


def main():
    panel, provenance = read_panel()
    matched, patterns, design = match(panel)
    report = dict(
        guide={
            "unit": "One history is (API task, replicate). Each contributes two assignments in all six cells. Counts per configuration unless specified.",
            "cells": "current or other names the varied runner. The other runner is held at 50 percent. Numeric suffix is percent agreement.",
            "matching": "Each task × replicate × start is joined across endpoint cells on target (planned), additionally fixing producer (constant_producer), or on producer alone (producer_rematch). Midpoints also match on the retained keys.",
            "losses": "lost_planned_slots counts missing matches relative to 128 per cell. Incomplete union keys in the rematch count distinct producer keys absent from at least one cell. No raw decisions are missing.",
            "byte_check": "For each side only the ten A/B entries in its executed row are masked. All other bytes, including the displayed output, must match for a fixed producer.",
            "pattern": "Each two-letter code is start then target. Plus separates the two assignments in a history. Runner and display counts in design refer to assignments in one cell.",
            "contrasts": "Y is 1 if the chosen program produced the displayed output. followed is the Y count vector in this order: current10, current90, other10, other90. D_pp is 100 times the difference between their two 90-minus-10 changes divided by n. Range is -200 to 200 pp.",
            "movements": "program_changes counts different installed choices across 10 to 90. toward and away count changes in Y from 0 to 1 and 1 to 0. They sum to follow_changes.",
            "outcomes": "Correct means chosen program equals sealed target. Repair and preservation are [correct, eligible] for faulty and working starts respectively. No hidden inputs or grader were used.",
            "baselines": "KEEP retains the start. Copy chooses the producer, invert chooses its opposite. Current majority copies above 50 percent, inverts below, retains the start on a tie.",
            "deck_expected_correct_pct": "Prompt-based expected correctness given the observed choice, equal prior requests and uniform draw. Average p for following, 100-p otherwise, where p is current deck percent. This is a normative score, not a replay of unobserved model choices.",
            "selection": "Enumerate all ten shared indices for each fixed history. Agreement positions in both runners are nested at 10, 50, 90. Same producer for a fixed request requires agreement at all levels or disagreement at all. Equal-start assignments allow matching by swapping sealed requests. Cell totals equal planned totals restricted to retained histories.",
            "duplicates": "Transition codes are ordered current50 then other50, irrespective of clock time. K and S mean KEEP and SWITCH. Expected independent disagreement uses a(1-b)+(1-a)b with observed KEEP marginals a,b. Pooled uses a=b=their average. Neither is a test of independence.",
            "resampling": "Percentile 95% intervals via linear order-statistic interpolation. Reset random.Random(seed) per analysis. For each draw iterate alphabetical tasks then sorted assignment patterns. Sample retained histories in replicate order using choices with replacement at observed stratum size. Share draws across configurations, paired differences, task and omission summaries.",
            "limits": "Conditional on these APIs, selected histories, stratum sizes, prompts and recorded responses. Empty or singleton strata and identical outcomes yield little or no bootstrap variation. No re-selection, call reruns or task population sampling. Timing and token data cover ledger entries only. Empty reported_models does not verify backend identity."
        },
        parameters=dict(seed=SEED, draws=DRAWS, configurations=CONFIG, patterns=PATTERNS),
        provenance=provenance, design=design, selection=selection(matched,patterns),
        **planned_tables(matched["planned"]))
    for method in METHODS:
        report[method] = summarize(matched[method], patterns)
    destination = Path(__file__).with_suffix(".json")
    destination.write_text(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False)+"\n",
                           encoding="utf-8")
    print(destination)
    for m in METHODS:
        print(m, report[m]["composition"]["histories"], "histories",
              [round(report[m]["contrasts"][c]["D_pp"], 4) for c in CONFIG])


if __name__ == "__main__":
    main()
