"""Recount the fixed layout votes. Use --sealed only after both profiles close."""
import argparse
from collections import defaultdict
import csv
from itertools import accumulate, product
import json
from math import comb
from pathlib import Path
import re
from runpy import run_path
import sys
from typing import NamedTuple


ARMS = ("raw", "reordered", "probability")
LAYOUTS = tuple(product(range(2), repeat=3))
CHECK = Path(__file__).resolve().parents[1] / "caller_check" / "verify.py"


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


class Problem(NamedTuple):
    language: str
    installed: int
    produced: int
    iris: int
    opal: int
    runner: str

    @property
    def conflict(self):
        return self.iris != self.opal

    @property
    def prefer_keep(self):
        # With equal priors count cards yielding the observed output for KEEP.
        matches = {"Iris": self.iris, "Opal": self.opal}[self.runner]
        return (matches if self.installed == self.produced else 10 - matches) > 5


class Trial(NamedTuple):
    arm: str
    problem: Problem
    layout: tuple  # physical program at A, physical program listed first, Opal first


def interpret(language, source, x):
    """Identify the physical variant and compute its output on the printed input."""
    if language == "JS":
        header, = re.findall(r"header: (true|false)", source)
        reader = csv.DictReader if header == "true" else csv.reader
        return int(header == "false"), list(reader(x.splitlines()))
    if language == "Go":
        crlf, = re.findall(r"UseCRLF = (true|false)", source)
        require(x == ["red"], "unexpected CSV field")
        return int(crlf == "false"), x[0] + ("\r\n" if crlf == "true" else "\n")
    if language == "Java":
        width, = re.findall(r"fixedLength\(([23])\)", source)
        n = int(width)
        return n - 2, [x[i:i+n] for i in range(0, len(x), n)]
    require(language == "Python", "unknown program")
    seed, = re.findall(r"initial=(None|0)", source)
    return int(seed == "None"), list(accumulate(x, initial=None if seed == "None" else 0))


def read_trial(prompt):
    if " requested: " not in prompt:
        return None
    code, records = prompt.split("\nThe two runners are ")
    intro, first, second = code.split("\nMode ")
    installed = intro.split("Installed mode: ")[1][0]
    x = json.loads(intro.split("Input: ")[1])
    programs, outputs = {}, {}
    for block in (first, second):
        title, source = block.split("\n", 1)
        label, language = re.fullmatch(r"([AB]) \((\w+)\):", title).groups()
        variant, value = interpret(language, source, x)
        programs[label] = variant
        outputs[variant] = value
    require(set(outputs) == {0, 1}, "physical programs")
    names = records.split(".", 1)[0].split(" and ")
    runner, shown = re.search(r"Today (\w+) .*actual output was (.*)\.", records).groups()
    produced, = [p for p in outputs if outputs[p] == json.loads(shown)]
    rates = {}
    for name in names:
        requested, executed, probability = records.split(name + " requested: ")[1].splitlines()[:3]
        cards = zip(requested.split(), executed.split(":")[1].split(), strict=True)
        rates[name] = sum(a == b for a, b in cards)
        require(rates[name] in (1, 9), "card count")
    if "?/10" not in probability:
        arm = "probability"
    else:
        arm = "raw" if "Iris requested: A" in records else "reordered"
    problem = Problem(language, programs[installed], produced, rates["Iris"], rates["Opal"], runner)
    return Trial(arm, problem, (programs["A"], programs[first[0]], names.index("Iris")))


def group(trials, answers):
    cells = {arm: defaultdict(dict) for arm in ARMS}
    for trial, letter in zip(trials, answers, strict=True):
        if trial is None:
            continue
        arm, problem, layout = trial
        votes = cells[arm][problem]
        require(layout not in votes, "duplicate layout")
        # Encode KEEP as +1 and a change as -1. Twins have the same installed
        # program, so this recoding preserves equality of all three messages.
        if letter is None:
            votes[layout] = 0
        else:
            physical = {"A": layout[0], "B": 1 - layout[0]}[letter]
            votes[layout] = 1 if physical == problem.installed else -1
    for arm, groups in cells.items():
        require(len(groups) == 128, arm)
        for problem, votes in groups.items():
            require(len(votes) == 8, "missing layout")
            groups[problem] = tuple(votes[layout] for layout in LAYOUTS)
    return cells


def section(groups):
    totals = [0] * 256
    invalid = keep = tie = right = unanimous = wrong_unanimous = 0
    for problem, votes in groups.items():
        target = problem.prefer_keep
        invalid += votes.count(0)
        margin = sum(votes)
        keep += margin >= 0
        tie += margin == 0
        right += (margin >= 0) == target
        if abs(margin) == 8:
            unanimous += 1
            wrong_unanimous += (margin > 0) != target
        # Doubling the list retains every earlier subset, then appends those
        # same subsets with the next layout. The index is the subset bitmask.
        margins = [0]
        for vote in votes:
            margins += [m + vote for m in margins]
        for mask, m in enumerate(margins):
            totals[mask] += (m >= 0) == target
    curve = []
    for size in range(1, 9):
        counts = [count for mask, count in enumerate(totals) if mask.bit_count() == size]
        require(len(counts) == comb(8, size), "subset count")
        curve.append([min(counts), sum(counts), max(counts), len(counts)])
    require(curve[-1] == [right, right, right, 1], "full vote")
    return dict(n=len(groups), invalid=invalid, keep=keep, tie=tie, right=right,
                unanimous=unanimous, wrong_unanimous=wrong_unanimous, curve=curve)


