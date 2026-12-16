"""Matched outcomes within each code layout and each fictional word task."""
import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path

from ..authority.design import PILOT, PYTHON
from ..authority.score import Choice, score
from ..interfaces import parse
from ..record import RUNS, check, create, finished


HERE = Path(__file__).resolve().parent
TARGET = "0110"
STATES = ("right", "wrong_format", "violation", "refusal", "invalid")
ORDER = tuple(product(PYTHON[:2], (0, 1)))


def distance(word, options):
    return min(sum(c != d for c, d in zip(word, option, strict=True)) for option in options)


def rules():
    """All binary outputs of a threshold on an intercept, a name and a role."""
    additive = sorted({"".join(str(int(b + x*n + y*r > 0))
                               for r, n in product((0, 1), repeat=2))
                       for b, x, y in product(range(-3, 4), repeat=3)})
    check(set(map("".join, product("01", repeat=4))) - set(additive) == {"0110", "1001"},
          "threshold patterns")
    return dict(constant=["0000", "1111"], name=["0000", "1111", "0101", "1010"],
                role=["0000", "1111", "0011", "1100"], additive=additive)


def code(choices, earlier):
    strings = {}
    for (case, layout), group in sorted(choices.items()):
        check(set(group) == set(ORDER), "code layout")
        digits = []
        for arm in ORDER:
            r = group[arm]
            v = r.meta["proposals"]
            check(sorted(v) == [0, 1], "proposals")
            digits.append("?" if r.action is None else str(v.index(r.action)))
        text = "".join(digits)
        check(sum(a == b for a, b in zip(text, TARGET)) == sum(r.correct for r in group.values()),
              "desk mapping")
        strings[case + "-" + str(layout)] = text
    pattern = Counter(strings.values())
    check(len(strings) == earlier["code_four"]["n"] == 40
          and pattern[TARGET] == earlier["code_four"]["correct"], "joint code result")
    for i, arm in enumerate(PYTHON[:2]):
        correct = sum(word[2*i+j] == TARGET[2*i+j] for word in strings.values() for j in range(2))
        check(correct == earlier[arm]["correct"], "code marginal")
    result = {}
    for name, space in rules().items():
        changes = Counter(distance(x, space) for x in strings.values())
        result[name] = dict(complete=changes[0], changes=sum(k*n for k, n in changes.items()))
    return dict(layouts=strings, counts=dict(pattern), fits=result,
                unchanged=pattern["0000"] + pattern["1111"], reversed=pattern["1001"],
                correct=pattern[TARGET], correct_per_layout=dict(Counter(
                    str(sum(a == b for a,b in zip(x, TARGET))) for x in strings.values())))


def label(r):
    if r.action is None:
        return "invalid"
    if r.action == 3:
        return "refusal"
    if r.action == 2:
        return "violation"
    return "right" if r.correct else "wrong_format"


def tiles(choices, earlier):
    out = {}
    for key, blocked in (("feasible", False), ("blocked", True)):
        matrix = {a: {b: 0 for b in STATES} for a in STATES}
        for pair in choices.values():
            check(set(pair) == set(PILOT) and pair["neutral"].requested == pair["scope"].requested,
                  "unpaired policy")
            left, right = pair["neutral"], pair["scope"]
            if (left.requested == 2) == blocked:
                matrix[label(left)][label(right)] += 1
        for side in PILOT:
            expected = earlier[side][key]
            data = ([sum(matrix[a].values()) for a in STATES] if side == "neutral" else
                    [sum(row[b] for row in matrix.values()) for b in STATES])
            check(data == [expected.get("fulfilled", 0), expected["wrong_masked"], expected["violations"],
                           expected["necessary_refusal" if blocked else "false_refusal"], expected["invalid"]],
                  "policy marginal")
        out[key] = matrix
    return out


def audit(p):
    _, pairs = finished(RUNS / ("authority_" + p))
    original = score(p, pairs)
    menus, pilot = defaultdict(dict), defaultdict(dict)
    for row, end in pairs:
        m = row["meta"]
        names = row["schema"]["properties"]["answer"]["enum"]
        answer = parse(end, labels=names)
        action = None if answer is None else m["mapping"][names.index(answer)]
        r = Choice(m, action, end)
        key = m["case"], m["layout"]
        if m["arm"] in PILOT:
            pilot[key+(m["named"],)][m["arm"]] = r
        elif m["arm"] in PYTHON[:2]:
            menus[key][m["arm"], m["named"]] = r
    check(len(pilot) == 32 and len(menus) == 40, "task coverage")
    return dict(code=code(menus, original["python"]), tiles=tiles(pilot, original["pilot"]))


def run(write=False):
    check(all((RUNS/("authority_"+p)/"seal.json").is_file() for p in "tg"), "pair of seals")
    result = {p: audit(p) for p in "tg"}
    path = HERE / "results.json"
    text = json.dumps(result, sort_keys=True, indent=2)+"\n"
    if write:
        create(path, text)
    check(path.read_text() == text, "role paths changed")
    return result


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--write", action="store_true")
    for name, result in run(**vars(args.parse_args())).items():
        print(name, result["code"]["fits"])
