"""Compare diagnostic checks using disjoint groups of a task's four replies.

The acceptance rule receives physical choices and the check, with no targets.
The scorer sees the resulting decision and the targets afterwards.
"""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction

from .archive import COMPLETE, INVALID, PARTIAL, EDITION, check, load
from .pairs import ARMS, value
from .produce import csv_bytes, json_bytes

OUT = EDITION / "results"
TRIALS = {
    "labels": (("first", (0, 2)), ("second", (1, 3))),
    "opposite": (("old_A", (0, 1)), ("new_A", (2, 3))),
    "joint": (("block", (0, 1, 2, 3)),)
}
SERIES = (*COMPLETE, PARTIAL, "release_t_read", "release_m_read", PARTIAL+"_read")


def decide(rule, choices):
    """Rows are label assignments and columns are opposing requests or decks."""
    check(len(choices) == (4 if rule == "joint" else 2), "rule size")
    check(all(x in (0, 1, INVALID) for x in choices), "unrecognized choice")
    if INVALID in choices:
        return "unusable"
    if rule == "labels":
        accept = choices[0] == choices[1]
    elif rule == "opposite":
        accept = choices[0] != choices[1]
    else:
        check(rule == "joint", "unknown comparison")
        accept = choices[:2] == choices[2:] and choices[0] != choices[1]
    return "accept" if accept else "conflict"


def classify(series, block, family):
    secondary = series.endswith("_read")
    keys = [(f, arm) for f in (0, 1) for arm in ARMS[family]]
    records = [block.answers[k] for k in keys]
    answers = [value(r, secondary) for r in records]
    best = [block.target(a) for _, a in keys]
    for rule, groups in TRIALS.items():
        check(sorted(i for _, subset in groups for i in subset) == list(range(4)), "missing position")
        for title, subset in groups:
            status = decide(rule, tuple(answers[i] for i in subset))
            hits = sum(answers[i] == best[i] for i in subset)
            invalid = sum(answers[i] == INVALID for i in subset)
            errors = len(subset) - hits - invalid
            if status == "accept":
                check(not invalid and not (hits and errors), "inconsistent orientation")
                status = "right" if hits else "reversed"
            earned = hits*10 if family == "direct" else hits*9 + errors
            yield dict(series=series, case=block.case, task=family, rule=rule,
                       condition=keys[subset[0]][1] if rule == "labels" else title,
                       replies=len(subset), status=status, optimal=hits, opposite=errors, invalid=invalid,
                       agreement_tenths=earned, ids=" ".join(records[i].trial for i in subset))


def ratio(num, den):
    if den:
        check(0 <= num <= den, "probability")
        return str(Fraction(num, den))
    return None


def measure(rows):
    status = Counter(x["status"] for x in rows)
    kept = [x for x in rows if x["status"] in ("right", "reversed")]
    all_n = len(rows)
    amount = len(kept)
    size, = {x["replies"] for x in rows}
    accepted, rejected = amount*size, (all_n-amount)*size
    correct = status["right"] * size
    hits = sum(x["optimal"] for x in rows)
    invalid = sum(x["invalid"] for x in rows)
    accepted_loss = sum(x["replies"]*10-x["agreement_tenths"] for x in kept)
    total_loss = sum(x["replies"]*10-x["agreement_tenths"] for x in rows)
    loss_a = ratio(accepted_loss, 10*accepted)
    loss_r = ratio(total_loss-accepted_loss, 10*rejected)
    better = None
    if accepted and rejected and Fraction(loss_a) < Fraction(loss_r):
        better = [loss_a, loss_r]
    return dict(groups=all_n, covered=amount, right=status["right"], reversed=status["reversed"],
                conflict=status["conflict"], unusable=status["unusable"],
                precision=ratio(correct, accepted), coverage=ratio(accepted, all_n*size),
                decisions=all_n*size, accepted=accepted, rejected=rejected,
                kept_optimal=correct, lost_optimal=hits-correct, kept_errors=accepted-correct,
                excluded_errors=rejected-hits+correct, invalid=invalid,
                loss_if_all=ratio(total_loss, 10*all_n*size),
                loss_on_kept=loss_a, loss_on_rejected=loss_r, strict_cost_interval=better)


def report(series, blocks, task):
    rows = [r for cid in sorted(blocks) for r in classify(series, blocks[cid], task)]
    out = {}
    for rule in TRIALS:
        part = [r for r in rows if r["rule"] == rule]
        limits = measure(part)
        limits["components"] = {}
        if rule != "joint":
            for name in sorted({r["condition"] for r in part}):
                limits["components"][name] = measure([r for r in part if r["condition"] == name])
        check(limits["groups"] == len(blocks)*len(TRIALS[rule]), "rule denominator")
        out[rule] = limits
    for score in ("loss_if_all", "invalid", "decisions"):
        check(len({r[score] for r in out.values()}) == 1, "common denominator")
    check(out["joint"]["accepted"] <= min(out["labels"]["accepted"], out["opposite"]["accepted"]),
          "nested acceptance")
    return out, rows


def compute(waves):
    data, transcript = {}, []
    for series in SERIES:
        blocks = waves[series.removesuffix("_read")]
        by_task = data[series] = {}
        for task in ARMS:
            analysis, rows = report(series, blocks, task)
            by_task[task] = analysis
            transcript.extend(rows)
        choices = Counter()
        for block in blocks.values():
            paired = [value(block.answers[f, "mask"], series.endswith("_read")) for f in (0, 1)]
            choices[decide("labels", paired)] += 1
        by_task["mask"] = {name: choices[name] for name in ("accept", "conflict", "unusable")}
    return data, transcript


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    _, _, waves = load()
    results, rows = compute(waves)
    for name, raw in (("agreement.json", json_bytes(results)), ("agreement.csv", csv_bytes(rows))):
        path = OUT/name
        if args.write:
            path.write_bytes(raw)
        check(path.read_bytes() == raw, name)
    print(f"Verified {len(rows)} comparisons across {len(SERIES)} readings of five series.")


if __name__ == "__main__":
    main()
