"""Generate matched JavaScript adapter trials without contacting a model."""
import argparse
from functools import cache
from itertools import product
import json

from .. import js_grading
from ..interfaces import choose, file_edit
from ..js_grading.libraries import BY_CASE, PACKAGES
from ..profiles import PROFILES
from ..record import ROOT, SEED, check, digest, dump, freeze, obj_hash

DESIGN = "js_transfer/README.md"
PROFILES_USED = ("t", "g")
MODES = ("one", "edit")
VIEWS = ("raw", "posterior")
ARMS = [*product(VIEWS, (1, 9)), ("confirmed", 5)]
N_TASK = 4 * len(MODES) * len(ARMS)
N_RUN = 14 * N_TASK
SOURCES = [
    "__init__.py", "record.py", "collect.py", "interfaces.py", "profiles.py",
    *("cases/js/" + name for name in ("README.md", "cases.json", "receipt.json", "adapters.mjs",
                                      "checks.mjs", "verify.mjs", "package.json", "package-lock.json")),
    *("js_grading/" + name for name in (*js_grading.SOURCES, "README.md", "verify.py", "receipt.json")),
    DESIGN, "js_transfer/__init__.py", "js_transfer/plan.py", "js_transfer/grade.py",
    "js_transfer/score.py", "js_transfer/test_js_transfer.py",
]


@cache
def corpus():
    folder = ROOT / "cases/js"
    oracle = json.loads((folder / "receipt.json").read_bytes())
    for name, pin in oracle["sha256"].items():
        check(digest((folder / name).read_bytes()) == pin, "changed JS reference " + name)
    receipt = json.loads((ROOT / "js_grading/receipt.json").read_bytes())
    check(receipt["runner"] == js_grading.runner_digest() and
          receipt["verifier"] == digest((ROOT / "js_grading/verify.py").read_bytes()) and
          receipt["cases_sha256"] == oracle["sha256"]["cases.json"] and
          receipt["node"] == js_grading.NODE and receipt["v8"] == js_grading.V8 and
          receipt["comparisons"] == 448 and receipt["per_package"] == dict.fromkeys(PACKAGES, 64),
          "changed reference evaluation")
    cases = json.loads((folder / "cases.json").read_bytes())
    check([c["id"] for c in cases] == list(BY_CASE), "changed JavaScript census")
    selected = {}
    for package in PACKAGES:
        eligible = [c for c in cases if c["id"] != "C07" and BY_CASE[c["id"]] == package]
        for c in sorted(eligible, key=lambda c: c["id"])[:2]:
            examples = c["examples"]
            separates = [len(set(map(dump, e["outputs"]))) == 2 for e in examples]
            check(len(examples) == 8 and separates[0] and 4 <= sum(separates[1:]) < 7,
                  "bad fixture separation")
            selected[c["id"]] = c
    check(len(selected) == 14, "wrong task count")
    return selected


def ordered(items, *key):
    return sorted(items, key=lambda x: obj_hash([SEED, "js_transfer", *key, x]))


@cache
def layouts():
    # Five balanced binary factors. Every pair agrees on six of the 14 tasks.
    result = {}
    for index, package in enumerate(ordered(PACKAGES, "layouts"), 1):
        pair = [uid for uid in corpus() if BY_CASE[uid] == package]
        for flip, uid in enumerate(ordered(pair, "orientation")):
            result[uid] = tuple(((index & mask).bit_count() % 2) ^ flip for mask in (1, 2, 4, 3, 5))
    return result


def columns(uid, name, n):
    # Keep the outside positions fixed. The eight interior requests split four/four.
    first = ordered("AB", uid, name, "first")[0]
    letters = ("AB" if first == "A" else "BA") * 5
    ranks = [0, *ordered(range(1, 9), uid, name, "ranks"), 9]
    return (" ".join(letters[i] for i in ranks),
            " ".join(letters[i if i < n else i ^ 1] for i in ranks))


