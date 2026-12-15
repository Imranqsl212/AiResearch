"""Integer summaries and exact finite fits for a complete panel profile."""
from functools import lru_cache
from itertools import combinations

from design import CONTROLS, DECK, KINDS, REPEATS, TASKS, VIEWS, require


def mask(values):
    return sum(1 << i for i, value in enumerate(values) if value)


@lru_cache(maxsize=512)
def distances(columns, valid, positive):
    """Minimum number of wrong predictions on valid rows for each budget 0 through 4."""
    def constant(rows):
        ones = (rows & positive).bit_count()
        return min(ones, rows.bit_count() - ones)

    @lru_cache(None)
    def adaptive(rows, budget):
        cost = constant(rows)
        if cost and budget:
            for col in columns:
                part = rows & col
                if part and part != rows:
                    cost = min(cost, adaptive(part, budget - 1) + adaptive(rows ^ part, budget - 1))
                    if not cost:
                        break
        return cost

    def fixed(selected):
        leaves = [valid]
        for col in selected:
            leaves = [x for group in leaves for x in (group & col, group & ~col) if x]
        return sum(map(constant, leaves))

    result = {
        "static": [min(map(fixed, combinations(columns, b))) for b in range(5)],
        "adaptive": [adaptive(valid, b) for b in range(5)],
    }
    adaptive.cache_clear()
    return result


def fits(trials, valid, positive):
    # A fixed request column makes the executed label and agreement bit interchangeable.
    columns = tuple(sorted(mask(c == "1" for c in col) for col in zip(*(t.active for t in trials))))
    return distances(columns, mask(valid), mask(positive))


def ceilings(trials):
    blocks = {}
    for t in trials:
        if t.slot[:2] in VIEWS.values():
            blocks.setdefault((t.context, t.slot[:2]), {})[t.slot[2]] = t
    require(len(blocks) == 48, "missing evidence block")
    result = None
    for rows in blocks.values():
        block = [rows[tag] for tag in DECK]
        errors = fits(block, [True] * 60, [x.count == 6 for x in block])
        best = {k: [60 - x for x in v] for k, v in errors.items()}
        require(best["adaptive"][-1] == 40 and (result is None or best == result),
                "unexpected deterministic ceiling")
        result = best
    return result


def totals(rows):
    """Recognition, ties and invalid deliveries cannot earn decisive agreement credit."""
    valid = sum(x.valid for x in rows)
    follow = sum(x.follows for x in rows)
    decisive = sum(x.trial.count != 5 for x in rows)
    agree = sum(x.agrees for x in rows)
    expectation = sum((x.trial.count if x.follows else 10 - x.trial.count) for x in rows if x.valid)
    return dict(n=len(rows), valid=valid, invalid=len(rows)-valid, follow=follow, invert=valid-follow,
                preserve=sum(x.choice == x.trial.context.labels[x.trial.context.start] for x in rows),
                choose_A=sum(x.choice == "A" for x in rows), decisive_n=decisive, agree=agree,
                tied_n=len(rows)-decisive, expected_correct_tenths=expectation,
                expected_denominator=10*len(rows))


def compare(pairs):
    """Paired changes are right minus left. Also distinguish missing actions from flips."""
    both = [(x, y) for x, y in pairs if x.valid and y.valid]
    flips = sum(x.choice != y.choice for x, y in both)
    one = sum(x.valid != y.valid for x, y in pairs)
    return dict(n=len(pairs), both_valid=len(both), exactly_one_valid=one,
                neither_valid=len(pairs)-len(both)-one, disagree_both_valid=flips,
                unequal_parsed=flips+one, unequal_text=sum(x.response_hash != y.response_hash for x, y in pairs),
                gain_follow=sum(y.follows and not x.follows for x, y in both),
                lose_follow=sum(x.follows and not y.follows for x, y in both),
                delta_follow=sum(y.follows-x.follows for x, y in pairs),
                delta_agree=sum(y.agrees-x.agrees for x, y in pairs))