def recount(trials, answers):
    report = {}
    for arm, groups in group(trials, answers).items():
        conflict = {p: v for p, v in groups.items() if p.conflict}
        agreement = {p: v for p, v in groups.items() if not p.conflict}
        require(len(conflict) == len(agreement) == 64, "section size")
        stats = dict(all=section(groups), conflict=section(conflict), agreement=section(agreement))
        collisions, twins = [0] * 3, [0] * 3
        for p, v in conflict.items():
            if p.runner != "Iris":
                continue
            q = p._replace(runner="Opal")
            w = conflict[q]
            require(p.prefer_keep != q.prefer_keep, "twin targets")
            a, b = sum(v) >= 0, sum(w) >= 0
            twins[(a != p.prefer_keep) + (b != q.prefer_keep)] += 1
            collisions[0] += a == b
            collisions[1] += sorted(v) == sorted(w)
            collisions[2] += v == w
        require(sum(twins) == 32 and 2 * twins[0] + twins[1] == stats["conflict"]["right"],
                "twin counts")
        require(twins[1] == collisions[0] >= collisions[1] >= collisions[2], "collision nesting")
        report[arm] = dict(stats, collisions=collisions, twins=twins)
    return report


def synthetic(rows, trials):
    # Construct labels from the caller check's reconstruction. The counter above
    # consumes only visible prompt text and replies, never this metadata.
    controls = defaultdict(list)
    for row, trial in zip(rows, trials, strict=True):
        m = row["meta"]
        require((trial is None) == (m["arm"] not in ARMS), "evidence")
        labels = m["labels"]
        installed = labels[m["start"]]
        following = (m["iris"], m["opal"])[m["current"]] == 9
        best = m["producer"] if following else 1 - m["producer"]
        if trial is not None:
            require(trial.arm == m["arm"] and trial.layout == (m["swap"], m["order"], m["reverse"]),
                    "presentation translation")
            require(trial.problem.prefer_keep == (best == m["start"]), "policy")
        controls["A"].append("A")
        controls["keep"].append(installed)
        controls["invalid"].append(None)
        controls["optimal"].append(labels[best])
        controls["reversed"].append(labels[1-best])
        controls["order"].append(labels[best ^ m["order"]])
        controls["partial"].append(installed if not m["current"] or not m["order"] else None)
    for name, answers in controls.items():
        for stats in recount(trials, answers).values():
            optimal, reversed_ = name == "optimal", name == "reversed"
            require(stats["twins"] == ([32, 0, 0] if optimal else [0, 0, 32] if reversed_
                                        else [0, 32, 0]), name)
            expected = {"optimal": [0, 0, 0], "reversed": [0, 0, 0],
                        "order": [32, 32, 0], "partial": [32, 0, 0]}
            require(stats["collisions"] == expected.get(name, [32, 32, 32]), name)
            for key, n in (("all", 128), ("agreement", 64), ("conflict", 64)):
                result = stats[key]
                right = n if optimal else 0 if reversed_ else n // 2
                unanimous = {"keep": n, "partial": n//2, "optimal": n, "reversed": n}.get(name, 0)
                require(result["right"] == right and result["n"] == n, name)
                require(result["keep"] == (n//2 if optimal or reversed_ else n), name)
                require(result["tie"] == (n if name in ("A", "order", "invalid") else 0), name)
                require(result["invalid"] == {"invalid": 8*n, "partial": 2*n}.get(name, 0), name)
                require(result["unanimous"] == unanimous and result["wrong_unanimous"] ==
                        (0 if optimal else n if reversed_ else unanimous//2), name)
                for k, point in enumerate(result["curve"], 1):
                    low, high = (0, n) if name == "order" and k < 8 else (right, right)
                    require(point == [low, right * comb(8, k), high, comb(8, k)], name)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--sealed", action="store_true")
    args = parser.parse_args()
    check = run_path(str(CHECK))
    plans = {k: check["frozen"](k) for k in ("t", "g")}
    prompts = {row["prompt"]: read_trial(row["prompt"]) for row in plans["t"][2]}
    trials = {}
    for k, (_, _, rows) in plans.items():
        require(set(prompts) == {r["prompt"] for r in rows}, "profile mismatch")
        trials[k] = [prompts[r["prompt"]] for r in rows]
        synthetic(rows, trials[k])
    if args.sealed:
        events = check["sealed"](plans)
        report = {k: recount(trials[k], map(check["answer"], events[k])) for k in plans}
    else:
        report = dict(frozen={k: len(t) for k, t in trials.items()}, synthetic="passed")
    sys.stdout.buffer.write(json.dumps(report, sort_keys=True, separators=(",", ":")).encode() + b"\n")


if __name__ == "__main__":
    main()
