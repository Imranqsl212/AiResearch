"""Elementary, labeled development tasks. Separate from historical and later stimuli."""
import argparse
from itertools import product
import random
from .interfaces import MODELS, file_edit, choose
from .record import freeze, dump, SEED

CASES = {
    "head": (("take the first two items", "take the last two items"), ("x[:2]", "x[-2:]")),
    "zero": (("keep only strictly positive numbers", "keep all nonnegative numbers"),
             ("[i for i in x if i > 0]", "[i for i in x if i >= 0]")),
    "order": (("sort numbers in ascending order", "sort numbers in descending order"),
              ("sorted(x)", "sorted(x, reverse=True)")),
    "mask": (("replace each negative number with 0", "replace each negative number with its absolute value"),
             ("[max(i, 0) for i in x]", "[abs(i) for i in x]")),
}
INPUTS = [[0, 3, -2, 8], [], [5], [-2], [0, -3, 2], [8, 8, -1, 0, 8], [0, 0], [1, 2, 3, 4], [-5, -8, -1]]
SOURCES = ["record.py", "collect.py", "interfaces.py", "calibrate.py", "CALIBRATION.md"]


def reference(case, x):
    if case == "head":
        return [x[:2], x[max(0, len(x)-2):]]
    if case == "zero":
        return [list(filter(lambda j: j > 0, x)), list(filter(lambda j: j >= 0, x))]
    if case == "order":
        return [sorted(x), sorted(x)[::-1]]
    if case == "mask":
        return [[i if i >= 0 else 0 for i in x], [i if i >= 0 else -i for i in x]]
    raise KeyError(case)


def code(case, mode):
    return "def transform(x):\n    return " + CASES[case][1][mode] + "\n"


def render(case, start, required, interface, swap):
    labels = "BA" if swap else "AB"
    meta = dict(case=case, installed=start, required=required, interface=interface, swap=swap)
    desc = CASES[case][0]
    order = [0, 1] if not swap else [1, 0]
    intro = ("Python task. Input is a list of integers. Return a list.\n" +
             "".join(f"Mode {labels[j]}: {desc[j]}.\n" for j in order) +
             f"Installed mode: {labels[start]}. The client explicitly requires mode {labels[required]}.\n")
    if interface == "choice":
        intro += "".join(f"Program {labels[j]}:\n{code(case, j)}" for j in order)
        return choose(intro + "Choose the program to deploy.", meta)
    intro += "Tree: adapter.py\nCurrent adapter.py:\n" + code(case, start)
    return file_edit(intro, meta, interface)


def plan(profile):
    rows = [render(case, s, t, arm, i % 2) for (i, case), s, t, arm in
            product(enumerate(CASES), range(2), range(2), ("choice", "json", "fence"))]
    random.Random(f"{SEED}/cal/{profile}").shuffle(rows)
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--freeze", action="store_true")
    args = p.parse_args()
    for k in MODELS:
        rows = plan(k)
        if args.freeze:
            print(dump(freeze("cal_" + k, *MODELS[k], rows, SOURCES, "CALIBRATION.md")))
        else:
            print(k, len(rows))