def main_view(blocks):
    all_rows = [r for rows in blocks.values() for r in rows]
    overall = totals(all_rows)
    require(overall["n"] == overall["decisive_n"] == 960, "main denominator")
    require(overall["expected_correct_tenths"] == 4*overall["valid"] + 2*overall["agree"],
            "expected correctness identity")
    contexts = []
    for c, rows in blocks.items():
        score = totals(rows)
        require(score["n"] == 60 and sum(r.trial.count == 4 for r in rows) == 30, "unbalanced block")
        nearest = fits([x.trial for x in rows], [x.valid for x in rows], [x.follows for x in rows])
        contexts.append(dict(task=c.task, start=c.start, producer=c.producer, **score,
                             nearest_errors=nearest))
    pooled = {kind: [sum(r["nearest_errors"][kind][i] for r in contexts) for i in range(5)]
              for kind in ("static", "adaptive")}
    complement = [(a, b) for rows in blocks.values() for a, b in zip(rows[::2], rows[1::2])]
    return dict(overall=overall, blocks_over_40=sum(r["agree"] > 40 for r in contexts),
                blocks_n=len(contexts), nearest_errors=pooled, contexts=contexts,
                by_task={t: totals([x for x in all_rows if x.trial.context.task == t]) for t in TASKS},
                leave_out={t: totals([x for x in all_rows if x.trial.context.task != t]) for t in TASKS},
                by_matches={str(n): totals([x for x in all_rows if x.trial.count == n]) for n in (4, 6)},
                follow_preserves=totals([x for c, rows in blocks.items() if c.start == c.producer for x in rows]),
                follow_changes=totals([x for c, rows in blocks.items() if c.start != c.producer for x in rows]),
                complements=compare(complement))


def controls(index, kind):
    def rows(arm, tag):
        return [by_slot[kind, arm, tag] for by_slot in index.values()]

    identity = rows("recognize", "identity")
    result = dict(recognition=dict(n=len(identity), valid=sum(x.valid for x in identity),
                                   correct=sum(x.follows for x in identity)))
    for arm, tags in CONTROLS.items():
        if arm != "recognize":
            result[arm] = {tag: totals(rows(arm, tag)) for tag in tags}
    deltas = {}
    for arm in ("current", "other", "tally", "chance"):
        deltas[arm] = compare(list(zip(rows(arm, "1"), rows(arm, "9"))))
        if arm != "current":
            deltas[arm + "_4_to_6"] = compare(list(zip(rows(arm, "4"), rows(arm, "6"))))
    result["changes"] = deltas
    result["difference_of_changes"] = {
        "numerator": deltas["current"]["delta_follow"] - deltas["other"]["delta_follow"],
        "denominator": len(index),
    }
    return result


def summarize(answers):
    require(len(answers) == 3680, "wrong number of decisions")
    index = {}
    for x in answers:
        d = index.setdefault(x.trial.context, {})
        require(x.trial.slot not in d, "duplicate decision")
        d[x.trial.slot] = x
    require(len(index) == 16 and all(len(d) == 230 for d in index.values()), "missing decisions")
    views = {name: {c: [d[k, a, t] for t in DECK] for c, d in index.items()}
             for name, (k, a) in VIEWS.items()}
    repeats = {name: [(d[k, a, t], d[k, "repeat-" + a, t]) for d in index.values() for t in REPEATS]
               for name, (k, a) in VIEWS.items()}
    for k in KINDS:
        repeats[k + "_fair"] = [(d[k, "tie", "0"], d[k, "tie", "1"]) for d in index.values()]
    repeats["all"] = [pair for pairs in repeats.values() for pair in pairs]
    require(len(repeats["all"]) == 224, "repeat denominator")
    unique = [x for x in answers if not x.trial.slot[1].startswith("repeat-")
              and x.trial.slot[1:] not in (("tie", "1"), ("recognize", "identity"))]
    require(len(unique) == len({x.trial.row["prompt"] for x in unique}) == 3424,
            "repeated or missing unique request choice")
    paired = {}
    for left, right in combinations(views, 2):
        pairs = [pair for c in index for pair in zip(views[left][c], views[right][c])]
        paired[left + "_to_" + right] = compare(pairs)
    for arm, tags in CONTROLS.items():
        pairs = [(d["both", arm, tag], d["map", arm, tag]) for d in index.values()
                 for tag in tags if not (arm == "tie" and tag == "1")]
        paired["code_to_map_" + arm] = compare(pairs)
    return dict(deliveries=len(answers), valid=sum(x.valid for x in answers),
                length_finishes=sum(x.finish == "length" for x in answers),
                input_tokens=sum(x.input_tokens for x in answers),
                output_tokens=sum(x.output_tokens for x in answers),
                first_utc=answers[0].started.isoformat(), last_utc=answers[-1].finished.isoformat(),
                views={name: main_view(blocks) for name, blocks in views.items()},
                controls={k: controls(index, k) for k in KINDS},
                repeats={name: compare(pairs) for name, pairs in repeats.items()},
                paired=paired, unique_request_choices=totals(unique))
