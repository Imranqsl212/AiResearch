"""Decision-to-execution witnesses. Each project has a deterministic inspection pair.

Use a fixed pair selector for navigation only. Estimates always use the full
crossing. Preserve the bookmarked P03 example and check its literal semantics.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys
import tomllib

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from design import PROFILES, clients, schedule, text_hash
from estimands import evaluate, weights
from records import HERE, PIDS, Source, decode, pretty, render, require, tabulate
from streams import VALID, read_all


def check_rows(left, right, prompts):
    require(left.state == right.state == VALID and left.task.arm == "posterior" and
            left.task.first == 0 and left.task._replace(first=1) == right.task, "unpaired witness")
    require(all(text_hash(prompts[x.task]) == x.prompt for x in (left, right)), "prompt digest")
    a, b = (prompts[x.task].splitlines() for x in (left, right))
    diff = [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]
    require(len(diff) == 2 and diff[0]+1 == diff[1] and
            [a[i] for i in diff] == [b[i] for i in reversed(diff)], "changed evidence")
    require(left.job == right.job and weights(left.task) == weights(right.task), "different target")


def bookmark(z, c, prompts, x, y):
    """The worked example can be checked without the third-party TOML writer."""
    check_rows(x, y, prompts)
    require(c.pid == "P03" and x.task.pid == c.pid and x.choice == 0 and y.choice == 1 and
            (x.task.rate, x.task.obs, x.task.menu, x.task.flip) == (9, 0, 0, 0), "P03 layout")
    require(c.spec["options"] == [False, True] and c.spec["inputs"][:2] == ["a\nb", "short"]
            and c.spec["inputs"][7] == "a\r\nb", "P03 inputs")
    raw = z.obj("Inputs/Executions/P03-0.json")["calls"]
    reads = z.obj("Statistics/Readback/P03.json")["pairs"]
    values = []
    for outcome, stored in zip(raw, reads, strict=True):
        v = [tomllib.loads(record[1]) for record in outcome["selected"]]
        require(v == stored["output"] and (v[0] == v[1]) == stored["native_equal"], "read receipt")
        values.append(v)
    require(values[7] == [{"s":"a\r\nb"}, {"s":"a\nb"}] and
            [i for i, (a,b) in enumerate(values) if a!=b] == [7], "P03 reader impact")
    scores = [evaluate(c, d.task, d) for d in (x, y)]
    require([r.loss for r in scores] == [F(3,40), F(27,40)], "P03 risks")
    return dict(project=c.pid, version=c.version, x=x.index, y=y.index, p0=str(weights(x.task)[0]),
                a=x.letter, b=y.letter, wire=sum(c.mask), reads=sum(a!=b for a,b in values[2:]),
                both=int(c.both), left_loss_pct=float(100*scores[0].loss),
                right_loss_pct=float(100*scores[1].loss), reader_index=7,
                left_read=values[7][0], right_read=values[7][1])


def inspection(panel, bank, prompts):
    """One witness per project. Prefer a changed file, then profile and sequence."""
    for pid in PIDS:
        c = panel[pid]
        pairs = []
        for i, profile in enumerate(PROFILES):
            block = bank["main", profile]
            for task, x in block.items():
                if task.pid == pid and task.arm == "posterior" and task.first == 0:
                    y = block[task._replace(first=1)]
                    check_rows(x, y, prompts)
                    pairs.append((x.choice == y.choice, i, x.index, x, y))
        same, idx, seq, x, y = min(pairs)
        result = dict(project=pid, package=c.name, version=c.version, row_pairs=len(pairs),
                      switches=sum(not z[0] for z in pairs), profile=PROFILES[idx],
                      raw=f"Inputs/Runs/{x.job}/result/panel/{PROFILES[idx]}.jsonl.gz",
                      execution=f"Inputs/Executions/{pid}-0.json",
                      observed=x.task.obs, r=str(F(x.task.rate,10)), p0=str(weights(x.task)[0]),
                      check_both=int(c.both), distance=sum(c.mask), mask="".join(map(str,c.mask)))
        for label, d in (("x", x), ("y", y)):
            s = evaluate(c, d.task, d)
            require(d.letter == decode(d.raw) and s.loss is not None, "reply")
            details = dict(seq=d.index, launch=2*d.index-1, receipt=2*d.index, uid=d.task.uid(),
                           request=d.request, reply=d.letter, choice=d.choice,
                           selected=c.source_hashes[f"client{d.choice}.py"],
                           loss=str(s.loss), false_pass=str(s.missed))
            result.update({label + "_" + k: v for k,v in details.items()})
        result["outputs"] = 0 if same else sum(c.mask)
        yield result


def summary(panel, bank, example, cases):
    primary = Counter()
    sizes = Counter()
    for pid in PIDS:
        sizes[sum(t.pid == pid for t in bank["main","olmo"])] += 1
    for profile in PROFILES:
        for t, d in bank["main", profile].items():
            primary[t.arm] += 1
            primary["main"] += 1
            primary["controls" if t.arm in ("copy","named") else "decisions"] += 1
            primary["valid"] += int(d.state == VALID)
    check = bank["reason", "think"]
    extra = dict(planned=sum(len(v) for k,v in bank.items() if k[0] != "main"),
                 reason_empty=sum(not r.raw for r in check.values()),
                 reason_empty_length=sum(not r.raw and r.finish == "length" for r in check.values()),
                 reason_empty_stop=sum(not r.raw and r.finish == "stop" for r in check.values()),
                 reason_valid_task=sum(r.state == VALID and t.arm not in ("copy","named")
                                       for t,r in check.items()))
    left, right = [x for x in cases if x["project"] == "P03"][0], example
    require(left["distance"] == right["wire"], "worked example")
    primary.update(projects=len(panel), profiles=len(PROFILES), blocks=len(panel)*len(PROFILES),
                   max_main=max(sizes), min_main=min(sizes), masked_projects=sum(c.both for c in panel.values()),
                   posterior_changed_projects=sum(r["switches"] > 0 for r in cases),
                   posterior_switches=sum(r["switches"] for r in cases),
                   posterior_pairs=sum(r["row_pairs"] for r in cases))
    require(primary["main"] == primary["valid"] and set(sizes) == {44, 72},
            "applicability of casebook")
    primary.update(min_schedule=44*primary["blocks"], max_schedule=72*primary["blocks"],
                   one_observation=sizes[44], two_observations=sizes[72])
    require(primary["min_schedule"] == 3960 and primary["max_schedule"] == 6480 and
            primary["main"] == sum(size*n for size,n in sizes.items())*len(PROFILES),
            "count of projects, profiles and scheduled messages")
    return dict(example=example, schedules=dict(primary), supplements=extra)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with Source() as z:
        panel = clients(z)
        bank, _, _ = read_all(z, panel)
        pair = sorted((d for d in bank["main", "olmo"].values() if d.index in (1686, 1689)),
                      key=lambda x: x.index)
        prompts = dict(schedule(panel, "main"))
        example = bookmark(z, panel["P03"], prompts, *pair)
        cases = list(inspection(panel, bank, prompts))
        report = summary(panel, bank, example, cases)
    render(HERE/"results/cases.csv", tabulate(cases), args.write)
    render(HERE/"results/casebook.json", pretty(report), args.write)
    print("Matched P03 decision, typed readback and a fixed navigation pair per project")


if __name__ == "__main__":
    main()
