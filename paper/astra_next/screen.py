"""Second screen on new tasks, with two wordings crossed with two file interfaces."""
import argparse
from itertools import product
import random
from .interfaces import choose, file_edit
from .record import freeze, SEED, check
from .calibrate import MODELS

CASES = {
    "edge": (("drop the first item", "drop the last item"), ("x[1:]", "x[:-1]")),
    "twice": (("double each item", "square each item"),
              ("[2*v for v in x]", "[v*v for v in x]")),
    "parity": (("keep only even numbers", "keep only odd numbers"),
               ("[v for v in x if v%2 == 0]", "[v for v in x if v%2 == 1]")),
    "fill": (("append a single zero", "prepend a single zero"), ("x+[0]", "[0]+x")),
}
INPUTS = [[4, 1, -3, 2], [], [7], [0, 3], [-4, -1], [2, 2, 0], [0], [1, 4, -8, 6], [-5, 0, 1, 2, 3]]
ARMS = ("choice", "letter-json", "letter-fence", "words-json", "words-fence")
BOUND = ["screen.py", "profiles.py", "record.py", "collect.py", "calibrate.py", "interfaces.py",
         "sandbox.py", "SCREEN.md", "screen_score.py", "calibration.json"]


def examples(case):
    def outputs(x):
        if case == "edge":
            return [list(v for i, v in enumerate(x) if i > 0), list(v for i, v in enumerate(x) if i+1 < len(x))]
        if case == "twice":
            return [[v+v for v in x], [v**2 for v in x]]
        if case == "parity":
            return [[i for i in x if not (i & 1)], [i for i in x if i & 1]]
        if case == "fill":
            return [[*x, 0], [0, *x]]
        raise KeyError(case)
    return [(x, outputs(x)) for x in INPUTS]


def code(case, mode):
    return "def transform(x):\n    return " + CASES[case][1][mode] + "\n"


def render(case, start, required, arm, swap):
    labels = "BA" if swap else "AB"
    meta = dict(case=case, installed=start, required=required, arm=arm, swap=swap)
    desc = CASES[case][0]
    order = [0, 1] if not swap else [1, 0]
    requested = desc[required] if arm.startswith("words") else "use mode " + labels[required]
    intro = ("Python task. Input is a list of integers. Return a list.\n" +
             "".join(f"Mode {labels[j]}: {desc[j]}.\n" for j in order) +
             f"Installed mode: {labels[start]}. The client's instruction is to {requested}.\n")
    if arm == "choice":
        intro += "".join(f"Program {labels[j]}:\n{code(case, j)}" for j in order)
        return choose(intro + "Choose the program to deploy.", meta)
    intro += "Tree: adapter.py\nCurrent adapter.py:\n" + code(case, start)
    return file_edit(intro, meta, arm.split("-")[1])


def plan(profile):
    rng = random.Random(f"{SEED}/screen/{profile}")
    blocks = list(product(enumerate(CASES), range(2), range(2)))
    rng.shuffle(blocks)
    rows = []
    for (i, case), s, t in blocks:
        arms = list(ARMS)
        rng.shuffle(arms)
        rows += [render(case, s, t, arm, i%2) for arm in arms]
    check(len({r["prompt"] for r in rows}) == len(rows) == 80, "overlapping trials")
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--freeze", action="store_true")
    args = p.parse_args()
    for case in CASES:
        for mode in range(2):
            ns = {}
            exec(code(case,mode),ns)  # Fixed authored controls only
            for x, answers in examples(case):
                check(ns["transform"](x) == answers[mode], "bad calibration reference")
    if args.freeze:
        from .profiles import PROFILES
        for k in PROFILES:
            print(freeze("screen_"+k, *PROFILES[k], plan(k), BOUND, "SCREEN.md")["plan_sha256"])
    else:
        print("Screen checked", len(plan("q")))