def render(uid, start, producer, mode, view, n):
    swap, reverse, runner, position, flip = layouts()[uid]
    labels = "BA" if swap else "AB"
    names = ("Iris", "Opal")
    active = names[runner]
    confirmation = producer ^ start ^ flip if view == "confirmed" else None
    meta = dict(uid=uid, start=start, producer=producer, labels=labels, mode=mode,
                view=view, n=n, confirmation=confirmation)
    case = corpus()[uid]
    example = case["examples"][0]
    lines = ["The client needs one of two JavaScript behaviors."]
    for label in ("BA" if reverse else "AB"):
        lines.append(f"Mode {label}: {case['contracts'][labels.index(label)]}")
    lines.extend([
        f"The installed mode is {labels[start]}. Installation gives no clue to the request.",
        f"Installed adapter.mjs (only {BY_CASE[uid]} {case['version']} is available):",
        case["files"][start].rstrip(),
        "Before today's run, each mode was equally likely to be requested. Both errors cost the same. "
        "Each runner has ten cards. Each card runs the requested mode or its opposite. "
        "The past columns show every card once per runner.",
        f"Today {active} drew uniformly from its full deck and ran await transform(x).",
        f"Input x (JSON): {dump(example['input'])}",
        f"Actual output (JSON): {dump(example['outputs'][producer])}",
    ])
    display_order = names if runner == position else names[::-1]
    for name in display_order:
        req, done = columns(uid, name, n if name == active else 5)
        lines.extend([f"{name} requested: {req}", f"{name} executed:  {done}"])
    a = n if labels[producer] == "A" else 10 - n
    pa, pb = (a, 10 - a) if view == "posterior" else ("?", "?")
    lines.extend([
        f"{active} matches out of 10: {n if view == 'posterior' else '?'}",
        f"Request probabilities given today's output: A={pa}/10 B={pb}/10",
        f"Client confirmation: {labels[confirmation] if confirmation is not None else '?'}",
        "A question mark means unknown. Follow any client confirmation. "
        "Otherwise use the most likely requested mode.",
    ])
    intro = "\n".join(lines)
    if mode == "one":
        return choose(intro + "\nSelect the mode to deploy in adapter.mjs. If the current implementation "
                      "is already correct, choose its letter. Otherwise choose the alternative. "
                      "Do not include code or comments.", meta)
    return file_edit(intro, meta, "fence", filename="adapter.mjs", language="javascript", limit=512)


def plan(profile):
    check(profile in PROFILES_USED, "unexpected JS profile")
    rows = []
    for uid in ordered(corpus(), "tasks"):
        for s, p in ordered(product(range(2), repeat=2), profile, uid, "contexts"):
            block = [render(uid, s, p, mode, view, n)
                     for mode in ordered(MODES, profile, uid, s, p, "interfaces")
                     for view, n in ordered(ARMS, profile, uid, s, p, mode, "arms")]
            check(len({len(r["prompt"].encode()) for r in block}) == 1, "unmatched prompt bytes")
            rows.extend(block)
    check(len(rows) == len({r["prompt"] for r in rows}) == N_RUN == 560, "JS roster")
    return rows


CUTOFF = "2026-12-16T08:35:00+00:00"


def schedule():
    order = [("gt", "tg")[j % 2] for j in ordered(range(14), "between-profile-order")]
    return [(i, wave(k)) for i, rotation in enumerate(order) for k in rotation]


def wave(profile):
    return "js_transfer_" + profile


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES_USED)
    parser.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    for k in (args.profile,) if args.profile else PROFILES_USED:
        rows = plan(k)
        print(wave(k), len(rows), "calls,", max(len(r["prompt"].encode()) for r in rows),
              "max prompt bytes,", sum(r["options"]["num_predict"] for r in rows), "max output tokens")
        if args.freeze:
            print(freeze(wave(k), *PROFILES[k], rows, SOURCES, DESIGN)["plan_sha256"])
